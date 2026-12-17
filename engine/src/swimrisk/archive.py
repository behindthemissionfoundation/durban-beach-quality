"""The raw-file archive: every original document, exactly as received, with a fingerprint.

Rules (docs/STANDARDS.md, section 2):
- a raw file is never changed or overwritten once stored;
- every raw file is listed in the manifest with its SHA-256 fingerprint, size, source and, where known, where and when
  it was fetched;
- ``verify`` finds files that are missing, changed, or not listed.

The manifest is a JSON Lines file (one entry per line, sorted by path) so that changes are easy to review in git.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import re
from collections.abc import Iterable
from pathlib import Path, PurePosixPath

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

from swimrisk.settings import RAW_DIR, sources

MANIFEST_NAME = "MANIFEST.jsonl"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_CHUNK = 1 << 20


class Entry(BaseModel):
    """One raw file in the archive."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="Path relative to the archive folder, with forward slashes")
    sha256: str
    bytes: int = Field(ge=0)
    source: str
    url: str | None = None
    retrieved_at: AwareDatetime | None = None
    note: str | None = None

    @field_validator("path")
    @classmethod
    def _safe_relative_path(cls, value: str) -> str:
        p = PurePosixPath(value)
        if p.is_absolute() or ".." in p.parts or "\\" in value or not value or value == MANIFEST_NAME:
            raise ValueError(f"unsafe or reserved archive path: {value!r}")
        return value

    @field_validator("sha256")
    @classmethod
    def _looks_like_sha256(cls, value: str) -> str:
        if not _SHA256.match(value):
            raise ValueError("sha256 must be 64 lowercase hex characters")
        return value

    @field_validator("source")
    @classmethod
    def _registered_source(cls, value: str) -> str:
        if value not in sources():
            raise ValueError(f"source {value!r} is not in config/sources.toml")
        return value


class ArchiveError(Exception):
    """Raised when an operation would break an archive rule."""


def fingerprint(path: Path) -> str:
    """SHA-256 of a file's bytes."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(_CHUNK):
            h.update(chunk)
    return h.hexdigest()


class Archive:
    """The archive folder and its manifest."""

    def __init__(self, root: Path = RAW_DIR, *, refetchable: bool = False) -> None:
        """Open the archive at ``root`` (default: data/raw).

        ``refetchable`` marks a cache of files that can be downloaded again at any time (data/cache): only there may a
        file be discarded, and only to replace an incomplete download with a fuller one.
        """
        self.root = root
        self.refetchable = refetchable
        self.manifest_path = root / MANIFEST_NAME
        self._entries: dict[str, Entry] = {}
        if self.manifest_path.exists():
            for number, line in enumerate(self.manifest_path.read_text(encoding="utf-8").splitlines(), start=1):
                if not line.strip():
                    continue
                try:
                    entry = Entry.model_validate_json(line)
                except ValueError as exc:
                    raise ArchiveError(f"{self.manifest_path}:{number}: {exc}") from exc
                if entry.path in self._entries:
                    raise ArchiveError(f"{self.manifest_path}:{number}: {entry.path} listed twice")
                self._entries[entry.path] = entry

    @property
    def entries(self) -> list[Entry]:
        """All entries, sorted by path."""
        return [self._entries[k] for k in sorted(self._entries)]

    def get(self, path: str) -> Entry | None:
        """The entry for a relative path, if listed."""
        return self._entries.get(path)

    def _abs(self, rel: str) -> Path:
        return self.root / PurePosixPath(rel)

    def save(self) -> None:
        """Write the manifest, sorted, one JSON object per line."""
        lines = [e.model_dump_json(exclude_none=True) for e in self.entries]
        tmp = self.manifest_path.with_suffix(".tmp")
        tmp.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
        tmp.replace(self.manifest_path)

    def register(
        self,
        rel: str,
        source: str,
        *,
        url: str | None = None,
        retrieved_at: dt.datetime | None = None,
        note: str | None = None,
    ) -> Entry:
        """List a file that is already in the archive folder. Listing the same unchanged file again does nothing."""
        path = self._abs(rel)
        if not path.is_file() or path.is_symlink():
            raise ArchiveError(f"not a regular file in the archive: {rel}")
        entry = Entry(
            path=rel,
            sha256=fingerprint(path),
            bytes=path.stat().st_size,
            source=source,
            url=url,
            retrieved_at=retrieved_at,
            note=note,
        )
        old = self._entries.get(rel)
        if old is not None:
            if old.sha256 != entry.sha256:
                raise ArchiveError(f"{rel} has changed since it was archived: raw files must never change")
            return old
        self._entries[rel] = entry
        return entry

    def store(
        self,
        content: bytes,
        rel: str,
        source: str,
        *,
        url: str,
        retrieved_at: dt.datetime,
        note: str | None = None,
    ) -> Entry:
        """Save newly fetched bytes as a new raw file and list it. Never overwrites a different file."""
        path = self._abs(rel)
        Entry(path=rel, sha256="0" * 64, bytes=0, source=source)  # validate the path and source before writing
        if path.exists():
            if path.read_bytes() == content:
                return self.register(rel, source, url=url, retrieved_at=retrieved_at, note=note)
            raise ArchiveError(f"{rel} already exists with different content")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:  # "x": fail rather than overwrite if the file appears meanwhile
            f.write(content)
        return self.register(rel, source, url=url, retrieved_at=retrieved_at, note=note)

    def discard(self, rel: str) -> None:
        """Remove a file and its entry. Allowed only in a refetchable cache; raw files are never deleted."""
        if not self.refetchable:
            raise ArchiveError("raw files are never deleted")
        if self._entries.pop(rel, None) is None:
            raise ArchiveError(f"not listed: {rel}")
        self._abs(rel).unlink(missing_ok=True)

    def merge_from(self, other: Archive) -> list[str]:
        """Copy in every file the other archive lists and this one lacks, with its entry. Returns the paths added.

        Used to bring the server's collected files into the development copy. Both archives must be sound, and a path
        both list must hold the same bytes in both: raw files never change, so a difference is an error, never a merge.
        """
        for archive in (self, other):
            if problems := archive.verify():
                raise ArchiveError(f"archive at {archive.root} has problems, e.g. {problems[0]}")
        clashes = [e.path for e in other.entries if (mine := self.get(e.path)) and mine.sha256 != e.sha256]
        if clashes:
            raise ArchiveError(f"{len(clashes)} file(s) differ between the archives, e.g. {clashes[0]}")
        added: list[str] = []
        for entry in other.entries:
            if self.get(entry.path) is not None:
                continue
            content = other._abs(entry.path).read_bytes()
            path = self._abs(entry.path)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:  # never overwrite a file that is on disk but not listed
                f.write(content)
            self._entries[entry.path] = entry
            added.append(entry.path)
        self.save()
        return added

    def files_on_disk(self) -> Iterable[str]:
        """Every regular file under the archive folder except the manifest, as relative paths."""
        for p in sorted(self.root.rglob("*")):
            if p.is_file() and p != self.manifest_path:
                yield p.relative_to(self.root).as_posix()

    def verify(self) -> list[str]:
        """Check every rule. Returns a list of problems; an empty list means the archive is sound."""
        problems: list[str] = []
        on_disk = set(self.files_on_disk())
        for entry in self.entries:
            path = self._abs(entry.path)
            if entry.path not in on_disk:
                problems.append(f"missing: {entry.path}")
            elif path.stat().st_size != entry.bytes or fingerprint(path) != entry.sha256:
                problems.append(f"changed: {entry.path}")
        problems.extend(f"not listed: {rel}" for rel in sorted(on_disk - set(self._entries)))
        return problems
