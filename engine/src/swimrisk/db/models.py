"""Tables. Changes go through a migration (``alembic revision --autogenerate``), never by hand."""

from __future__ import annotations

import datetime as dt

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    Double,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

NAMING = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}
_INDICATOR = "indicator IN ('ecoli', 'enterococci')"
_QUALIFIER = "qualifier IN ('=', '<', '>')"
_LAB = "lab IN ('city', 'talbot')"


class Base(DeclarativeBase):
    """Shared settings for every table."""

    metadata = MetaData(naming_convention=NAMING)


class Beach(Base):
    """A beach in the register (config/beaches.toml)."""

    __tablename__ = "beach"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    lat: Mapped[float] = mapped_column(Double)
    lon: Mapped[float] = mapped_column(Double)
    position: Mapped[str] = mapped_column(String(16))


class RawFile(Base):
    """A file in the archive (data/raw) or the input cache (data/cache), as listed in its manifest."""

    __tablename__ = "raw_file"
    path: Mapped[str] = mapped_column(Text, primary_key=True)
    store: Mapped[str] = mapped_column(String(8), primary_key=True)
    source: Mapped[str] = mapped_column(String(64))
    sha256: Mapped[str] = mapped_column(String(64))
    bytes: Mapped[int] = mapped_column(BigInteger)
    url: Mapped[str | None] = mapped_column(Text)
    retrieved_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))
    note: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (CheckConstraint("store IN ('raw', 'cache')", name="store"),)


class ResultCopy(Base):
    """One lab result as shown in one place (before merging)."""

    __tablename__ = "result_copy"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    lab: Mapped[str] = mapped_column(String(16))
    beach_id: Mapped[str] = mapped_column(ForeignKey("beach.id"))
    indicator: Mapped[str] = mapped_column(String(16))
    sample_date: Mapped[dt.date] = mapped_column(Date)
    value: Mapped[int] = mapped_column(Integer)
    qualifier: Mapped[str] = mapped_column(String(1))
    printed: Mapped[str] = mapped_column(Text)
    public_by: Mapped[dt.date] = mapped_column(Date)
    found_in: Mapped[str] = mapped_column(Text)
    status: Mapped[str | None] = mapped_column(String(8))
    date_note: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (
        CheckConstraint(_INDICATOR, name="indicator"),
        CheckConstraint(_QUALIFIER, name="qualifier"),
        CheckConstraint(_LAB, name="lab"),
        CheckConstraint("public_by >= sample_date", name="public_after_sampling"),
        Index("ix_result_copy_key", "lab", "beach_id", "indicator", "sample_date"),
    )


class Result(Base):
    """One lab result after merging its copies (lesson L17)."""

    __tablename__ = "result"
    lab: Mapped[str] = mapped_column(String(16), primary_key=True)
    beach_id: Mapped[str] = mapped_column(ForeignKey("beach.id"), primary_key=True)
    indicator: Mapped[str] = mapped_column(String(16), primary_key=True)
    sample_date: Mapped[dt.date] = mapped_column(Date, primary_key=True)
    value: Mapped[int] = mapped_column(Integer)
    qualifier: Mapped[str] = mapped_column(String(1))
    printed: Mapped[str] = mapped_column(Text)
    public_by: Mapped[dt.date] = mapped_column(Date, index=True)
    first_seen: Mapped[str] = mapped_column(Text)
    n_copies: Mapped[int] = mapped_column(Integer)
    conflict: Mapped[bool]
    all_printed: Mapped[list[str]] = mapped_column(ARRAY(Text))
    __table_args__ = (
        CheckConstraint(_INDICATOR, name="indicator"),
        CheckConstraint(_QUALIFIER, name="qualifier"),
        CheckConstraint(_LAB, name="lab"),
        CheckConstraint("public_by >= sample_date", name="public_after_sampling"),
        CheckConstraint("n_copies >= 1", name="n_copies"),
    )


class MonthlyRating(Base):
    """A beach's guideline rating for one month, from a study that rated months rather than samples (2003-2013)."""

    __tablename__ = "monthly_rating"
    source: Mapped[str] = mapped_column(String(64), primary_key=True)
    beach_id: Mapped[str] = mapped_column(ForeignKey("beach.id"), primary_key=True)
    indicator: Mapped[str] = mapped_column(String(16), primary_key=True)
    year: Mapped[int] = mapped_column(Integer, primary_key=True)
    month: Mapped[int] = mapped_column(Integer, primary_key=True)
    rating: Mapped[str] = mapped_column(String(1))
    found_in: Mapped[str] = mapped_column(Text)
    __table_args__ = (
        CheckConstraint(_INDICATOR, name="indicator"),
        CheckConstraint("rating IN ('E', 'G', 'S', 'P')", name="rating"),
        CheckConstraint("month BETWEEN 1 AND 12", name="month"),
    )


class LeftOut(Base):
    """A row a reader left out, with the reason (for the data-quality report)."""

    __tablename__ = "left_out"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    found_in: Mapped[str] = mapped_column(Text)
    what: Mapped[str] = mapped_column(Text)
    reason: Mapped[str] = mapped_column(Text, index=True)


class SeriesPoint(Base):
    """A place a weather, ocean or river dataset was asked for, and the grid cell that answered."""

    __tablename__ = "series_point"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    dataset: Mapped[str] = mapped_column(String(32))
    lat: Mapped[float] = mapped_column(Double)
    lon: Mapped[float] = mapped_column(Double)
    grid_lat: Mapped[float] = mapped_column(Double)
    grid_lon: Mapped[float] = mapped_column(Double)
    hindsight: Mapped[bool]
    __table_args__ = (UniqueConstraint("dataset", "lat", "lon", name="place"),)


class SeriesValue(Base):
    """One value of one variable at one time (UTC). Empty where the model has no value."""

    __tablename__ = "series_value"
    point_id: Mapped[int] = mapped_column(ForeignKey("series_point.id"), primary_key=True)
    variable: Mapped[str] = mapped_column(String(48), primary_key=True)
    time: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    value: Mapped[float | None] = mapped_column(Double)


class Build(Base):
    """A record of each rebuild: when, from which archive state, and what it held."""

    __tablename__ = "build"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    started_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True))
    raw_manifest_sha256: Mapped[str] = mapped_column(String(64))
    cache_manifest_sha256: Mapped[str | None] = mapped_column(String(64))
    counts: Mapped[dict[str, int]] = mapped_column(JSONB)
