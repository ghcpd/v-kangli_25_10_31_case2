CollabDocs
===========

Real-time collaborative document editing prototype built with FastAPI and WebSockets.

Features
--------
* Multiple users edit the same shared text document.
* Real-time updates broadcast to all connected clients.
* Simple Last Write Wins (LWW) conflict resolution using a monotonic version counter.
* User presence: live online user count.
* Client-side 400ms debounce to limit update frequency.
* Automated tests (pytest) covering presence, update propagation, and LWW behavior.
* Test reporting tooling (JUnit XML + summarized report generator).
* Dockerfile & scripts for reproducible environment.

Project Layout
--------------
```
collabdocs/
  app/
    main.py              # FastAPI app & WebSocket endpoint
    server_state.py      # Shared in-memory state management
    models.py            # Pydantic models (wire protocol)
    static/
      index.html         # Simple browser client
  tests/
    test_realtime.py     # WebSocket + HTTP integration tests
  reports/
    template.md          # Report template with placeholders
  scripts/
    generate_report.py   # Converts JUnit XML -> human summary
requirements.txt
Dockerfile
run_server.ps1 / run_server.sh
run_tests.ps1  / run_tests.sh
LICENSE
README.md
```

Quick Start (Local)
-------------------
1. Create & activate a virtual environment (optional but recommended).
2. Install dependencies.
3. Run the server.
4. Open the app in your browser.

Example (PowerShell):
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m collabdocs.app.main
```
Then open: http://127.0.0.1:8000

Or use helper script:
```
./run_server.ps1
```

Running Tests
-------------
PowerShell:
```
./run_tests.ps1
```
Bash:
```
./run_tests.sh
```

The test run will produce:
* JUnit XML: `reports/junit.xml`
* Human summary: `reports/test_report.txt`

Docker Usage
------------
Build & run the container:
```
docker build -t collabdocs .
docker run -p 8000:8000 collabdocs
```
Open http://127.0.0.1:8000

Design Notes
------------
State is held in-memory (single-process) for simplicity. In production you'd externalize state (Redis / CRDT service). LWW is implemented via an incrementing integer `version` ensuring strict ordering of writes.

Wire Protocol (WebSocket)
-------------------------
Messages are JSON objects with a `type` field.

Inbound (client -> server):
* `{ "type": "update", "content": "..." }`

Outbound (server -> clients):
* `init`       : `{ "type": "init", "content": str, "version": int, "user_count": int }`
* `doc_update` : `{ "type": "doc_update", "content": str, "version": int, "user_count": int }`
* `presence`   : `{ "type": "presence", "user_count": int }`
* `error`      : `{ "type": "error", "message": str }`

Tests rely on these message types; changing them requires updating tests accordingly.

Limitations
-----------
* No authentication / multi-document support.
* In-memory state lost on restart.
* LWW may overwrite intermediate edits (expected for this prototype requirement).

Next Steps / Ideas
------------------
* Per-character OT or CRDT (e.g., Yjs) instead of full document replacement.
* User cursors & selections.
* Persistence layer & multi-doc routing.
* Auth + per-user IDs.
* Horizontal scalability with shared backing store.

License
-------
MIT License (see `LICENSE`).
