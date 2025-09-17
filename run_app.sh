#!/bin/bash

echo "Starting Rockfall Prediction Application..."

# Start the backend server in a new terminal window
echo "Starting FastAPI backend server..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    open -a Terminal.app "cd $(pwd)/backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"
else
    # Linux
    x-terminal-emulator -e "cd $(pwd)/backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000" &
fi

# Wait for the backend to start
echo "Waiting for backend to initialize..."
sleep 5

# Start the frontend dev server in a new terminal window
echo "Starting Vite frontend server..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    open -a Terminal.app "cd $(pwd) && npm run dev"
else
    # Linux
    x-terminal-emulator -e "cd $(pwd) && npm run dev" &
fi

echo "Both servers are now running."
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo ""
echo "Press Ctrl+C to exit..."
read -r