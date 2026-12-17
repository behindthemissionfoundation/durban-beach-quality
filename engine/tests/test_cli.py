import datetime as dt

import httpx
from typer.testing import CliRunner

from swimrisk import cli
from swimrisk.archive import Archive

runner = CliRunner()
_REAL_CLIENT = httpx.Client


def test_check_config():
    r = runner.invoke(cli.app, ["check-config"])
    assert r.exit_code == 0, r.output
    assert "Settings OK" in r.output


def test_import_then_verify(tmp_path, monkeypatch):
    (tmp_path / "site").mkdir()
    (tmp_path / "site/wayback_20240101120000.html").write_text("<html>")
    (tmp_path / "pdf").mkdir()
    (tmp_path / "pdf/a.pdf").write_bytes(b"%PDF")
    (tmp_path / "notes.csv").write_text("a,b")
    monkeypatch.setattr(cli, "Archive", lambda: Archive(tmp_path))
    r = runner.invoke(cli.app, ["archive", "import-legacy"])
    assert r.exit_code == 0, r.output
    a = Archive(tmp_path)
    wb = a.get("site/wayback_20240101120000.html")
    assert wb is not None and wb.source == "city_site" and wb.retrieved_at is not None
    assert a.get("pdf/a.pdf").source == "city_pdf"
    assert runner.invoke(cli.app, ["archive", "verify"]).exit_code == 0
    (tmp_path / "pdf/a.pdf").write_bytes(b"changed")
    r = runner.invoke(cli.app, ["archive", "verify"])
    assert r.exit_code == 1
    assert "changed: pdf/a.pdf" in r.output


def _fake_client(handler):
    def make(**kwargs):
        kwargs.pop("follow_redirects", None)
        return _REAL_CLIENT(transport=httpx.MockTransport(handler), **kwargs)

    return make


def test_inputs_fetch(tmp_path, monkeypatch):
    def handler(request):
        start = request.url.params["start_date"]
        return httpx.Response(200, json={"daily": {"time": [start], "river_discharge": [1.5]}})

    monkeypatch.setattr(cli, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(cli.httpx, "Client", _fake_client(handler))
    r = runner.invoke(
        cli.app,
        ["inputs", "fetch", "--dataset", "river", "--until", "2008-01-01", "--max-requests", "3", "--pause", "0"],
    )
    assert r.exit_code == 0, r.output
    assert "Stored 3 files; 5 still to fetch." in r.output

    limited = _fake_client(lambda request: httpx.Response(429))
    monkeypatch.setattr(cli.httpx, "Client", limited)
    r = runner.invoke(cli.app, ["inputs", "fetch", "--dataset", "river", "--until", "2008-01-01"])
    assert r.exit_code == 2
    assert "allowance" in r.output


def test_inputs_fetch_rejects_unknown_dataset():
    r = runner.invoke(cli.app, ["inputs", "fetch", "--dataset", "nope"])
    assert r.exit_code != 0


def test_archive_merge_command(tmp_path, monkeypatch):
    here, there = tmp_path / "here", tmp_path / "there"
    for root, files in ((here, {}), (there, {"site/new.html": b"new"})):
        root.mkdir()
        archive = Archive(root)
        for rel, content in files.items():
            archive.store(
                content,
                rel,
                "city_site",
                url="https://example.org/",
                retrieved_at=dt.datetime(2027, 1, 1, tzinfo=dt.UTC),
            )
        archive.save()
    monkeypatch.setattr(cli, "Archive", lambda root=here: Archive(root))
    ok = CliRunner().invoke(cli.app, ["archive", "merge", str(there)])
    assert ok.exit_code == 0, ok.output
    assert "Added site/new.html" in ok.output
    (there / "site" / "new.html").write_bytes(b"tampered")
    bad = CliRunner().invoke(cli.app, ["archive", "merge", str(there)])
    assert bad.exit_code == 1


def test_archive_merge_into_the_cache(tmp_path, monkeypatch):
    here, there = tmp_path / "cache", tmp_path / "there"
    for root in (here, there):
        root.mkdir()
    remote = Archive(there, refetchable=True)
    remote.store(
        b"{}",
        "open_meteo/x.json",
        "open_meteo",
        url="https://example.org/",
        retrieved_at=dt.datetime(2027, 1, 1, tzinfo=dt.UTC),
    )
    remote.save()
    Archive(here, refetchable=True).save()
    monkeypatch.setattr(cli, "CACHE_DIR", here)
    r = CliRunner().invoke(cli.app, ["archive", "merge", "--cache", str(there)])
    assert r.exit_code == 0, r.output
    assert Archive(here, refetchable=True).get("open_meteo/x.json") is not None
