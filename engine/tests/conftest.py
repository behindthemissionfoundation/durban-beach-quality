"""Shared test setup: a real PostgreSQL database for tests marked ``db``.

Give its address in SWIMRISK_TEST_DATABASE_URL. Without it, database tests are skipped locally, but fail when
SWIMRISK_REQUIRE_DB=1 (set in CI), so they can never be skipped unnoticed.
"""

import os

import pytest
from sqlalchemy import create_engine, text

from swimrisk.db.engine import upgrade


@pytest.fixture
def db_url():
    url = os.environ.get("SWIMRISK_TEST_DATABASE_URL")
    if not url:
        if os.environ.get("SWIMRISK_REQUIRE_DB") == "1":
            pytest.fail("SWIMRISK_TEST_DATABASE_URL is not set but SWIMRISK_REQUIRE_DB=1")
        pytest.skip("no test database")
    engine = create_engine(url)
    with engine.begin() as conn:  # start every test from an empty database
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    engine.dispose()
    upgrade(url)
    return url
