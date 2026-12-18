"""One command line for every job: ``swimrisk --help``."""

from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path
from typing import Annotated

import httpx
import structlog
import typer

from swimrisk import collect, forecast, model, model_v2, quality
from swimrisk.archive import Archive, ArchiveError
from swimrisk.beaches import register
from swimrisk.db import build as db_build
from swimrisk.db import engine as db_engine
from swimrisk.evaluation import bench, cwqm
from swimrisk.evaluation import report as evaluation_report
from swimrisk.inputs import inputs
from swimrisk.results import gather, merge
from swimrisk.settings import CACHE_DIR, REPO_ROOT, load_settings, load_sources
from swimrisk.sources import open_meteo
from swimrisk.weather import Rain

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


@archive_app.command("merge")
def archive_merge(
    source: Annotated[
        Path, typer.Argument(help="Another archive folder, e.g. a checkout of the data repository's raw/.")
    ],
    cache: Annotated[
        bool, typer.Option("--cache", help="Merge into the weather cache (data/cache) instead of the raw archive.")
    ] = False,
) -> None:
    """Copy in the files another archive holds and this one lacks (e.g. what the server collected)."""
    try:
        if cache:
            added = Archive(CACHE_DIR, refetchable=True).merge_from(Archive(source.resolve(), refetchable=True))
        else:
            added = Archive().merge_from(Archive(source.resolve()))
    except ArchiveError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
    for rel in added:
        typer.echo(f"Added {rel}")
    typer.echo(f"{len(added)} file(s) added.")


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


inputs_app = typer.Typer(help="Weather, ocean and river inputs.", no_args_is_help=True)
app.add_typer(inputs_app, name="inputs")


@inputs_app.command("fetch")
def inputs_fetch(
    dataset: Annotated[list[str] | None, typer.Option(help="Dataset id(s); default all.")] = None,
    until: Annotated[str | None, typer.Option(help="Last day (YYYY-MM-DD); default yesterday (UTC).")] = None,
    max_requests: Annotated[int, typer.Option(min=1, help="Stop after this many downloads.")] = 200,
    pause: Annotated[float, typer.Option(min=0, help="Seconds between downloads.")] = 2.0,
) -> None:
    """Download missing Open-Meteo inputs into data/cache. Safe to stop and run again."""
    cfg = inputs()
    chosen = dataset or sorted(cfg.datasets)
    unknown = sorted(set(chosen) - set(cfg.datasets))
    if unknown:
        raise typer.BadParameter(f"unknown dataset(s): {', '.join(unknown)}")
    now = dt.datetime.now(dt.UTC)
    last = dt.date.fromisoformat(until) if until else now.date() - dt.timedelta(days=1)
    chunks = [
        c for d in chosen for c in open_meteo.plan(d, cfg.datasets[d], open_meteo.points_for(d, cfg, register()), last)
    ]
    archive = Archive(CACHE_DIR, refetchable=True)
    with httpx.Client(timeout=120, headers={"User-Agent": open_meteo.USER_AGENT}, follow_redirects=False) as client:
        stored, limited = open_meteo.run(
            archive, client, cfg.datasets, chunks, now=now, max_requests=max_requests, pause=pause
        )
    left = sum(1 for _ in open_meteo.needed(archive, chunks))
    typer.echo(f"Stored {stored} files; {left} still to fetch.")
    if limited:
        typer.echo("Open-Meteo's free allowance is used up for now; run again later to carry on.", err=True)
        raise typer.Exit(code=2)


@app.command("collect")
def collect_cmd() -> None:
    """Save today's city results page and any new results sheet into data/raw. Run daily on the server."""
    archive = Archive()
    with httpx.Client(timeout=60, headers={"User-Agent": collect.USER_AGENT}, follow_redirects=False) as client:
        outcome = collect.run(archive, client)
    for rel in outcome.stored:
        typer.echo(f"Stored {rel}")
    for rel in outcome.unchanged:
        typer.echo(f"Unchanged since {rel}")
    for problem in outcome.problems:
        typer.echo(f"Problem: {problem}", err=True)
    if outcome.problems:
        raise typer.Exit(code=1)


db_app = typer.Typer(help="The database (address in SWIMRISK_DATABASE_URL).", no_args_is_help=True)
app.add_typer(db_app, name="db")


@db_app.command("upgrade")
def db_upgrade() -> None:
    """Create or update the database tables."""
    db_engine.upgrade()
    typer.echo("Database tables are up to date.")


@db_app.command("rebuild")
def db_rebuild(
    with_inputs: Annotated[
        bool, typer.Option(help="Also load weather, ocean and river inputs from data/cache.")
    ] = True,
) -> None:
    """Replace the database's contents with what the archive (and cache) hold now."""
    cache = Archive(CACHE_DIR, refetchable=True) if with_inputs else None
    engine = db_engine.connect()
    try:
        counts = db_build.rebuild(engine, Archive(), cache, register(), inputs())
    finally:
        engine.dispose()
    typer.echo("Rebuilt: " + ", ".join(f"{k} {v}" for k, v in counts.items()))


