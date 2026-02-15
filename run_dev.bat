@echo off
REM Growth Radar – Windows dev launcher
REM Starts backend and frontend.

echo === Growth Radar Dev Server ===

REM Install Python deps if needed
python -c "import fastapi" 2>nul || pip install -e ".[dev]"

REM Init DB + seed
echo Initializing database and seeding sample data...
python -m app.seed

REM Install Node deps if needed
if not exist "web\node_modules" (
    echo Installing frontend dependencies...
    cd web && npm install && cd ..
)

echo.
echo Starting backend on http://localhost:8000 ...
start /B python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

echo Starting frontend on http://localhost:5173 ...
cd web
start /B npm run dev -- --host 0.0.0.0
cd ..

echo.
echo   Backend:  http://localhost:8000
echo   Frontend: http://localhost:5173
echo   API docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop.
pause > nul
