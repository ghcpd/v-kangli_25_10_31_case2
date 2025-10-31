from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Dict, List, Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

DEFAULT_DOCUMENT = """Welcome to CollabDocs!\nStart editing to collaborate in real time."""

app = FastAPI(title="CollabDocs")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


document_state: Dict[str, float | str] = {"content": DEFAULT_DOCUMENT, "timestamp": 0.0}
document_lock = asyncio.Lock()


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: Set[WebSocket] = set()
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

    async def broadcast_json(self, message: Dict[str, object]) -> None:
        to_remove: List[WebSocket] = []
        async with self._lock:
            connections = list(self._connections)
        for connection in connections:
            try:
                await connection.send_json(message)
            except RuntimeError:
                to_remove.append(connection)
        if to_remove:
            async with self._lock:
                for conn in to_remove:
                    self._connections.discard(conn)

    async def send_json(self, websocket: WebSocket, message: Dict[str, object]) -> None:
        await websocket.send_json(message)


manager = ConnectionManager()


@app.get("/", response_class=HTMLResponse)
async def read_index() -> str:
    index_path = STATIC_DIR / "index.html"
    return index_path.read_text(encoding="utf-8")


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        async with document_lock:
            current_content = document_state["content"]
            current_timestamp = document_state["timestamp"]

        await manager.send_json(
            websocket,
            {
                "type": "initial_state",
                "content": current_content,
                "timestamp": current_timestamp,
                "users": await manager.count(),
            },
        )
        await manager.broadcast_json({"type": "presence", "users": await manager.count()})

        while True:
            message = await websocket.receive_text()
            try:
                payload = json.loads(message)
            except json.JSONDecodeError:
                await manager.send_json(
                    websocket,
                    {"type": "error", "detail": "Invalid JSON payload."},
                )
                continue

            if not isinstance(payload, dict):
                await manager.send_json(
                    websocket,
                    {"type": "error", "detail": "Payload must be a JSON object."},
                )
                continue

            content = payload.get("content")
            timestamp = payload.get("timestamp")

            if not isinstance(content, str) or not isinstance(timestamp, (int, float)):
                await manager.send_json(
                    websocket,
                    {
                        "type": "error",
                        "detail": "Payload requires string 'content' and numeric 'timestamp'.",
                    },
                )
                continue

            broadcast_payload: Dict[str, object] | None = None
            direct_payload: Dict[str, object] | None = None

            async with document_lock:
                current_timestamp = float(document_state["timestamp"])
                if float(timestamp) >= current_timestamp:
                    document_state["content"] = content
                    document_state["timestamp"] = float(timestamp)
                    broadcast_payload = {
                        "type": "document_update",
                        "content": document_state["content"],
                        "timestamp": document_state["timestamp"],
                    }
                else:
                    direct_payload = {
                        "type": "document_update",
                        "content": document_state["content"],
                        "timestamp": document_state["timestamp"],
                    }

            if broadcast_payload is not None:
                await manager.broadcast_json(broadcast_payload)
            elif direct_payload is not None:
                await manager.send_json(websocket, direct_payload)
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(websocket)
        await manager.broadcast_json({"type": "presence", "users": await manager.count()})
