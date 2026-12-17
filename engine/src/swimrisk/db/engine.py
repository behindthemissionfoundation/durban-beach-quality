"""Connect to the database and bring its tables up to date."""

from __future__ import annotations

import os
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine

ENV_VAR = "SWIMRISK_DATABASE_URL"
MIGRATIONS = Path(__file__).parent / "migrations"


class NoDatabaseError(RuntimeError):
    """No database address was given."""


def database_url() -> str:
    """The database address from the environment. It may hold a password, so it is never logged or stored in git."""
    url = os.environ.get(ENV_VAR, "").strip()
    if not url:
        raise NoDatabaseError(f"set {ENV_VAR}, e.g. postgresql+psycopg://user@/swimrisk?host=/run/postgresql")
    return url


def connect(url: str | None = None) -> Engine:
    """A connection pool for the database."""
    return create_engine(url or database_url(), pool_pre_ping=True)


def alembic_config(url: str | None = None) -> Config:
    """Migration settings, pointing at this package's migrations."""
    cfg = Config()
    cfg.set_main_option("script_location", str(MIGRATIONS))
    cfg.attributes["url"] = url or database_url()
    return cfg


def upgrade(url: str | None = None) -> None:
    """Apply every migration not yet applied."""
    command.upgrade(alembic_config(url), "head")
