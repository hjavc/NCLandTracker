"""Pydantic schemas for API request/response validation."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field

from app.models import EventCategory, SourceType

# ---- Event schemas ----

class EventCreate(BaseModel):
    title: str = Field(..., max_length=500)
    summary: str | None = None
    category: EventCategory = EventCategory.OTHER
    amount_usd: int | None = None
    jobs: int | None = None
    location_name: str = Field(..., max_length=200)
    county: str | None = None
    state: str = "NC"
    lat: float | None = None
    lon: float | None = None
    event_date: date = Field(default_factory=date.today)
    source_name: str = "Manual"
    source_url: str = ""
    source_type: SourceType = SourceType.MANUAL
    external_id: str | None = None
    confidence: float = 1.0
    tags: list[str] = Field(default_factory=list)
    raw_json: dict[str, Any] | None = None


class EventOut(BaseModel):
    id: str
    title: str
    summary: str | None
    category: EventCategory
    amount_usd: int | None
    jobs: int | None
    location_name: str
    county: str | None
    state: str
    lat: float | None
    lon: float | None
    distance_miles: float | None
    event_date: date
    discovered_at: datetime
    source_name: str
    source_url: str
    source_type: SourceType
    external_id: str | None
    confidence: float
    tags: list[str]
    raw_json: dict[str, Any] | None
    event_score: float | None

    model_config = {"from_attributes": True}


class EventListResponse(BaseModel):
    items: list[EventOut]
    total: int
    page: int
    page_size: int


# ---- Place schemas ----

class PlaceOut(BaseModel):
    id: int
    place_name: str
    county: str | None
    state: str
    lat: float | None
    lon: float | None
    distance_miles: float | None
    growth_score: float | None

    model_config = {"from_attributes": True}


# ---- Ingestion ----

class IngestResult(BaseModel):
    source: str
    new_events: int
    skipped_dupes: int
    errors: list[str]


class IngestRunResponse(BaseModel):
    results: list[IngestResult]
