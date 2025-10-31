"""CollabDocs FastAPI application with WebSocket collaboration support."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles


class DocumentState:
    """In-memory document store implementing an LWW conflict strategy."""

    def __init__(self) -> None:
        self._content: str = ""
        self._version: int = 0
        self._lock = asyncio.Lock()

    async def snapshot(self) -> tuple[str, int]:
        async with self._lock:
            return self._content, self._version

    async def apply_update(self, content: str) -> tuple[str, int]:
        async with self._lock:
            self._version += 1
            self._content = content
            return self._content, self._version


class ConnectionManager:
    """Tracks active WebSocket connections and enables message broadcast."""

    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self._connections.discard(websocket)

    async def count(self) -> int:
        async with self._lock:
            return len(self._connections)

    async def broadcast(self, message: dict[str, Any]) -> None:
        payload = json.dumps(message)
        async with self._lock:
            targets = list(self._connections)

        if not targets:
            return

        send_tasks = [connection.send_text(payload) for connection in targets]
        await asyncio.gather(*send_tasks, return_exceptions=True)


state = DocumentState()
manager = ConnectionManager()

frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

app = FastAPI(title="CollabDocs Prototype")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if frontend_dir.exists():
    app.mount(
        "/static",
        StaticFiles(directory=frontend_dir, html=False),
        name="static",
    )


@app.get("/", response_class=HTMLResponse)
async def index() -> str:
    """Serve the bundled collaborative editor UI."""
    index_path = frontend_dir / "index.html"
    return index_path.read_text(encoding="utf-8")


@app.get("/health")
async def health() -> dict[str, str]:
    """Simple health check endpoint."""
    return {"status": "ok"}


async def broadcast_presence() -> None:
    """Notify all clients about the current number of connected users."""
    await manager.broadcast({"type": "presence", "count": await manager.count()})


async def broadcast_document(content: str, version: int) -> None:
    """Notify all clients about the latest document content."""
    await manager.broadcast({"type": "document", "content": content, "version": version})


@app.websocket("/ws/document")
async def document_socket(websocket: WebSocket) -> None:
    await manager.connect(websocket)

    try:
        content, version = await state.snapshot()
        await websocket.send_json({"type": "document", "content": content, "version": version})
        await broadcast_presence()

        while True:
            message = await websocket.receive_text()
            try:
                payload = json.loads(message)
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON payload",
                })
                continue

            if payload.get("type") != "update":
                await websocket.send_json({
                    "type": "error",
                    "message": "Unsupported message type",
                })
                continue

            next_content = payload.get("content", "")
            content, version = await state.apply_update(next_content)
            await broadcast_document(content, version)

    except WebSocketDisconnect:
        await manager.disconnect(websocket)
        await broadcast_presence()
