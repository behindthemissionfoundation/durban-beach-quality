"""Weather, ocean and river inputs from Open-Meteo (CC BY 4.0), fetched by year and kept unchanged in data/cache.

- Each reply is checked before it is stored, so an error reply is never saved as data.
- A year that is over (plus ``SETTLE_DAYS`` for late corrections) is fetched once. The current year is fetched up to a
  given day and replaced by a fuller copy next time.
- Running out of the free daily allowance stops the run cleanly; the next run carries on where it stopped (L31).
- All times are UTC.
"""

from __future__ import annotations

import datetime as dt
import itertools
import json
import math
import time
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass

import httpx
import structlog

from swimrisk.archive import Archive
from swimrisk.beaches import Register
from swimrisk.inputs import Dataset, Inputs

SOURCE = "open_meteo"
SETTLE_DAYS = 30
MAX_BYTES = 50 * 1024 * 1024
MINUTE_WAIT = 65.0
MINUTE_RETRIES = 3
USER_AGENT = "swimrisk/0.1 (beach water-quality research)"
log = structlog.get_logger()


class OpenMeteoError(Exception):
    """Open-Meteo returned something other than the data asked for."""


class RateLimitedError(OpenMeteoError):
    """The free allowance is used up for now; try again later."""


@dataclass(frozen=True)
class Point:
    """A place to ask for, rounded the way it is stored."""

    lat: float
    lon: float

    @property
    def key(self) -> str:
        """Folder name for this point."""
        return f"{self.lat:.3f}_{self.lon:.3f}"


@dataclass(frozen=True)
class Chunk:
    """One request: a dataset, a point and part of one calendar year."""

    dataset: str
    point: Point
    start: dt.date
    end: dt.date
    complete: bool

    @property
    def folder(self) -> str:
        """Archive folder holding every copy of this point's dataset."""
        return f"open_meteo/{self.dataset}/{self.point.key}"

    @property
    def rel(self) -> str:
        """Archive path: ``<year>.json`` when the year is settled, else ``<year>-to-<end>.json``."""
        name = f"{self.start.year}" if self.complete else f"{self.start.year}-to-{self.end.isoformat()}"
        return f"{self.folder}/{name}.json"


@dataclass(frozen=True)
class Series:
    """Parsed reply: times (UTC) and one value list per variable; ``None`` where the model has no value."""

    times: tuple[dt.datetime, ...]
    values: dict[str, tuple[float | None, ...]]
    units: dict[str, str]
    lat: float  # the grid cell Open-Meteo actually used
    lon: float


def points_for(dataset_id: str, cfg: Inputs, register: Register) -> list[Point]:
    """Where to ask: river cells for river flow; otherwise each 0.1 degree cell that holds a beach."""
    if dataset_id == "river":
        return [Point(r.lat, r.lon) for r in cfg.rivers]
    return sorted({Point(round(b.lat, 1), round(b.lon, 1)) for b in register.beach}, key=lambda p: (p.lat, p.lon))


def plan(dataset_id: str, ds: Dataset, points: Sequence[Point], until: dt.date) -> list[Chunk]:
    """Every yearly chunk needed from the dataset's first date up to ``until`` (inclusive)."""
    chunks = []
    for point in points:
        for year in range(ds.first_date.year, until.year + 1):
            start = max(ds.first_date, dt.date(year, 1, 1))
            end = min(dt.date(year, 12, 31), until)
            complete = until >= dt.date(year, 12, 31) + dt.timedelta(days=SETTLE_DAYS)
            chunks.append(Chunk(dataset_id, point, start, end, complete))
    return chunks


def params(chunk: Chunk, ds: Dataset) -> dict[str, str]:
    """Query parameters for one chunk. Fixed units and UTC, so every stored reply means the same thing."""
    p = {
        "latitude": f"{chunk.point.lat:.3f}",
        "longitude": f"{chunk.point.lon:.3f}",
        "start_date": chunk.start.isoformat(),
        "end_date": chunk.end.isoformat(),
        ds.step: ",".join(ds.variables),
        "timezone": "GMT",
    }
    if ds.model is not None:
        p["models"] = ds.model
    if "wind_speed_10m" in ds.variables:
        p["wind_speed_unit"] = "ms"
    if "precipitation" in ds.variables:
        p["precipitation_unit"] = "mm"
    return p


def _number(value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int | float) or not math.isfinite(value):
        raise OpenMeteoError(f"not a number: {value!r}")
    return float(value)


