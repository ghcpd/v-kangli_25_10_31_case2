# CollabDocs – Real-time Collaborative Editing Prototype

CollabDocs is a Python-based prototype that demonstrates real-time collaborative text editing. It enables multiple users to connect to the same document, view presence information, and apply edits that propagate instantly with a simple Last-Write-Wins (LWW) conflict strategy.

## ✨ Features

- 🔄 **Real-time collaboration** powered by FastAPI WebSockets
- 🧠 **LWW conflict handling** so the newest update always wins
- 👥 **Live presence counter** that tracks active collaborators
- ⚡ **Client-side debounce (400 ms)** to limit redundant network traffic
- 📦 **Reproducible environments** via `requirements.txt` and Dockerfile
- ✅ **Automated integration tests** runnable with a single script (`./scripts/run_test.sh`)
- 📊 **Test reporting template** for consistent quality tracking

## 🧱 Architecture Overview

| Layer | Technology | Description |
|-------|------------|-------------|
| Backend | FastAPI + WebSockets | Exposes `/ws/document` for document sync and `/health` for readiness checks. |
| State Management | In-memory `DocumentState` | Stores document content and monotonically increasing version for LWW semantics. |
| Presence | `ConnectionManager` | Tracks WebSocket connections and broadcasts `presence` events on join/leave. |
| Frontend | Vanilla HTML/CSS/JS | Connects to the WebSocket, applies 400 ms debounce when emitting updates, and renders presence + connection status. |
| Testing | Pytest + FastAPI TestClient | Validates document broadcast flow and presence accuracy end-to-end. |

## 🚀 Quick Start

1. **Install dependencies** (Python 3.10+ recommended):
	 ```powershell
	 python -m venv venv
	 venv\Scripts\activate
	 pip install -r requirements.txt
	 ```

2. **Run the development server**:
	 ```powershell
	 uvicorn app.main:app --reload
	 ```

3. **Open the editor UI**: Visit `http://127.0.0.1:8000/` in multiple browser tabs to see collaboration in action.

## 🧪 Automated Testing

- Execute all tests with one command:
	```bash
	./scripts/run_test.sh
	```
	(On Windows PowerShell, run `bash scripts/run_test.sh`.)

- The suite covers:
	- Broadcast of updates between concurrent collaborators
	- Accurate online user counts during connect/disconnect events

- Capture outcomes with the reusable template in `docs/test_report_template.md`.

## 🐳 Dockerized Workflow

Build a reproducible container image and run the server:

```powershell
docker build -t collabdocs .
docker run --rm -p 8000:8000 collabdocs
```

## 📂 Repository Layout

```
app/             # FastAPI application and collaborative state management
frontend/        # Static client assets (HTML, CSS, JS)
tests/           # Pytest integration suite
scripts/         # Utility scripts including run_test.sh
docs/            # Documentation assets (e.g., test report template)
Dockerfile       # Container definition for reproducible environments
requirements.txt # Python dependency lock
```

## 📝 Test Reporting

Use `docs/test_report_template.md` to log build identifiers, outcomes, and follow-ups after each test run. Attach the pytest summary output for auditability.

## 🙌 Contributing

1. Fork and clone the repository.
2. Create a virtual environment and install requirements.
3. Implement your changes along with automated tests.
4. Run `./scripts/run_test.sh` and document the results using the template before submitting a pull request.

---

Made with ❤️ to showcase collaborative editing fundamentals using approachable Python tooling.