#!/bin/bash

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Start FastAPI backend in background
echo "Starting FastAPI backend on port 8000..."
cd "$SCRIPT_DIR/backend" && python -m uvicorn main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait a bit for backend to start
sleep 3

# Start Vite frontend on port 5000
echo "Starting Vite frontend on port 5000..."
cd "$SCRIPT_DIR"
npm run dev

# Cleanup on exit
trap "kill $BACKEND_PID" EXIT
