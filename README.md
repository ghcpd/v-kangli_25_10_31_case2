# CollabDocs Prototype

CollabDocs is a minimal real-time collaborative text editor prototype implemented with FastAPI and native browser WebSockets. Multiple users can edit the same document simultaneously, observe presence information, and rely on a Last Write Wins (LWW) policy for conflict resolution. A client-side debounce keeps network chatter low while preserving responsiveness.

## Features
- Real-time WebSocket updates with shared document state
- LWW conflict handling to favor the latest timestamped changes
- Live presence indicator that tracks the number of connected collaborators
- Debounced client edits (~400 ms) to reduce redundant traffic
- Automated test suite covering collaboration and error handling flows
- Dockerfile and requirements for reproducible environments

## Getting Started

### Prerequisites
- Python 3.10+
- Node/NPM not required (vanilla JS frontend)

### Installation
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Running the Server
```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Open `http://localhost:8000` in multiple browser tabs to collaborate.

### Automated Tests
```powershell
./run_tests.sh
```
> On Windows without WSL, run `bash run_tests.sh` from Git Bash or execute `python -m pytest` directly.

### Docker Usage
```powershell
docker build -t collabdocs .
docker run -p 8000:8000 collabdocs
```

## Project Structure
```
app/               # FastAPI application
static/            # Frontend assets (HTML, JS, CSS)
tests/             # Pytest suite and report template
run_tests.sh       # Convenience script for automated testing
requirements.txt   # Python dependency lock-in
Dockerfile         # Containerized runtime definition
```

## Testing & Reporting
- Execute `./run_tests.sh` to validate collaboration behaviors.
- Document execution outcomes with `tests/test_report_template.md`.

## Roadmap Ideas
- Operational Transform (OT) or CRDT-based conflict resolution
- Authentication and per-document access control
- Rich-text editing with a collaborative editor framework layered on the WebSocket API