# Growth Radar

Aggregates signals of growth (grants, big projects, infrastructure spend, rezoning/planning actions) for towns, cities, and counties within a 90-minute drive radius (~75 miles) of Liberty, NC.

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+ (for the frontend)

### One-command launch

**Linux/Mac:**

```bash
chmod +x run_dev.sh
./run_dev.sh
```

**Windows:**

```cmd
run_dev.bat
```

This will install dependencies, seed the database with sample events, and start both servers.

### Manual setup

```bash
# 1. Install Python dependencies
pip install -e ".[dev]"

# 2. Install frontend dependencies
cd web && npm install && cd ..

# 3. Initialize DB and seed sample data
python -m app.seed

# 4. Start the backend (in one terminal)
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 5. Start the frontend (in another terminal)
cd web && npm run dev
```

### Access

| Service  | URL                          |
|----------|------------------------------|
| Frontend | http://localhost:5173        |
| Backend  | http://localhost:8000        |
| API Docs | http://localhost:8000/docs   |
| Health   | http://localhost:8000/health |

## Features

- **Dashboard** – Browse events with search, category/date/amount filters, and sort controls
- **Map View** – Leaflet map with OpenStreetMap tiles, showing event pins and a 75-mile radius circle around Liberty, NC
- **Manual Entry** – "Add Event" form with auto-geocoding and distance computation
- **Ingestion** – Click "Run Ingestion" to fetch from NC Commerce and Duke Energy press releases
- **CSV Import** – Upload OSBM or other CSV files via the API (`POST /api/ingest/upload-csv`)
- **Growth Score** – Deterministic 0-100 score for each event based on category, dollar amount, and jobs
- **Source Links** – Every event links back to its original source

## Running Ingestion

### From the UI

Click the **Run Ingestion** button in the dashboard header.

### From the command line

```bash
python -c "from app.ingest.runner import run_all; run_all()"
```

### Via API

```bash
curl -X POST http://localhost:8000/api/ingest/run
```

## Running Tests

```bash
python -m pytest app/tests/ -v
```

## Linting

```bash
python -m ruff check app/
python -m ruff format --check app/
```

## Project Structure

```
/app
  main.py          # FastAPI application
  config.py        # All configuration
  db.py            # Database engine and session
  models.py        # SQLAlchemy ORM models
  schemas.py       # Pydantic request/response schemas
  seed.py          # Sample data seeder
  __main__.py      # python -m app entrypoint
  services/
    geo.py         # Geocoding + distance (Nominatim)
    scoring.py     # Growth heat score computation
    parsing.py     # Text parsing (amounts, jobs, locations)
  ingest/
    base.py        # Connector interface
    commerce.py    # NC Dept. of Commerce connector
    duke.py        # Duke Energy connector
    osbm.py        # OSBM CSV import connector
    runner.py      # Ingestion orchestrator
  tests/
    test_parsing.py
    test_scoring.py
    test_geo.py
/web               # React + Vite frontend
  src/
    App.jsx        # Main dashboard
    EventTable.jsx # Events table component
    EventDetail.jsx# Detail side panel
    EventMap.jsx   # Leaflet map view
    AddEventModal.jsx # Manual event entry form
    api.js         # API client
```

## API Endpoints

| Method | Path                     | Description                    |
|--------|--------------------------|--------------------------------|
| GET    | /health                  | Health check                   |
| GET    | /api/events              | List events (with filters)     |
| GET    | /api/events/{id}         | Get single event               |
| POST   | /api/events              | Create event manually          |
| POST   | /api/ingest/run          | Trigger all connectors         |
| POST   | /api/ingest/upload-csv   | Import CSV file                |
| GET    | /api/places              | List places with growth scores |

## Adding New Sources

1. Create a new connector in `app/ingest/` that extends `BaseConnector`
2. Implement `fetch_events()` returning `list[EventCreate]`
3. Add it to `get_default_connectors()` in `app/ingest/runner.py`
4. Optionally add config to `SOURCES` in `app/config.py`

## Data Model

**Events** store normalized growth signals with:
- Title, summary, category (GRANT | PROJECT | INFRASTRUCTURE | PLANNING | BUSINESS_EXPANSION | OTHER)
- Dollar amounts and job counts
- Location with geocoded lat/lon and distance from Liberty
- Source attribution with URL
- Deduplication via external_id
- Deterministic growth score (0-100)

**Places** cache geocoding results and aggregate growth scores.

## Disclaimer

Informational only. Verify with official sources before making any decisions.
