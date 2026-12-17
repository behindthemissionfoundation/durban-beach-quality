"""The daily collector, against a fake web server: it stores only what it should, and never overwrites."""

import datetime as dt

import httpx
import pytest
from typer.testing import CliRunner

from swimrisk import cli, collect
from swimrisk.archive import Archive

NOW = dt.datetime(2027, 1, 5, 4, 0, tzinfo=dt.UTC)
PAGE = b"<html><script>var currentBeaches = [];</script></html>"
SHEET = "https://www.durban.gov.za/uploads/0000/12/2027/01/04/beachresults4jan2027.pdf"
LISTING = f"""<a href="{SHEET}">Results</a>
<a href="/uploads/0000/6/2025/10/06/spaza-shops-query.pdf">Spaza</a>
<a href="https://evil.example/uploads/0000/1/2027/01/04/beach.pdf">elsewhere</a>
<a href="/uploads/0000/13/2027/01/02/Beach-Water-Quality-2-Jan.PDF">relative</a>
<a href="{SHEET}">again</a>""".encode()


def server(routes):
    def handler(request: httpx.Request) -> httpx.Response:
        reply = routes.get(str(request.url))
        if reply is None:
            return httpx.Response(404)
        return reply if isinstance(reply, httpx.Response) else httpx.Response(200, content=reply)

    return httpx.Client(transport=httpx.MockTransport(handler))


def routes(**changes):
    base = {
        collect.SITE_URL: PAGE,
        collect.SHEETS_URL: LISTING,
        SHEET: b"%PDF-1.4 sheet",
        "https://www.durban.gov.za/uploads/0000/13/2027/01/02/Beach-Water-Quality-2-Jan.PDF": b"%PDF-1.4 other",
    }
    return base | changes


def test_sheet_links_keep_only_city_beach_sheets():
    assert collect.sheet_links(LISTING) == [
        (
            "https://www.durban.gov.za/uploads/0000/13/2027/01/02/Beach-Water-Quality-2-Jan.PDF",
            "pdf/www.durban.gov.za_2027-01-02-beach-water-quality-2-jan.pdf",
        ),
        (SHEET, "pdf/www.durban.gov.za_2027-01-04-beachresults4jan2027.pdf"),
    ]


def test_first_run_stores_everything_and_second_run_nothing(tmp_path):
    archive = Archive(tmp_path)
    with server(routes()) as client:
        first = collect.run(archive, client, now=lambda: NOW)
        second = collect.run(Archive(tmp_path), client, now=lambda: NOW + dt.timedelta(hours=12))
    assert first.problems == second.problems == ()
    assert first.stored == (
        "site/live_20270105040000.html",
        "pdf/www.durban.gov.za_2027-01-02-beach-water-quality-2-jan.pdf",
        "pdf/www.durban.gov.za_2027-01-04-beachresults4jan2027.pdf",
    )
    assert second.stored == ()
    assert second.unchanged == ("site/live_20270105040000.html",)
    reopened = Archive(tmp_path)
    assert reopened.verify() == []
    entry = reopened.get("pdf/www.durban.gov.za_2027-01-04-beachresults4jan2027.pdf")
    assert entry is not None
    assert (entry.source, entry.url, entry.retrieved_at, entry.note) == ("city_pdf", SHEET, NOW, collect.NOTE)


def test_a_changed_page_is_stored_again(tmp_path):
    with server(routes()) as client:
        collect.run(Archive(tmp_path), client, now=lambda: NOW)
    with server(routes(**{collect.SITE_URL: PAGE + b"<!-- new -->"})) as client:
        out = collect.run(Archive(tmp_path), client, now=lambda: NOW + dt.timedelta(days=1))
    assert out.stored == ("site/live_20270106040000.html",)


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        ({collect.SITE_URL: b"<html>maintenance</html>"}, "results page: "),
        ({collect.SITE_URL: httpx.Response(302, headers={"location": "https://elsewhere.example/"})}, "HTTP 302"),
        ({collect.SITE_URL: b"x" * (collect.MAX_PAGE_BYTES + 1)}, "more than"),
        ({collect.SHEETS_URL: b"<html>no links</html>"}, "no results sheets linked"),
        ({SHEET: b"<html>not found page</html>"}, "not a PDF"),
        ({SHEET: httpx.Response(500)}, "HTTP 500"),
    ],
)
def test_problems_are_reported_and_nothing_bad_is_stored(tmp_path, change, problem):
    with server(routes(**change)) as client:
        out = collect.run(Archive(tmp_path), client, now=lambda: NOW)
    assert any(problem in p for p in out.problems), out.problems
    archive = Archive(tmp_path)
    assert archive.verify() == []
    for e in archive.entries:
        content = (tmp_path / e.path).read_bytes()
        assert content == PAGE or content.startswith(b"%PDF")


def test_network_failure_is_a_problem_not_a_crash(tmp_path):
    def broken(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no route", request=request)

    with httpx.Client(transport=httpx.MockTransport(broken)) as client:
        out = collect.run(Archive(tmp_path), client, now=lambda: NOW)
    assert out.stored == ()
    assert len(out.problems) == 2


def test_command_exit_codes(tmp_path, monkeypatch):
    real_client = httpx.Client
    monkeypatch.setattr(cli, "Archive", lambda: Archive(tmp_path))

    def fake(answers):
        def make(**_kwargs):
            return real_client(
                transport=httpx.MockTransport(lambda r: httpx.Response(200, content=answers[str(r.url)]))
            )

        return make

    monkeypatch.setattr(cli.httpx, "Client", fake(routes()))
    ok = CliRunner().invoke(cli.app, ["collect"])
    assert ok.exit_code == 0, ok.output
    assert "Stored site/live_" in ok.output
    again = CliRunner().invoke(cli.app, ["collect"])
    assert "Unchanged since" in again.output
    monkeypatch.setattr(cli.httpx, "Client", fake(routes(**{collect.SITE_URL: b"down"})))
    bad = CliRunner().invoke(cli.app, ["collect"])
    assert bad.exit_code == 1
