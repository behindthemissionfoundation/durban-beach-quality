"""Rebuild the database from the archive and the input cache, in one transaction.

Nothing in the database is edited by hand: to change what it holds, change a raw file (by adding a new one), a reader
or a correction, and rebuild. Either the whole rebuild succeeds or nothing changes.
"""

from __future__ import annotations

import datetime as dt
import re
from collections.abc import Callable, Iterator
from pathlib import Path

import structlog
from sqlalchemy import Connection, Engine, func, insert, select, text

from swimrisk.archive import Archive, fingerprint
from swimrisk.beaches import Register
from swimrisk.db import models as m
from swimrisk.inputs import Inputs
from swimrisk.results import Copy, Result, gather, merge
from swimrisk.sources import open_meteo, pdf_text, thesis

log = structlog.get_logger()
_SERIES_PATH = re.compile(r"^open_meteo/(?P<dataset>[a-z_]+)/(?P<lat>-?\d+\.\d+)_(?P<lon>-?\d+\.\d+)/[^/]+\.json$")
_REBUILT = (
    "beach",
    "raw_file",
    "result_copy",
    "result",
    "monthly_rating",
    "left_out",
    "series_point",
    "series_value",
)
_BATCH = 5000


def _raw_files(archive: Archive, store: str) -> list[dict[str, object]]:
    return [{**e.model_dump(), "store": store} for e in archive.entries]


def _batches(rows: list[dict[str, object]]) -> Iterator[list[dict[str, object]]]:
    for i in range(0, len(rows), _BATCH):
        yield rows[i : i + _BATCH]


def _insert(conn: Connection, table: type[m.Base], rows: list[dict[str, object]]) -> None:
    for batch in _batches(rows):
        conn.execute(insert(table), batch)


def _load_series(conn: Connection, cache: Archive, cfg: Inputs) -> int:
    """Every cached Open-Meteo reply into series_point and series_value, with COPY for speed."""
    points: dict[tuple[str, float, float], int] = {}
    n = 0
    raw = conn.connection.driver_connection
    if raw is None:  # pragma: no cover - always set for a live connection
        raise RuntimeError("no database connection")
    for entry in cache.entries:
        match = _SERIES_PATH.match(entry.path)
        if match is None or match["dataset"] not in cfg.datasets:
            continue
        ds = cfg.datasets[match["dataset"]]
        series = open_meteo.parse((cache.root / entry.path).read_bytes(), ds)
        place = (match["dataset"], float(match["lat"]), float(match["lon"]))
        if place not in points:
            points[place] = conn.execute(
                insert(m.SeriesPoint)
                .values(
                    dataset=place[0],
                    lat=place[1],
                    lon=place[2],
                    grid_lat=series.lat,
                    grid_lon=series.lon,
                    hindsight=ds.hindsight,
                )
                .returning(m.SeriesPoint.id)
            ).scalar_one()
        point_id = points[place]
        with raw.cursor().copy("COPY series_value (point_id, variable, time, value) FROM STDIN") as copy:
            for variable, values in series.values.items():
                for when, value in zip(series.times, values, strict=True):
                    copy.write_row((point_id, variable, when, value))
                    n += 1
    return n


def rebuild(
    engine: Engine,
    raw: Archive,
    cache: Archive | None,
    register: Register,
    cfg: Inputs,
    *,
    read_pdf: Callable[[Path], str] = pdf_text.extract_text,
) -> dict[str, int]:
    """Replace the database's contents with what the archive and cache hold now. Returns row counts."""
    started = dt.datetime.now(dt.UTC)
    for archive in (raw, cache):
        if archive is not None and (problems := archive.verify()):
            raise ValueError(
                f"archive at {archive.root} has problems, e.g. {problems[0]}; run `swimrisk archive verify`"
            )
    copies, left = gather(raw, register, read_pdf=read_pdf)
    results = merge(copies)
    ratings, bad_tables = thesis.gather(raw, register, read_pdf=read_pdf)
    left_rows: list[dict[str, object]] = [{"found_in": x.where, "what": x.what, "reason": x.reason} for x in left]
    left_rows += [{"found_in": path, "what": s.title, "reason": s.reason} for path, s in bad_tables]
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {', '.join(_REBUILT)} RESTART IDENTITY CASCADE"))
        _insert(conn, m.Beach, [b.model_dump(include={"id", "name", "lat", "lon", "position"}) for b in register.beach])
        _insert(conn, m.RawFile, _raw_files(raw, "raw") + (_raw_files(cache, "cache") if cache else []))
        _insert(conn, m.ResultCopy, [_copy_row(c) for c in copies])
        _insert(conn, m.Result, [_result_row(r) for r in results])
        _insert(conn, m.MonthlyRating, [_rating_row(path, r) for path, r in ratings])
        _insert(conn, m.LeftOut, left_rows)
        n_series = _load_series(conn, cache, cfg) if cache else 0
        counts = {
            name: conn.execute(select(func.count()).select_from(m.Base.metadata.tables[name])).scalar_one()
            for name in _REBUILT
        }
        if counts["series_value"] != n_series:  # pragma: no cover - a guard against a silent COPY failure
            raise RuntimeError("series rows lost while loading")
        conn.execute(
            insert(m.Build).values(
                started_at=started,
                finished_at=dt.datetime.now(dt.UTC),
                raw_manifest_sha256=fingerprint(raw.manifest_path),
                cache_manifest_sha256=fingerprint(cache.manifest_path)
                if cache and cache.manifest_path.exists()
                else None,
                counts=counts,
            )
        )
    log.info("db.rebuilt", **counts)
    return counts


def _copy_row(c: Copy) -> dict[str, object]:
    return {
        "lab": c.lab,
        "beach_id": c.beach_id,
        "indicator": c.indicator.value,
        "sample_date": c.sample_date,
        "value": c.measurement.value,
        "qualifier": c.measurement.qualifier.value,
        "printed": c.printed,
        "public_by": c.public_by,
        "found_in": c.where,
        "status": c.status,
        "date_note": c.date_note,
    }


def _result_row(r: Result) -> dict[str, object]:
    return {
        "lab": r.lab,
        "beach_id": r.beach_id,
        "indicator": r.indicator.value,
        "sample_date": r.sample_date,
        "value": r.measurement.value,
        "qualifier": r.measurement.qualifier.value,
        "printed": r.printed,
        "public_by": r.public_by,
        "first_seen": r.first_seen,
        "n_copies": r.n_copies,
        "conflict": r.conflict,
        "all_printed": list(r.all_printed),
    }


def _rating_row(path: str, r: thesis.MonthlyRating) -> dict[str, object]:
    return {
        "source": thesis.SOURCE,
        "beach_id": r.beach_id,
        "indicator": r.indicator.value,
        "year": r.year,
        "month": r.month,
        "rating": r.rating.value,
        "found_in": path,
    }
