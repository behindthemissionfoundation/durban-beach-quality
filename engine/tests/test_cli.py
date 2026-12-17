from typer.testing import CliRunner

from swimrisk import cli
from swimrisk.archive import Archive

runner = CliRunner()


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
