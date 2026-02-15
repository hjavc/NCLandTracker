"""NC Department of Commerce press releases connector."""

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

BASE_URL = "https://www.commerce.nc.gov"
PRESS_RELEASES_URL = f"{BASE_URL}/news/press-releases"

# Keywords that indicate growth-relevant press releases
GROWTH_KEYWORDS = [
    "grant", "investment", "jobs", "expand", "expansion", "facility", "project",
    "economic development", "manufacturing", "headquarters", "million", "billion",
    "workforce", "infrastructure", "site readiness", "new location", "relocat",
]


class NCCommerceConnector(BaseConnector):
    name = "nc_commerce"

    def fetch_events(self) -> list[EventCreate]:
        events: list[EventCreate] = []
        try:
            resp = httpx.get(PRESS_RELEASES_URL, timeout=30, follow_redirects=True)
            resp.raise_for_status()
        except Exception as exc:
            logger.error("Failed to fetch NC Commerce press releases: %s", exc)
            return events

        soup = BeautifulSoup(resp.text, "lxml")

        # The press releases page typically has a list of links
        # Look for article-like elements or link lists
        articles = soup.select("article, .view-content .views-row, .news-item, .press-release")
        if not articles:
            # Fallback: look for links in main content
            articles = soup.select("main a, .content a, #block-system-main a")

        for article in articles[:30]:  # Limit to most recent
            try:
                event = self._parse_article(article)
                if event:
                    events.append(event)
            except Exception as exc:
                logger.warning("Error parsing commerce article: %s", exc)

        logger.info("NC Commerce: found %d potential events", len(events))
        return events

    def _parse_article(self, element) -> EventCreate | None:
        # Extract link and title
        link_el = element if element.name == "a" else element.find("a")
        if not link_el or not link_el.get("href"):
            return None

        title = link_el.get_text(strip=True)
        if not title or len(title) < 10:
            return None

        href = link_el["href"]
        if href.startswith("/"):
            href = BASE_URL + href

        # Filter for growth-relevant content
        title_lower = title.lower()
        if not any(kw in title_lower for kw in GROWTH_KEYWORDS):
            return None

        # Try to get summary from surrounding text
        summary = ""
        parent = link_el.parent
        if parent:
            summary = parent.get_text(strip=True)
            if summary == title:
                summary = ""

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
            source_name="NC Dept. of Commerce",
            source_url=href,
            source_type=SourceType.PRESS_RELEASE,
            external_id=ext_id,
            confidence=0.7,
            tags=["nc-commerce", "press-release"],
            raw_json={"source_title": title, "source_url": href},
        )
