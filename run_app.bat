@echo off
echo Starting Rockfall Prediction Application...

REM Start the backend server in a new window
echo Starting FastAPI backend server...
start cmd /k "cd backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"

REM Wait for the backend to start
echo Waiting for backend to initialize...
timeout /t 5 /nobreak > nul

REM Start the frontend dev server in a new window
echo Starting Vite frontend server...
start cmd /k "npm run dev"

echo Both servers are now running.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo.
echo Press any key to exit...
pause > nul