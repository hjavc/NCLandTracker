"""Geocoding service with Nominatim + caching in Places table."""

from __future__ import annotations

import logging
import math
import time

import httpx
from sqlalchemy.orm import Session

from app.config import (
    LIBERTY_NC_DEFAULT_LAT,
    LIBERTY_NC_DEFAULT_LON,
    NOMINATIM_RATE_LIMIT_SEC,
    NOMINATIM_URL,
    NOMINATIM_USER_AGENT,
    RADIUS_MILES,
)
from app.models import Place, Setting

logger = logging.getLogger(__name__)

_last_nominatim_call: float = 0.0


def get_liberty_coords(db: Session) -> tuple[float, float]:
    """Return (lat, lon) for Liberty NC, using cached value if available."""
    row = db.query(Setting).filter_by(key="liberty_lat").first()
    if row:
        lat = float(row.value)
        lon_row = db.query(Setting).filter_by(key="liberty_lon").first()
        lon = float(lon_row.value) if lon_row else LIBERTY_NC_DEFAULT_LON
        return lat, lon

    # Try geocoding
    coords = _nominatim_geocode("Liberty, NC")
    if coords:
        lat, lon = coords
    else:
        lat, lon = LIBERTY_NC_DEFAULT_LAT, LIBERTY_NC_DEFAULT_LON

    # Cache
    for k, v in [("liberty_lat", str(lat)), ("liberty_lon", str(lon))]:
        s = db.query(Setting).filter_by(key=k).first()
        if s:
            s.value = v
        else:
            db.add(Setting(key=k, value=v))
    db.commit()
    return lat, lon


def geocode_location(
    location_name: str, state: str, db: Session,
) -> tuple[float | None, float | None]:
    """Geocode a location, checking Places cache first."""
    place = db.query(Place).filter_by(place_name=location_name).first()
    if place and place.lat is not None:
        return place.lat, place.lon

    query = f"{location_name}, {state}"
    coords = _nominatim_geocode(query)
    if not coords:
        return None, None

    lat, lon = coords

    # Upsert place cache
    if place:
        place.lat = lat
        place.lon = lon
    else:
        liberty_lat, liberty_lon = get_liberty_coords(db)
        dist = haversine_miles(liberty_lat, liberty_lon, lat, lon)
        place = Place(
            place_name=location_name,
            state=state,
            lat=lat,
            lon=lon,
            distance_miles=round(dist, 1),
        )
        db.add(place)
    db.commit()
    return lat, lon


def haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in miles."""
    R = 3958.8  # Earth radius in miles
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def compute_distance(lat: float, lon: float, db: Session) -> float:
    """Distance in miles from Liberty NC."""
    lib_lat, lib_lon = get_liberty_coords(db)
    return round(haversine_miles(lib_lat, lib_lon, lat, lon), 1)


def is_in_scope(distance_miles: float | None) -> bool:
    if distance_miles is None:
        return True  # include unknowns by default
    return distance_miles <= RADIUS_MILES


def _nominatim_geocode(query: str) -> tuple[float, float] | None:
    """Call Nominatim with rate limiting."""
    global _last_nominatim_call
    now = time.time()
    wait = NOMINATIM_RATE_LIMIT_SEC - (now - _last_nominatim_call)
    if wait > 0:
        time.sleep(wait)

    try:
        resp = httpx.get(
            NOMINATIM_URL,
            params={"q": query, "format": "json", "limit": 1, "countrycodes": "us"},
            headers={"User-Agent": NOMINATIM_USER_AGENT},
            timeout=10,
        )
        _last_nominatim_call = time.time()
        resp.raise_for_status()
        data = resp.json()
        if data:
            return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception as exc:
        logger.warning("Nominatim geocode failed for %r: %s", query, exc)
    return None
