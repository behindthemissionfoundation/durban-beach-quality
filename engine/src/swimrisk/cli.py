"""One command line for every job: ``swimrisk --help``."""

from __future__ import annotations

import datetime as dt
import re

import structlog
import typer

from swimrisk.archive import Archive
from swimrisk.settings import load_settings, load_sources

app = typer.Typer(help="Beach water-quality engine for Durban.", no_args_is_help=True)
archive_app = typer.Typer(help="The raw-file archive.", no_args_is_help=True)
app.add_typer(archive_app, name="archive")
log = structlog.get_logger()

_WAYBACK = re.compile(r"^site/wayback_(\d{14})\.html$")
_LIVE = re.compile(r"^site/live_(\d{8})\.html$")


@app.command()
def check_config() -> None:
    """Load and validate config/settings.toml and config/sources.toml."""
    s = load_settings()
    src = load_sources()
    typer.echo(f"Settings OK (warn above {s.decision.warn_above:.0%} chance). {len(src)} sources registered.")


@archive_app.command("verify")
def archive_verify() -> None:
    """Check that every raw file is listed and unchanged. Exits with an error if not."""
    problems = Archive().verify()
    for p in problems:
        typer.echo(p, err=True)
    if problems:
        raise typer.Exit(code=1)
    typer.echo("Archive OK.")


def _guess_source(rel: str) -> tuple[str, str | None, dt.datetime | None]:
    """Source, URL and fetch time for a file the prototype saved, from its folder and name."""
    if m := _WAYBACK.match(rel):
        stamp = m.group(1)
        when = dt.datetime.strptime(stamp, "%Y%m%d%H%M%S").replace(tzinfo=dt.UTC)
        return "city_site", f"https://web.archive.org/web/{stamp}/https://beachwater.durban.gov.za/", when
    if _LIVE.match(rel):
        return "city_site", "https://beachwater.durban.gov.za/", None
    if rel.startswith("pdf/"):
        return "city_pdf", None, None
    return "secondary", None, None


@archive_app.command("import-legacy")
def archive_import_legacy() -> None:
    """List the files the prototype collected (data/raw) in the manifest, once. Never changes the files."""
    archive = Archive()
    added = 0
    for rel in archive.files_on_disk():
        if archive.get(rel) is not None:
            continue
        source, url, when = _guess_source(rel)
        archive.register(rel, source, url=url, retrieved_at=when, note="collected by the prototype")
        added += 1
    archive.save()
    log.info("archive.import_legacy", added=added, total=len(archive.entries))
    typer.echo(f"Listed {added} files; the archive now lists {len(archive.entries)}.")
