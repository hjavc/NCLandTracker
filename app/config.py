"""Application configuration – all settings in one place."""

from __future__ import annotations

import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = os.getenv("GROWTH_RADAR_DB", str(BASE_DIR / "growth_radar.db"))
DATABASE_URL = f"sqlite:///{DB_PATH}"

# Centre point
LIBERTY_NC_DEFAULT_LAT = 35.8532
LIBERTY_NC_DEFAULT_LON = -79.5717

# Radius config
RADIUS_MILES: float = float(os.getenv("GROWTH_RADAR_RADIUS", "75"))

# Nominatim
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
NOMINATIM_USER_AGENT = "GrowthRadarMVP/0.1 (local research tool)"
NOMINATIM_RATE_LIMIT_SEC = 1.1  # >1 s between requests per Nominatim policy

# Ingestion sources config (add more entries here to extend)
SOURCES: dict[str, dict] = {
    "nc_commerce": {
        "enabled": True,
        "url": "https://www.commerce.nc.gov/news/press-releases",
    },
    "duke_energy": {
        "enabled": True,
        "url": "https://news.duke-energy.com/releases",
    },
    "osbm_csv": {
        "enabled": True,
        "description": "Upload CSV via /api/ingest/upload-csv endpoint",
    },
}
