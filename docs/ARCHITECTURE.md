# Architecture

## In plain words
The engine works like a newsroom with a strict fact-checking desk:

1. **Collectors** fetch new information (city lab results, weather, ocean data, spill reports) and file the originals,
   untouched, in the archive.
2. **Readers** turn those originals into clean, checked records in the database. Anything that looks wrong is set aside
   with a note.
3. **The forecaster** works out, for every beach, the chance of unsafe water today and for the next 3 days, plus the beach's
   national grade. A sewage-spill alert or official closure always overrides it.
4. **The test bench** checks every version of the forecaster against real lab results it has never seen, and against the
   yardsticks. Nothing goes public without passing.
5. **The public site and open data** show the results in plain language, in three languages, on any phone.

## Parts

| Part | Folder | Tool | Why this tool |
|---|---|---|---|
| Engine (collectors, readers, forecaster, test bench) | `engine/` | Python 3.13, managed with uv | The standard for scientific work; best libraries for statistics, PDFs and data |
| Database | (server) | PostgreSQL 16 (+ PostGIS for maps later) | Reliable, free, handles time series and maps, strict about data types |
| Public API (read-only) | `engine/src/swimrisk/api/` | FastAPI | Typed, validates every request, documents itself (OpenAPI) |
| Website | `web/` | Next.js + TypeScript, MapLibre maps | Mainstream and well supported; pre-built pages are fast on cheap phones; easy translations |
| Servers | `deploy/` | Docker Compose behind Caddy | Same setup on both servers; Caddy gives automatic HTTPS |
| Checks | `.github/workflows/` | GitHub Actions | Every change tested automatically |

`swimrisk` is an internal code name only; the public name will follow the foundation's naming decision.

## Engine layout
```
engine/src/swimrisk/
  settings.py        all choices, validated when loaded (config/settings.toml)
  archive.py         the raw-file archive and its manifest (fingerprints, sources, dates)
  domain.py          the core records: beaches, lab results (with "<10"-style limits), sources
  sources/           one module per source: fetch() saves originals, parse() returns checked records
  store/             database tables and migrations (SQLAlchemy + Alembic)
  features/          inputs for the forecaster, built only from what was known at the time
  models/            yardsticks and forecasters behind one shared interface
  evaluation/        the test bench: walk-forward scoring, measures, reports
  publish/           ratings, grades and open-data files for the public
  api/               the read-only public API
  cli.py             one command line for every job (`swimrisk collect`, `swimrisk score`, ...)
```

## Servers
Andrew has two Linux servers. Plan: server 1 runs the live site, API, database and scheduled jobs; server 2 runs a
staging copy for testing releases and holds encrypted backups of server 1. Andrew deploys; the steps are in
`docs/DEPLOYMENT.md` (to be written with the deployment milestone).

## The earlier prototype
The first prototype (scripts in `legacy/`) is kept, unchanged, for reference and to reproduce its results, which are the
benchmark the new engine must beat. The new engine does not import from it. Lessons learned from it are carried over as
written notes (`docs/LESSONS.md`) and as automated tests.

## Milestones
1. **Foundations:** standards, structure, automatic checks, settings, raw archive and manifest. *(in progress)*
2. **Data:** readers for every source rewritten with tests on real documents; database; data-quality report.
3. **Test bench:** evaluation protocol written first, then yardsticks and the prototype's results reproduced.
4. **Forecaster:** new inputs (spill data if found, rivers, ocean, sunlight), new models, scored honestly.
5. **API and open data.**
6. **Website:** design, three languages, accessibility checks.
7. **Deployment:** servers, backups, monitoring, then the specialist review before anything is public.
