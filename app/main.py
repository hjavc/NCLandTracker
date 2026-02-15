"""Growth Radar – FastAPI application."""

from __future__ import annotations

import logging
from datetime import date, timedelta

from fastapi import Depends, FastAPI, File, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.db import get_db, init_db
from app.ingest.runner import run_all, run_csv_import
from app.models import Event, EventCategory, Place
from app.schemas import (
    EventCreate,
    EventListResponse,
    EventOut,
    IngestResult,
    IngestRunResponse,
    PlaceOut,
)
from app.services.geo import compute_distance, geocode_location
from app.services.scoring import compute_event_score, refresh_place_scores

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="Growth Radar", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()
    logger.info("Growth Radar started – DB initialized")


# ---- Health ----

@app.get("/health")
def health():
    return {"status": "ok", "app": "growth-radar"}


# ---- Events ----

@app.get("/api/events", response_model=EventListResponse)
def list_events(
    search: str | None = None,
    category: EventCategory | None = None,
    days: int | None = Query(None, description="Filter to last N days"),
    min_amount: int | None = None,
    min_jobs: int | None = None,
    in_scope: bool | None = None,
    sort: str = Query("newest", pattern="^(newest|amount|jobs|score)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    q = db.query(Event)

    if search:
        like = f"%{search}%"
        q = q.filter(
            or_(
                Event.title.ilike(like),
                Event.summary.ilike(like),
                Event.location_name.ilike(like),
            )
        )

    if category:
        q = q.filter(Event.category == category)

    if days:
        cutoff = date.today() - timedelta(days=days)
        q = q.filter(Event.event_date >= cutoff)

    if min_amount:
        q = q.filter(Event.amount_usd >= min_amount)

    if min_jobs:
        q = q.filter(Event.jobs >= min_jobs)

    if in_scope:
        from app.config import RADIUS_MILES
        q = q.filter(
            or_(
                Event.distance_miles <= RADIUS_MILES,
                Event.distance_miles.is_(None),
            )
        )

    total = q.count()

    order_map = {
        "newest": Event.event_date.desc(),
        "amount": Event.amount_usd.desc().nulls_last(),
        "jobs": Event.jobs.desc().nulls_last(),
        "score": Event.event_score.desc().nulls_last(),
    }
    q = q.order_by(order_map.get(sort, Event.event_date.desc()))

    offset = (page - 1) * page_size
    items = q.offset(offset).limit(page_size).all()

    return EventListResponse(
        items=[EventOut.model_validate(e) for e in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@app.get("/api/events/{event_id}", response_model=EventOut)
def get_event(event_id: str, db: Session = Depends(get_db)):
    event = db.query(Event).filter_by(id=event_id).first()
    if not event:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Event not found")
    return EventOut.model_validate(event)


@app.post("/api/events", response_model=EventOut)
def create_event(ev: EventCreate, db: Session = Depends(get_db)):
    """Manual event creation."""
    lat, lon = ev.lat, ev.lon
    if lat is None or lon is None:
        if ev.location_name and ev.location_name != "Statewide / Unspecified":
            lat, lon = geocode_location(ev.location_name, ev.state, db)

    distance = None
    if lat is not None and lon is not None:
        distance = compute_distance(lat, lon, db)

    score = compute_event_score(ev.category, ev.amount_usd, ev.jobs)

    event = Event(
        title=ev.title,
        summary=ev.summary,
        category=ev.category,
        amount_usd=ev.amount_usd,
        jobs=ev.jobs,
        location_name=ev.location_name,
        county=ev.county,
        state=ev.state,
        lat=lat,
        lon=lon,
        distance_miles=distance,
        event_date=ev.event_date,
        source_name=ev.source_name,
        source_url=ev.source_url,
        source_type=ev.source_type,
        external_id=ev.external_id,
        confidence=ev.confidence,
        tags=ev.tags,
        raw_json=ev.raw_json,
        event_score=score,
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    refresh_place_scores(db)
    return EventOut.model_validate(event)


# ---- Ingestion ----

@app.post("/api/ingest/run", response_model=IngestRunResponse)
def trigger_ingest(db: Session = Depends(get_db)):
    """Trigger all connectors."""
    results = run_all(db)
    return IngestRunResponse(results=results)


@app.post("/api/ingest/upload-csv", response_model=IngestResult)
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload OSBM or generic CSV for import."""
    content = (await file.read()).decode("utf-8", errors="replace")
    result = run_csv_import(content, db)
    return result


# ---- Places ----

@app.get("/api/places", response_model=list[PlaceOut])
def list_places(db: Session = Depends(get_db)):
    places = db.query(Place).order_by(Place.growth_score.desc().nulls_last()).all()
    return [PlaceOut.model_validate(p) for p in places]
