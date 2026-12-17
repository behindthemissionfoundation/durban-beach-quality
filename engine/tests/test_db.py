import datetime as dt
import json

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, select, text
from sqlalchemy.exc import IntegrityError

from swimrisk.archive import Archive
from swimrisk.beaches import register
from swimrisk.db import build
from swimrisk.db import engine as db_engine
from swimrisk.db import models as m
from swimrisk.inputs import inputs

pytestmark = pytest.mark.db
NOW = dt.datetime(2026, 12, 17, 8, tzinfo=dt.UTC)
SHEET = "Beach Water Quality\n03/12/2025 NORTH BEACH 1 200 CLOSED\n03/12/2025 SOUTH BEACH <10 OPEN\n"
ROW = "2025-12-04,4 Dec,2025-12-08,North Beach,E. coli,900,Talbot,page,https://x.org/a,\n"
SNIPPET = "2025-12-04,4 Dec,2025-12-08,North Beach,E. coli,900,Talbot,snippet,https://x.org/b,\n"


def _archives(tmp_path):
    raw = Archive(tmp_path / "raw")
    raw.store(b"%PDF fake", "pdf/x_2025-12-10-results.pdf", "city_pdf", url="https://x.org/s.pdf", retrieved_at=NOW)
    header = "sample_date,date_raw,published_date,beach,indicator,value_raw,sampler,source_type,source_url,note\n"
    raw.store((header + ROW + SNIPPET).encode(), "secondary/readings.csv", "secondary", url=None, retrieved_at=NOW)
    raw.save()
    cache = Archive(tmp_path / "cache", refetchable=True)
    reply = {
        "latitude": -29.82,
        "longitude": 30.97,
        "daily": {"time": ["2025-12-01", "2025-12-02"], "river_discharge": [3.5, None]},
    }
    cache.store(
        json.dumps(reply).encode(),
        "open_meteo/river/-29.825_30.975/2025-to-2025-12-02.json",
        "open_meteo",
        url="https://flood-api.open-meteo.com/v1/flood",
        retrieved_at=NOW,
    )
    cache.save()
    return raw, cache


def test_migrations_match_the_tables(db_url):
    engine = create_engine(db_url)
    with engine.connect() as conn:
        assert compare_metadata(MigrationContext.configure(conn), m.Base.metadata) == []
    engine.dispose()


def test_rebuild_loads_everything_and_records_the_build(db_url, tmp_path):
    raw, cache = _archives(tmp_path)
    engine = create_engine(db_url)
    counts = build.rebuild(engine, raw, cache, register(), inputs(), read_pdf=lambda _: SHEET)
    assert counts["result_copy"] == 3 and counts["result"] == 3
    assert counts["left_out"] == 1 and counts["raw_file"] == 3
    assert counts["series_point"] == 1 and counts["series_value"] == 2
    with engine.connect() as conn:
        north = conn.execute(
            select(m.Result).where(m.Result.beach_id == register().resolve("North Beach"), m.Result.lab == "city")
        ).one()
        assert (north.value, north.qualifier, north.public_by) == (1200, "=", dt.date(2025, 12, 10))
        values = conn.execute(select(m.SeriesValue.value).order_by(m.SeriesValue.time)).scalars().all()
        assert values == [3.5, None]
        point = conn.execute(select(m.SeriesPoint)).one()
        assert (point.grid_lat, point.hindsight) == (-29.82, True)
        (b,) = conn.execute(select(m.Build)).all()
        assert b.counts == counts
    # A second rebuild replaces, never adds.
    assert build.rebuild(engine, raw, cache, register(), inputs(), read_pdf=lambda _: SHEET) == counts
    with engine.connect() as conn:
        assert conn.execute(text("select count(*) from build")).scalar_one() == 2
    engine.dispose()


def test_rebuild_refuses_a_damaged_archive_and_changes_nothing(db_url, tmp_path):
    raw, cache = _archives(tmp_path)
    engine = create_engine(db_url)
    build.rebuild(engine, raw, None, register(), inputs(), read_pdf=lambda _: SHEET)
    (tmp_path / "raw" / "secondary" / "readings.csv").write_text("tampered")
    with pytest.raises(ValueError, match="changed"):
        build.rebuild(engine, raw, cache, register(), inputs(), read_pdf=lambda _: SHEET)
    with engine.connect() as conn:
        assert conn.execute(text("select count(*) from result")).scalar_one() == 3
    engine.dispose()


def test_the_database_itself_refuses_impossible_rows(db_url):
    engine = create_engine(db_url)
    with pytest.raises(IntegrityError, match="public_after_sampling"), engine.begin() as conn:
        conn.execute(m.Beach.__table__.insert().values(id="b", name="B", lat=-29.9, lon=31.0, position="city"))
        conn.execute(
            m.Result.__table__.insert().values(
                lab="city",
                beach_id="b",
                indicator="ecoli",
                sample_date=dt.date(2025, 1, 2),
                value=1,
                qualifier="=",
                printed="1",
                public_by=dt.date(2025, 1, 1),
                first_seen="x",
                n_copies=1,
                conflict=False,
                all_printed=["1"],
            )
        )
    engine.dispose()


def test_database_url_comes_only_from_the_environment(monkeypatch):
    monkeypatch.delenv(db_engine.ENV_VAR, raising=False)
    with pytest.raises(db_engine.NoDatabaseError):
        db_engine.database_url()
    monkeypatch.setenv(db_engine.ENV_VAR, " postgresql+psycopg://u@/d ")
    assert db_engine.database_url() == "postgresql+psycopg://u@/d"
