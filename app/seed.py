"""Seed the database with sample events for demo/testing."""

from __future__ import annotations

from datetime import date

from app.db import SessionLocal, init_db
from app.ingest.runner import upsert_event
from app.models import EventCategory, SourceType
from app.schemas import EventCreate
from app.services.scoring import refresh_place_scores

SEED_EVENTS = [
    EventCreate(
        title="Toyota Battery Manufacturing Plant Announced Near Liberty",
        summary=(
            "Toyota Motor North America announced a $13.9 billion investment in a new battery "
            "manufacturing campus near Liberty, NC in Randolph County. The facility is expected "
            "to create approximately 5,100 jobs over the next several years, making it one of "
            "the largest economic development projects in North Carolina history."
        ),
        category=EventCategory.BUSINESS_EXPANSION,
        amount_usd=13_900_000_000,
        jobs=5100,
        location_name="Liberty",
        county="Randolph",
        state="NC",
        lat=35.8532,
        lon=-79.5717,
        event_date=date(2024, 10, 1),
        source_name="Manual Entry",
        source_url="https://governor.nc.gov/news/press-releases",
        source_type=SourceType.MANUAL,
        external_id="seed-toyota-liberty",
        confidence=1.0,
        tags=["toyota", "battery", "mega-project", "manufacturing"],
    ),
    EventCreate(
        title="Wolfspeed Silicon Carbide Facility – Chatham County",
        summary=(
            "Wolfspeed announced a $5 billion silicon carbide manufacturing facility in "
            "Chatham County near Pittsboro, NC. The 'The John Palmour Manufacturing Center "
            "for Silicon Carbide' is expected to create 1,800 jobs."
        ),
        category=EventCategory.BUSINESS_EXPANSION,
        amount_usd=5_000_000_000,
        jobs=1800,
        location_name="Pittsboro",
        county="Chatham",
        state="NC",
        lat=35.7201,
        lon=-79.1773,
        event_date=date(2024, 6, 15),
        source_name="Manual Entry",
        source_url="https://www.wolfspeed.com/",
        source_type=SourceType.MANUAL,
        external_id="seed-wolfspeed-pittsboro",
        confidence=1.0,
        tags=["wolfspeed", "semiconductor", "mega-project", "manufacturing"],
    ),
    EventCreate(
        title="VinFast Auto Manufacturing Plant – Chatham County",
        summary=(
            "VinFast, the Vietnamese EV maker, is building a $4 billion electric vehicle and "
            "battery manufacturing facility in Chatham County, NC. Phase 1 expected to create "
            "7,500 jobs."
        ),
        category=EventCategory.BUSINESS_EXPANSION,
        amount_usd=4_000_000_000,
        jobs=7500,
        location_name="Moncure",
        county="Chatham",
        state="NC",
        lat=35.6340,
        lon=-79.0920,
        event_date=date(2024, 3, 1),
        source_name="Manual Entry",
        source_url="https://www.vinfast.com/",
        source_type=SourceType.MANUAL,
        external_id="seed-vinfast-chatham",
        confidence=1.0,
        tags=["vinfast", "ev", "auto", "mega-project", "manufacturing"],
    ),
    EventCreate(
        title="NC GREAT Grant – Randolph County Broadband Expansion",
        summary=(
            "North Carolina awarded a $4.2 million GREAT (Growing Rural Economies with Access "
            "to Technology) grant to expand broadband infrastructure in underserved areas of "
            "Randolph County."
        ),
        category=EventCategory.GRANT,
        amount_usd=4_200_000,
        jobs=None,
        location_name="Asheboro",
        county="Randolph",
        state="NC",
        lat=35.7079,
        lon=-79.8136,
        event_date=date(2025, 1, 15),
        source_name="Manual Entry",
        source_url="https://www.ncbroadband.gov/",
        source_type=SourceType.MANUAL,
        external_id="seed-great-grant-randolph",
        confidence=1.0,
        tags=["broadband", "grant", "infrastructure", "rural"],
    ),
    EventCreate(
        title="Greensboro–Randolph Megasite Water/Sewer Extension",
        summary=(
            "Randolph County approved a $28 million infrastructure project to extend water and "
            "sewer lines to the Greensboro-Randolph Megasite, preparing it for future "
            "industrial development and large-scale employers."
        ),
        category=EventCategory.INFRASTRUCTURE,
        amount_usd=28_000_000,
        jobs=None,
        location_name="Randleman",
        county="Randolph",
        state="NC",
        lat=35.8184,
        lon=-79.8031,
        event_date=date(2025, 2, 1),
        source_name="Manual Entry",
        source_url="https://www.randolphcountync.gov/",
        source_type=SourceType.MANUAL,
        external_id="seed-megasite-infra",
        confidence=1.0,
        tags=["megasite", "infrastructure", "water", "sewer"],
    ),
    EventCreate(
        title="Pittsboro Rezoning for Mixed-Use Development",
        summary=(
            "The Town of Pittsboro approved rezoning of 120 acres along US-64 for a mixed-use "
            "development that will include retail, residential, and light industrial space."
        ),
        category=EventCategory.PLANNING,
        amount_usd=None,
        jobs=None,
        location_name="Pittsboro",
        county="Chatham",
        state="NC",
        lat=35.7201,
        lon=-79.1773,
        event_date=date(2025, 1, 20),
        source_name="Manual Entry",
        source_url="https://www.pittsboronc.gov/",
        source_type=SourceType.MANUAL,
        external_id="seed-pittsboro-rezone",
        confidence=1.0,
        tags=["rezoning", "mixed-use", "planning"],
    ),
    EventCreate(
        title="Amazon Distribution Center – Mebane",
        summary=(
            "Amazon announced plans to open a 500,000 sq ft distribution center in Mebane, NC "
            "(Alamance County), with an investment of $200 million and 1,000 new full-time jobs."
        ),
        category=EventCategory.BUSINESS_EXPANSION,
        amount_usd=200_000_000,
        jobs=1000,
        location_name="Mebane",
        county="Alamance",
        state="NC",
        lat=36.0960,
        lon=-79.2674,
        event_date=date(2024, 11, 10),
        source_name="Manual Entry",
        source_url="https://www.aboutamazon.com/",
        source_type=SourceType.MANUAL,
        external_id="seed-amazon-mebane",
        confidence=1.0,
        tags=["amazon", "distribution", "logistics"],
    ),
    EventCreate(
        title="Siler City – CAM Site Readiness Designation",
        summary=(
            "Duke Energy awarded a Site Readiness designation to the Chatham Advanced "
            "Manufacturing (CAM) site near Siler City. The 1,800-acre certified site is now "
            "marketed to advanced manufacturers seeking shovel-ready locations."
        ),
        category=EventCategory.PROJECT,
        amount_usd=None,
        jobs=None,
        location_name="Siler City",
        county="Chatham",
        state="NC",
        lat=35.7265,
        lon=-79.4622,
        event_date=date(2024, 8, 20),
        source_name="Manual Entry",
        source_url="https://www.duke-energy.com/",
        source_type=SourceType.MANUAL,
        external_id="seed-cam-site-siler",
        confidence=1.0,
        tags=["site-readiness", "duke-energy", "manufacturing"],
    ),
]


def seed_db():
    """Insert seed events into the database."""
    init_db()
    db = SessionLocal()
    try:
        inserted = 0
        for ev in SEED_EVENTS:
            if upsert_event(db, ev):
                inserted += 1
                print(f"  + {ev.title}")
            else:
                print(f"  = (exists) {ev.title}")
        refresh_place_scores(db)
        print(f"\nSeeded {inserted} new events ({len(SEED_EVENTS) - inserted} already existed)")
    finally:
        db.close()


if __name__ == "__main__":
    seed_db()
