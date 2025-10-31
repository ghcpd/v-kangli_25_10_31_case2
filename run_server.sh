#!/usr/bin/env bash
set -euo pipefail
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"
echo "Starting CollabDocs server on $HOST:$PORT..."
pip install -r requirements.txt >/dev/null
ATTEMPTS=5
for ((i=0;i<ATTEMPTS;i++)); do
	echo "Launching uvicorn on $HOST:$PORT";
	if python -m uvicorn collabdocs.app.main:app --host "$HOST" --port "$PORT"; then
		exit 0
	else
		echo "Port $PORT busy, trying next..." >&2
		PORT=$((PORT+1))
	fi
done
echo "Failed to find free port after $ATTEMPTS attempts" >&2
exit 1
