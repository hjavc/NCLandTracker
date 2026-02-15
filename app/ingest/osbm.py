"""OSBM Legislative Grants – CSV import connector.

The OSBM grants database may not have a public API, so this connector
supports uploading a CSV file (downloaded manually from their site).
It also tries to fetch a known public URL if one exists.
"""

from __future__ import annotations

import csv
import io
import logging
from datetime import date

from app.ingest.base import BaseConnector
from app.models import EventCategory, SourceType
from app.schemas import EventCreate
from app.services.parsing import extract_county, parse_amount_usd

logger = logging.getLogger(__name__)


class OSBMConnector(BaseConnector):
    name = "osbm_csv"

    def __init__(self, csv_content: str | None = None):
        self._csv_content = csv_content

    def fetch_events(self) -> list[EventCreate]:
        """Parse CSV content. If no content provided, return empty list."""
        if not self._csv_content:
            logger.info("OSBM: no CSV content provided, skipping")
            return []
        return self._parse_csv(self._csv_content)

    def _parse_csv(self, content: str) -> list[EventCreate]:
        events: list[EventCreate] = []
        reader = csv.DictReader(io.StringIO(content))

        for row in reader:
            try:
                event = self._parse_row(row)
                if event:
                    events.append(event)
            except Exception as exc:
                logger.warning("Error parsing OSBM CSV row: %s – %s", row, exc)

        logger.info("OSBM CSV: parsed %d events", len(events))
        return events

    def _parse_row(self, row: dict) -> EventCreate | None:
        # Try common column names (case-insensitive lookup)
        def get(keys: list[str]) -> str:
            for k in keys:
                for rk in row:
                    if rk.strip().lower() == k.lower():
                        return row[rk].strip()
            return ""

        title = get(["title", "project", "project name", "grant name", "name", "description"])
        if not title:
            # Use first non-empty column value as title
            for v in row.values():
                if v and v.strip():
                    title = v.strip()[:200]
                    break
        if not title:
            return None

        amount_str = get(["amount", "grant amount", "award amount", "funding", "total", "dollars"])
        amount = parse_amount_usd(f"${amount_str}") if amount_str else None

        location = get(["location", "city", "town", "municipality", "recipient", "grantee"])
        if not location:
            location = "Statewide / Unspecified"

        county = get(["county"]) or extract_county(title)

        date_str = get(["date", "award date", "year", "fiscal year"])
        event_date = date.today()
        if date_str:
            # Try to parse year
            try:
                if len(date_str) == 4 and date_str.isdigit():
                    event_date = date(int(date_str), 1, 1)
            except ValueError:
                pass

        ext_id = self.make_external_id(title, str(event_date), self.name)

        return EventCreate(
            title=title[:500],
            summary=get(["description", "summary", "purpose", "notes"])[:2000] or None,
            category=EventCategory.GRANT,
            amount_usd=amount,
            jobs=None,
            location_name=location,
            county=county,
            event_date=event_date,
            source_name="OSBM Legislative Grants",
            source_url="https://www.osbm.nc.gov/",
            source_type=SourceType.DATABASE,
            external_id=ext_id,
            confidence=0.8,
            tags=["osbm", "legislative-grant"],
            raw_json=dict(row),
        )
