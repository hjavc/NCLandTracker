"""Deterministic growth scoring for events and places."""

from __future__ import annotations

import math
from datetime import date, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Event, EventCategory, Place

# Base scores per category
CATEGORY_BASE: dict[EventCategory, int] = {
    EventCategory.GRANT: 20,
    EventCategory.PROJECT: 30,
    EventCategory.INFRASTRUCTURE: 25,
    EventCategory.PLANNING: 15,
    EventCategory.BUSINESS_EXPANSION: 25,
    EventCategory.OTHER: 10,
}


def compute_event_score(category: EventCategory, amount_usd: int | None, jobs: int | None) -> float:
    """Return a 0-100 score for a single event."""
    score = float(CATEGORY_BASE.get(category, 10))

    if amount_usd and amount_usd > 0:
        score += min(30.0, 10.0 * math.log10(amount_usd / 100_000 + 1))

    if jobs and jobs > 0:
        score += min(20.0, 5.0 * math.log10(jobs + 1))

    return min(100.0, round(score, 1))


def refresh_place_scores(db: Session) -> None:
    """Recompute growth_score for every place based on top-10 events in last 12 months."""
    cutoff = date.today() - timedelta(days=365)
    places = db.query(Place).all()

    # Collect max event score across all places for normalization
    raw_scores: dict[int, float] = {}

    for place in places:
        events = (
            db.query(Event)
            .filter(
                Event.location_name == place.place_name,
                Event.event_date >= cutoff,
            )
            .order_by(Event.event_score.desc())
            .limit(10)
            .all()
        )
        raw = sum(e.event_score or 0 for e in events)
        raw_scores[place.id] = raw

    max_raw = max(raw_scores.values()) if raw_scores else 1.0
    if max_raw == 0:
        max_raw = 1.0

    for place in places:
        place.growth_score = round(raw_scores.get(place.id, 0) / max_raw * 100, 1)
        place.last_updated = func.now()
    db.commit()
