"""Alembic entry point. The database address comes from swimrisk.db.engine, never from a file."""

from alembic import context
from sqlalchemy import create_engine

from swimrisk.db.models import Base

url = context.config.attributes.get("url")
if url is None:
    from swimrisk.db.engine import database_url

    url = database_url()

engine = create_engine(url)
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
