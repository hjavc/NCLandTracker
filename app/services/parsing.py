"""Shared parsing utilities for extracting structured data from text."""

from __future__ import annotations

import re


def parse_amount_usd(text: str) -> int | None:
    """Extract dollar amount from strings like '$7.2 million', '$13.9B', '$250,000'."""
    if not text:
        return None

    multipliers = {
        "billion": 1_000_000_000,
        "b": 1_000_000_000,
        "million": 1_000_000,
        "m": 1_000_000,
        "thousand": 1_000,
        "k": 1_000,
    }

    # Match patterns like $7.2 million, $13.9B, $250,000
    pattern = r"\$\s*([\d,]+(?:\.\d+)?)\s*(billion|million|thousand|[bmk])?"
    matches = re.findall(pattern, text, re.IGNORECASE)

    amounts: list[int] = []
    for num_str, suffix in matches:
        num = float(num_str.replace(",", ""))
        mult = multipliers.get(suffix.lower(), 1) if suffix else 1
        amounts.append(int(num * mult))

    return max(amounts) if amounts else None


def parse_jobs(text: str) -> int | None:
    """Extract job count from patterns like '5,000 jobs', 'create 200 new jobs'."""
    if not text:
        return None

    patterns = [
        r"([\d,]+)\s+(?:new\s+)?jobs",
        r"create\s+([\d,]+)",
        r"([\d,]+)\s+positions",
        r"([\d,]+)\s+employees",
        r"hire\s+([\d,]+)",
    ]

    counts: list[int] = []
    for pat in patterns:
        for match in re.findall(pat, text, re.IGNORECASE):
            counts.append(int(match.replace(",", "")))

    return max(counts) if counts else None


def extract_location(text: str) -> str | None:
    """Extract a NC location from text like 'in Pittsboro'."""
    if not text:
        return None

    # "in <Town>, North Carolina" or "in <Town>, NC"
    patterns = [
        r"in\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*,\s*(?:North\s+Carolina|NC|N\.C\.)",
        r"in\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+County",
        r"in\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*(?:North\s+Carolina|NC|N\.C\.)",
        r"(?:located|based)\s+in\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
        r"in\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:will|to|for|has)",
    ]

    for pat in patterns:
        match = re.search(pat, text)
        if match:
            loc = match.group(1).strip()
            # Filter out common false positives
            skip = {"The", "This", "That", "These", "Their", "North", "South", "New", "January",
                    "February", "March", "April", "May", "June", "July", "August", "September",
                    "October", "November", "December", "Monday", "Tuesday", "Wednesday",
                    "Thursday", "Friday", "Saturday", "Sunday"}
            if loc not in skip:
                return loc
    return None


def extract_county(text: str) -> str | None:
    """Extract county name from text."""
    if not text:
        return None
    match = re.search(r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+County", text)
    if match:
        return match.group(1).strip()
    return None


def classify_category(title: str, summary: str = "") -> str:
    """Simple keyword-based classification."""
    combined = f"{title} {summary}".lower()

    if any(w in combined for w in ["grant", "award", "funding", "allocated"]):
        return "GRANT"
    infra = ["infrastructure", "road", "water", "sewer", "broadband", "bridge"]
    if any(w in combined for w in infra):
        return "INFRASTRUCTURE"
    planning = ["rezone", "rezoning", "planning", "zoning", "annex", "comprehensive plan"]
    if any(w in combined for w in planning):
        return "PLANNING"
    if any(w in combined for w in ["expand", "expansion", "new facility", "relocat", "headquarter",
                                    "manufacturing", "warehouse", "distribution"]):
        return "BUSINESS_EXPANSION"
    if any(w in combined for w in ["project", "develop", "construct", "build", "invest"]):
        return "PROJECT"
    return "OTHER"
