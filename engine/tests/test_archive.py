import datetime as dt

import pytest
from pydantic import ValidationError

from swimrisk.archive import Archive, ArchiveError, Entry, fingerprint

NOW = dt.datetime(2026, 12, 17, 8, 0, tzinfo=dt.UTC)


def test_store_lists_the_file_and_survives_reload(tmp_path):
    a = Archive(tmp_path)
    e = a.store(b"hello", "pdf/x.pdf", "city_pdf", url="https://example.org/x.pdf", retrieved_at=NOW)
    a.save()
    b = Archive(tmp_path)
    assert b.get("pdf/x.pdf") == e
    assert e.sha256 == fingerprint(tmp_path / "pdf/x.pdf")
    assert b.verify() == []


def test_storing_identical_content_again_is_harmless(tmp_path):
    a = Archive(tmp_path)
    first = a.store(b"same", "pdf/x.pdf", "city_pdf", url="u", retrieved_at=NOW)
    assert a.store(b"same", "pdf/x.pdf", "city_pdf", url="u", retrieved_at=NOW) == first


def test_never_overwrites_a_different_file(tmp_path):
    a = Archive(tmp_path)
    a.store(b"original", "pdf/x.pdf", "city_pdf", url="u", retrieved_at=NOW)
    with pytest.raises(ArchiveError):
        a.store(b"tampered", "pdf/x.pdf", "city_pdf", url="u", retrieved_at=NOW)
    assert (tmp_path / "pdf/x.pdf").read_bytes() == b"original"


def test_verify_finds_changed_missing_and_unlisted_files(tmp_path):
    a = Archive(tmp_path)
    a.store(b"one", "a.txt", "secondary", url="u", retrieved_at=NOW)
    a.store(b"two", "b.txt", "secondary", url="u", retrieved_at=NOW)
    a.save()
    (tmp_path / "a.txt").write_bytes(b"ONE")
    (tmp_path / "b.txt").unlink()
    (tmp_path / "c.txt").write_bytes(b"three")
    assert Archive(tmp_path).verify() == ["changed: a.txt", "missing: b.txt", "not listed: c.txt"]


def test_register_refuses_a_changed_file(tmp_path):
    a = Archive(tmp_path)
    (tmp_path / "f.txt").write_bytes(b"v1")
    a.register("f.txt", "secondary")
    (tmp_path / "f.txt").write_bytes(b"v2")
    with pytest.raises(ArchiveError):
        a.register("f.txt", "secondary")


@pytest.mark.parametrize("path", ["../escape.txt", "/etc/passwd", "a/../../b", "a\\b", "", "MANIFEST.jsonl"])
def test_unsafe_paths_are_refused(tmp_path, path):
    with pytest.raises((ValidationError, ArchiveError)):
        Archive(tmp_path).store(b"x", path, "secondary", url="u", retrieved_at=NOW)
    assert not (tmp_path.parent / "escape.txt").exists()


def test_unknown_sources_and_naive_times_are_refused(tmp_path):
    with pytest.raises(ValidationError):
        Archive(tmp_path).store(b"x", "x", "not_a_source", url="u", retrieved_at=NOW)
    with pytest.raises(ValidationError):
        Entry(path="x", sha256="0" * 64, bytes=1, source="secondary", retrieved_at=dt.datetime(2026, 1, 1))  # noqa: DTZ001


def test_a_corrupt_manifest_stops_everything(tmp_path):
    (tmp_path / "MANIFEST.jsonl").write_text('{"path": "x"}\n')
    with pytest.raises(ArchiveError):
        Archive(tmp_path)


def test_duplicate_manifest_lines_stop_everything(tmp_path):
    line = Entry(path="x", sha256="0" * 64, bytes=1, source="secondary").model_dump_json()
    (tmp_path / "MANIFEST.jsonl").write_text(f"{line}\n{line}\n")
    with pytest.raises(ArchiveError):
        Archive(tmp_path)


def _archive_with(root, files):
    archive = Archive(root)
    for rel, content in files.items():
        archive.store(
            content, rel, "city_site", url="https://example.org/", retrieved_at=dt.datetime(2027, 1, 1, tzinfo=dt.UTC)
        )
    archive.save()
    return archive


def test_merge_copies_only_what_is_missing(tmp_path):
    here = _archive_with(tmp_path / "here", {"site/a.html": b"a"})
    there = _archive_with(tmp_path / "there", {"site/a.html": b"a", "site/b.html": b"b", "pdf/c.pdf": b"%PDF c"})
    assert here.merge_from(there) == ["pdf/c.pdf", "site/b.html"]
    reopened = Archive(tmp_path / "here")
    assert reopened.verify() == []
    assert reopened.get("site/b.html") == there.get("site/b.html")
    assert reopened.merge_from(there) == []


def test_merge_refuses_differences_and_unsound_archives(tmp_path):
    here = _archive_with(tmp_path / "here", {"site/a.html": b"a"})
    there = _archive_with(tmp_path / "there", {"site/a.html": b"changed"})
    with pytest.raises(ArchiveError, match="differ"):
        here.merge_from(there)
    (tmp_path / "there" / "site" / "extra.html").write_bytes(b"unlisted")
    with pytest.raises(ArchiveError, match="problems"):
        here.merge_from(Archive(tmp_path / "there"))
    assert not (tmp_path / "here" / "site" / "extra.html").exists()
