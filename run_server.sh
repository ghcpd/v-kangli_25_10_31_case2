#!/bin/bash

# CollabDocs Server Startup Script
# Starts the FastAPI server with uvicorn

set -e

echo "======================================"
echo "CollabDocs Server"
echo "======================================"
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Set environment variables
export PYTHONUNBUFFERED=1

# Server configuration
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"
RELOAD="${RELOAD:-true}"

echo "Starting CollabDocs server..."
echo "Host: $HOST"
echo "Port: $PORT"
echo ""
echo "Access the application at:"
echo "  http://localhost:$PORT"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start server with auto-reload for development
if [ "$RELOAD" = "true" ]; then
    uvicorn app.main:app --host "$HOST" --port "$PORT" --reload
else
    uvicorn app.main:app --host "$HOST" --port "$PORT"
fi