report_app = typer.Typer(help="Reports.", no_args_is_help=True)
app.add_typer(report_app, name="report")


@report_app.command("quality")
def report_quality(
    out: Annotated[Path, typer.Option(help="Where to write the report.")] = REPO_ROOT / "reports" / "data-quality.md",
) -> None:
    """Write the data-quality report (what we hold, what is missing, what was left out)."""
    archive = Archive()
    copies, left = gather(archive, register())
    cache = Archive(CACHE_DIR, refetchable=True) if (CACHE_DIR / "MANIFEST.jsonl").exists() else None
    text = quality.report(
        merge(copies),
        copies,
        left,
        register(),
        cache=cache,
        unsafe=load_settings().thresholds.unsafe_ecoli,
        today=dt.datetime.now(load_settings().forecast.zone).date(),
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n", encoding="utf-8")
    typer.echo(f"Wrote {out}")


evaluate_app = typer.Typer(help="The test bench (docs/EVALUATION.md).", no_args_is_help=True)
app.add_typer(evaluate_app, name="evaluate")


@evaluate_app.command("run")
def evaluate_run(
    out: Annotated[Path | None, typer.Option(help="Where to write the report.")] = None,
    site_summary: Annotated[Path, typer.Option(help="Where to write the headline scores for the website.")] = REPO_ROOT
    / "site"
    / "data"
    / "accuracy.json",
    public_cwqm: Annotated[
        bool, typer.Option(help="Show CWQM's scores on the website (only with Andrew's yes).")
    ] = False,
    until: Annotated[str | None, typer.Option(help="Last sample day scored (YYYY-MM-DD); default today.")] = None,
    rounds: Annotated[int | None, typer.Option(help="Bootstrap rounds; default from settings.")] = None,
    trial_v2: Annotated[
        bool, typer.Option(help="Also score Engine v2 (rain) from the weather cache; writes a trial report only.")
    ] = False,
) -> None:
    """Score the engine, the simple guesses and CWQM on every past city E. coli sample and write the report."""
    settings = load_settings()
    today = dt.datetime.now(settings.forecast.zone).date()
    last = dt.date.fromisoformat(until) if until else today
    reg = register()
    copies, _ = gather(Archive(), reg)
    days, left = bench.targets(merge(copies), settings.thresholds.unsafe_ecoli)
    fold_list = bench.folds(last, settings.evaluation.development_start)
    leads = range(settings.forecast.horizon_days + 1)
    knowledge = bench.Knowledge(days, bench.statuses_from(copies))
    forecasts = [
        *model.walk_forward(days, knowledge, fold_list, leads, settings.decision.warn_above),
        *bench.run(days, knowledge, fold_list, leads),
        *cwqm.forecasts(cwqm.load(cwqm.REPLAY_FILES, reg), days, fold_list, settings.thresholds.unsafe_ecoli),
    ]
    if trial_v2:
        rain = Rain.load(Archive(CACHE_DIR, refetchable=True), inputs(), reg, settings.forecast.zone)
        forecasts += model.walk_forward(
            days, knowledge, fold_list, leads, settings.decision.warn_above, model_v2.variant(rain)
        )
    setup = evaluation_report.Setup(
        warn_at=settings.decision.warn_above,
        miss_cost=settings.decision.miss_cost,
        threshold=settings.thresholds.unsafe_ecoli,
        rounds=rounds or settings.evaluation.bootstrap_rounds,
        seed=settings.evaluation.seed,
        leads=tuple(leads),
        beach_names={b.id: b.name for b in reg.beach},
        today=today,
    )
    text = evaluation_report.write(forecasts, days, left, fold_list, bench.soon_after_another(days), setup)
    if trial_v2:
        target = out or REPO_ROOT / "reports" / f"evaluation-v{model_v2.VERSION}-trial-{today.isoformat()}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        typer.echo(f"Wrote {target} (trial: the website summary is unchanged)")
        return
    site_summary.parent.mkdir(parents=True, exist_ok=True)
    site_summary.write_text(
        json.dumps(evaluation_report.summary(forecasts, fold_list, setup, with_cwqm=public_cwqm), indent=1),
        encoding="utf-8",
    )
    target = out or REPO_ROOT / "reports" / f"evaluation-v{model.VERSION}-{today.isoformat()}.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    typer.echo(f"Wrote {target}")


@app.command("forecast")
def forecast_command(
    out: Annotated[Path, typer.Option(help="Where to write the forecast JSON.")] = REPO_ROOT
    / "site"
    / "data"
    / "forecast.json",
) -> None:
    """Forecast every beach for today and the next days, and write the JSON the website reads."""
    settings = load_settings()
    reg = register()
    copies, _ = gather(Archive(), reg)
    results = merge(copies)
    days, _ = bench.targets(results, settings.thresholds.unsafe_ecoli)
    made = forecast.make(results, copies, days, reg, settings, dt.datetime.now(dt.UTC))
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(made.model_dump_json(indent=1), encoding="utf-8")
    tmp.replace(out)
    typer.echo(f"Wrote {out} ({len(made.beaches)} beaches, issued {made.issue_date})")