def parse(content: bytes, ds: Dataset) -> Series:
    """Check a reply and turn it into a Series. Raises OpenMeteoError for anything unexpected."""
    if len(content) > MAX_BYTES:
        raise OpenMeteoError("reply too large")
    try:
        data = json.loads(content)
    except ValueError as exc:
        raise OpenMeteoError("reply is not JSON") from exc
    if not isinstance(data, dict):
        raise OpenMeteoError("reply is not a JSON object")
    if data.get("error"):
        reason = str(data.get("reason", ""))
        if "limit" in reason.lower():
            raise RateLimitedError(reason)
        raise OpenMeteoError(reason or "error reply")
    block = data.get(ds.step)
    if not isinstance(block, dict) or not isinstance(block.get("time"), list):
        raise OpenMeteoError(f"reply has no {ds.step} times")
    if ds.step == "hourly":
        times = tuple(dt.datetime.fromisoformat(t).replace(tzinfo=dt.UTC) for t in block["time"])
        step = dt.timedelta(hours=1)
    else:
        times = tuple(dt.datetime.combine(dt.date.fromisoformat(t), dt.time(), dt.UTC) for t in block["time"])
        step = dt.timedelta(days=1)
    if any(b - a != step for a, b in itertools.pairwise(times)):
        raise OpenMeteoError("times are not evenly spaced")
    values: dict[str, tuple[float | None, ...]] = {}
    for var in ds.variables:
        column = block.get(var)
        if not isinstance(column, list) or len(column) != len(times):
            raise OpenMeteoError(f"{var}: missing or wrong length")
        values[var] = tuple(_number(v) for v in column)
    units = data.get(f"{ds.step}_units", {})
    return Series(
        times=times,
        values=values,
        units={k: str(v) for k, v in units.items() if k in values} if isinstance(units, dict) else {},
        lat=float(data.get("latitude", math.nan)),
        lon=float(data.get("longitude", math.nan)),
    )


def fetch(client: httpx.Client, chunk: Chunk, ds: Dataset) -> tuple[bytes, str]:
    """Download one chunk and check it. Returns the reply and the URL asked."""
    response = client.get(str(ds.url), params=params(chunk, ds))
    url = str(response.url)
    if response.status_code == httpx.codes.TOO_MANY_REQUESTS:
        raise RateLimitedError(response.text[:200])
    content = response.content
    parse(content, ds)  # raises on error replies, including 4xx/5xx bodies Open-Meteo sends as JSON
    if response.status_code != httpx.codes.OK:
        raise OpenMeteoError(f"HTTP {response.status_code}")
    return content, url


def _copies(archive: Archive, chunk: Chunk) -> list[str]:
    prefix = f"{chunk.folder}/{chunk.start.year}"
    return [e.path for e in archive.entries if e.path.startswith(prefix) and e.path[len(prefix)] in "-."]


def needed(archive: Archive, chunks: Iterable[Chunk]) -> Iterator[Chunk]:
    """The chunks not yet held in as full a copy."""
    for chunk in chunks:
        if archive.get(chunk.rel) is None and f"{chunk.folder}/{chunk.start.year}.json" not in _copies(archive, chunk):
            yield chunk


def _fetch_patiently(
    client: httpx.Client, chunk: Chunk, ds: Dataset, sleep: Callable[[float], None]
) -> tuple[bytes, str]:
    """Fetch, waiting out the per-minute limit a few times. Other limits (hourly, daily) are passed on."""
    for attempt in range(MINUTE_RETRIES + 1):
        try:
            return fetch(client, chunk, ds)
        except RateLimitedError as exc:
            if "minute" not in str(exc).lower() or attempt == MINUTE_RETRIES:
                raise
            log.info("open_meteo.waiting_a_minute")
            sleep(MINUTE_WAIT)
    raise AssertionError("unreachable")  # pragma: no cover


def run(
    archive: Archive,
    client: httpx.Client,
    datasets: dict[str, Dataset],
    chunks: Iterable[Chunk],
    *,
    now: dt.datetime,
    max_requests: int,
    pause: float = 0.0,
    sleep: Callable[[float], None] = time.sleep,
) -> tuple[int, bool]:
    """Fetch what is needed, at most ``max_requests``, ``pause`` seconds apart.

    Returns (files stored, stopped by a rate limit).
    """
    stored = 0
    for chunk in needed(archive, chunks):
        if stored >= max_requests:
            break
        if stored and pause:
            sleep(pause)
        ds = datasets[chunk.dataset]
        try:
            content, url = _fetch_patiently(client, chunk, ds, sleep)
        except RateLimitedError as exc:
            log.warning("open_meteo.rate_limited", reason=str(exc), stored=stored)
            archive.save()
            return stored, True
        older = _copies(archive, chunk)
        archive.store(content, chunk.rel, SOURCE, url=url, retrieved_at=now)
        for rel in older:  # replace incomplete copies of this year with the fuller one
            archive.discard(rel)
        archive.save()  # list each file as soon as it is stored, so an interrupted run leaves nothing unlisted
        stored += 1
        log.info("open_meteo.stored", path=chunk.rel, bytes=len(content))
    archive.save()
    return stored, False
