# CollabDocs

CollabDocs is a minimal real-time collaborative text editor prototype built with
FastAPI and WebSockets. Multiple users can edit the same document
simultaneously; edits use a simple Last-Write-Wins strategy and the UI shows the
current number of active collaborators. A 400&nbsp;ms debounce on the client keeps
network traffic manageable while preserving responsive feedback.

## Running the app

1. Install dependencies:

	```bash
	pip install -r requirements.txt
	```

2. Start the development server:

	```bash
	uvicorn app.main:app --reload
	```

3. Open `http://localhost:8000` in multiple browser tabs to collaborate.

## Tests

Execute the automated test suite with:

```bash
./run_test.sh
```

The helper script disables third-party pytest auto-discovery to keep the test
environment reproducible. The tests cover websocket collaboration, presence
tracking, HTML delivery, and the 400&nbsp;ms debounce setting in the client.