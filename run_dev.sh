#!/usr/bin/env bash
# Growth Radar – one-command dev launcher
# Starts both backend (FastAPI) and frontend (Vite) in parallel.

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Growth Radar Dev Server ==="

# Check Python deps
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "Installing Python dependencies..."
    pip install -e ".[dev]"
fi

# Init DB + seed if empty
echo "Initializing database and seeding sample data..."
python3 -m app.seed

# Check Node deps
if [ ! -d "web/node_modules" ]; then
    echo "Installing frontend dependencies..."
    (cd web && npm install)
fi

# Start backend
echo "Starting backend on http://localhost:8000 ..."
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Start frontend
echo "Starting frontend on http://localhost:5173 ..."
(cd web && npm run dev -- --host 0.0.0.0) &
FRONTEND_PID=$!

echo ""
echo "  Backend:  http://localhost:8000"
echo "  Frontend: http://localhost:5173"
echo "  API docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers."

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait
