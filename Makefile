.PHONY: install seed backend frontend dev ingest test lint clean

install:
	pip install -e ".[dev]"
	cd web && npm install

seed:
	python -m app.seed

backend:
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

frontend:
	cd web && npm run dev -- --host 0.0.0.0

dev:
	bash run_dev.sh

ingest:
	python -c "from app.ingest.runner import run_all; run_all()"

test:
	python -m pytest app/tests/ -v

lint:
	python -m ruff check app/
	python -m ruff format --check app/

format:
	python -m ruff format app/
	python -m ruff check --fix app/

clean:
	rm -f growth_radar.db
	rm -rf __pycache__ app/__pycache__ app/**/__pycache__
