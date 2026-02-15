"""SQLAlchemy ORM models."""

from __future__ import annotations

import enum
import uuid
from datetime import date

from sqlalchemy import (
    JSON,
    Column,
    Date,
    DateTime,
    Enum,
    Float,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# ---- Enums ----

class EventCategory(str, enum.Enum):
    GRANT = "GRANT"
    PROJECT = "PROJECT"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    PLANNING = "PLANNING"
    BUSINESS_EXPANSION = "BUSINESS_EXPANSION"
    OTHER = "OTHER"


class SourceType(str, enum.Enum):
    PRESS_RELEASE = "PRESS_RELEASE"
    DATABASE = "DATABASE"
    AGENDA = "AGENDA"
    MANUAL = "MANUAL"


# ---- Tables ----

class Event(Base):
    __tablename__ = "events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(500), nullable=False, index=True)
    summary = Column(Text, nullable=True)
    category = Column(Enum(EventCategory), nullable=False, default=EventCategory.OTHER)
    amount_usd = Column(Integer, nullable=True)
    jobs = Column(Integer, nullable=True)

    location_name = Column(String(200), nullable=False, index=True)
    county = Column(String(100), nullable=True)
    state = Column(String(2), nullable=False, default="NC")
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)
    distance_miles = Column(Float, nullable=True)

    event_date = Column(Date, nullable=False, default=date.today)
    discovered_at = Column(DateTime, nullable=False, default=func.now())

    source_name = Column(String(200), nullable=False)
    source_url = Column(String(1000), nullable=False)
    source_type = Column(Enum(SourceType), nullable=False, default=SourceType.MANUAL)

    external_id = Column(String(500), nullable=True, unique=True, index=True)
    confidence = Column(Float, nullable=False, default=1.0)
    tags = Column(JSON, nullable=False, default=list)
    raw_json = Column(JSON, nullable=True)

    # Computed score cached for sorting
    event_score = Column(Float, nullable=True)


class Place(Base):
    __tablename__ = "places"

    id = Column(Integer, primary_key=True, autoincrement=True)
    place_name = Column(String(200), nullable=False, unique=True, index=True)
    county = Column(String(100), nullable=True)
    state = Column(String(2), nullable=False, default="NC")
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)
    distance_miles = Column(Float, nullable=True)
    growth_score = Column(Float, nullable=True)
    last_updated = Column(DateTime, nullable=True, default=func.now())


class Setting(Base):
    """Simple key/value store for caching settings like geocoded centre."""
    __tablename__ = "settings"

    key = Column(String(200), primary_key=True)
    value = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
