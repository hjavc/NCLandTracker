"""Base connector interface for ingestion sources."""

from __future__ import annotations

import abc
import hashlib
import logging

from app.schemas import EventCreate

logger = logging.getLogger(__name__)


class BaseConnector(abc.ABC):
    """All connectors must subclass this and implement fetch_events."""

    name: str = "base"

    @abc.abstractmethod
    def fetch_events(self) -> list[EventCreate]:
        """Fetch and return normalized events from the source."""
        ...

    @staticmethod
    def make_external_id(title: str, event_date: str, source_name: str) -> str:
        """Generate a dedup key from title + date + source."""
        raw = f"{title.strip().lower()}|{event_date}|{source_name.lower()}"
        return hashlib.sha256(raw.encode()).hexdigest()[:40]
