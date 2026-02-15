"""Duke Energy news releases connector – filters for NC economic development content."""

from __future__ import annotations

import logging
from datetime import date

import httpx
from bs4 import BeautifulSoup

from app.ingest.base import BaseConnector
from app.models import EventCategory, SourceType
from app.schemas import EventCreate
from app.services.parsing import (
    classify_category,
    extract_county,
    extract_location,
    parse_amount_usd,
    parse_jobs,
)

logger = logging.getLogger(__name__)

DUKE_NEWS_URL = "https://news.duke-energy.com/releases"

NC_KEYWORDS = [
    "north carolina", "n.c.", " nc ", "site readiness", "economic development",
    "investment", "jobs", "facility", "infrastructure", "grant",
]


class DukeEnergyConnector(BaseConnector):
    name = "duke_energy"

    def fetch_events(self) -> list[EventCreate]:
        events: list[EventCreate] = []
        try:
            resp = httpx.get(DUKE_NEWS_URL, timeout=30, follow_redirects=True)
            resp.raise_for_status()
        except Exception as exc:
            logger.error("Failed to fetch Duke Energy news: %s", exc)
            return events

        soup = BeautifulSoup(resp.text, "lxml")

        # Duke Energy news page structure
        articles = soup.select(
            "article, .wd_item, .news-release, .views-row, "
            ".wd_item_wrapper, li.wd_item, div.wd_news_release"
        )
        if not articles:
            articles = soup.select("main a, .content a, a[href*='releases']")

        for article in articles[:30]:
            try:
                event = self._parse_article(article)
                if event:
                    events.append(event)
            except Exception as exc:
                logger.warning("Error parsing Duke article: %s", exc)

        logger.info("Duke Energy: found %d potential events", len(events))
        return events

    def _parse_article(self, element) -> EventCreate | None:
        link_el = element if element.name == "a" else element.find("a")
        if not link_el or not link_el.get("href"):
            return None

        title = link_el.get_text(strip=True)
        if not title or len(title) < 10:
            return None

        href = link_el["href"]
        if href.startswith("/"):
            href = "https://news.duke-energy.com" + href

        # Filter for NC relevance
        combined_lower = title.lower()
        summary = ""
        parent = link_el.parent
        if parent:
            summary = parent.get_text(strip=True)
            combined_lower = f"{title} {summary}".lower()

        if not any(kw in combined_lower for kw in NC_KEYWORDS):
            return None

        combined = f"{title} {summary}"
        amount = parse_amount_usd(combined)
        jobs = parse_jobs(combined)
        location = extract_location(combined) or "Statewide / Unspecified"
        county = extract_county(combined)
        category_str = classify_category(title, summary)

        ext_id = self.make_external_id(title, str(date.today()), self.name)

        return EventCreate(
            title=title,
            summary=summary[:2000] if summary else None,
            category=EventCategory(category_str),
            amount_usd=amount,
            jobs=jobs,
            location_name=location,
            county=county,
            event_date=date.today(),
            source_name="Duke Energy",
            source_url=href,
            source_type=SourceType.PRESS_RELEASE,
            external_id=ext_id,
            confidence=0.6,
            tags=["duke-energy", "press-release"],
            raw_json={"source_title": title, "source_url": href},
        )
