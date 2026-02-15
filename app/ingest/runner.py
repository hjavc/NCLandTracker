"""Ingestion runner – orchestrates all connectors, dedupes, geocodes, scores."""

from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.ingest.base import BaseConnector
from app.ingest.commerce import NCCommerceConnector
from app.ingest.duke import DukeEnergyConnector
from app.ingest.osbm import OSBMConnector
from app.models import Event
from app.schemas import EventCreate, IngestResult
from app.services.geo import compute_distance, geocode_location
from app.services.scoring import compute_event_score, refresh_place_scores

logger = logging.getLogger(__name__)


def get_default_connectors() -> list[BaseConnector]:
    """Return all enabled connectors."""
    return [
        NCCommerceConnector(),
        DukeEnergyConnector(),
        # OSBM requires CSV upload, so we don't run it automatically
    ]


def upsert_event(db: Session, ev: EventCreate) -> bool:
    """Insert event if not already present (by external_id). Returns True if inserted."""
    if ev.external_id:
        existing = db.query(Event).filter_by(external_id=ev.external_id).first()
        if existing:
            return False

    # Geocode if lat/lon not set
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
    return True


def run_connector(connector: BaseConnector, db: Session) -> IngestResult:
    """Run a single connector and return results."""
    errors: list[str] = []
    new_count = 0
    skipped = 0

    try:
        events = connector.fetch_events()
    except Exception as exc:
        logger.error("Connector %s failed: %s", connector.name, exc)
        return IngestResult(source=connector.name, new_events=0, skipped_dupes=0, errors=[str(exc)])

    for ev in events:
        try:
            if upsert_event(db, ev):
                new_count += 1
            else:
                skipped += 1
        except Exception as exc:
            logger.warning("Failed to insert event '%s': %s", ev.title[:50], exc)
            errors.append(f"{ev.title[:50]}: {exc}")
            db.rollback()

    return IngestResult(
        source=connector.name,
        new_events=new_count,
        skipped_dupes=skipped,
        errors=errors,
    )


def run_all(db: Session | None = None) -> list[IngestResult]:
    """Run all default connectors."""
    own_session = db is None
    if own_session:
        db = SessionLocal()

    try:
        connectors = get_default_connectors()
        results = []
        for conn in connectors:
            logger.info("Running connector: %s", conn.name)
            result = run_connector(conn, db)
            results.append(result)
            logger.info(
                "  %s: %d new, %d dupes, %d errors",
                result.source, result.new_events, result.skipped_dupes, len(result.errors),
            )

        # Refresh place scores after ingestion
        refresh_place_scores(db)
        return results
    finally:
        if own_session:
            db.close()


def run_csv_import(csv_content: str, db: Session) -> IngestResult:
    """Run OSBM CSV import."""
    connector = OSBMConnector(csv_content=csv_content)
    result = run_connector(connector, db)
    refresh_place_scores(db)
    return result
