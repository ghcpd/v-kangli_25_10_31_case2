"""CollabDocs FastAPI application.

Implements a simple real-time collaborative editor using WebSockets with a
Last-Write-Wins conflict strategy.
"""
from __future__ import annotations

import asyncio
import time
from pathlib import Path
from typing import Dict, List, Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse


class DocumentManager:
    """Manage the shared document state and websocket clients."""

    def __init__(self) -> None:
        self._text: str = ""
        self._last_update: float = 0.0
        self._lock = asyncio.Lock()
        self._connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        """Accept a websocket connection and send the current snapshot."""
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)
            online = len(self._connections)
            snapshot = {
                "type": "snapshot",
                "text": self._text,
                "online": online,
            }
        await websocket.send_json(snapshot)
        await self._broadcast_presence()

    async def disconnect(self, websocket: WebSocket) -> None:
        """Remove a websocket connection and broadcast updated presence."""
        async with self._lock:
            self._connections.discard(websocket)
        await self._broadcast_presence()

    async def update_text(self, text: str) -> None:
        """Apply a text update and broadcast it if it wins."""
        timestamp = time.time()
        async with self._lock:
            if timestamp >= self._last_update:
                self._text = text
                self._last_update = timestamp
                online = len(self._connections)
                payload: Dict[str, object] = {
                    "type": "update",
                    "text": self._text,
                    "online": online,
                }
            else:
                payload = {}
        if payload:
            await self._broadcast(payload)

    async def snapshot(self) -> Dict[str, object]:
        """Return a snapshot of the current state for diagnostics/tests."""
        async with self._lock:
            return {
                "text": self._text,
                "online": len(self._connections),
                "last_update": self._last_update,
            }

    async def reset(self) -> None:
        """Reset document content without touching active connections."""
        async with self._lock:
            self._text = ""
            self._last_update = 0.0

    async def _broadcast_presence(self) -> None:
        async with self._lock:
            message = {"type": "presence", "online": len(self._connections)}
        await self._broadcast(message)

    async def _broadcast(self, message: Dict[str, object]) -> None:
        async with self._lock:
            targets: List[WebSocket] = list(self._connections)
        stale: List[WebSocket] = []
        for connection in targets:
            try:
                await connection.send_json(message)
            except Exception:
                stale.append(connection)
        if stale:
            async with self._lock:
                for connection in stale:
                    self._connections.discard(connection)


def get_client_html() -> str:
    html_path = Path(__file__).with_name("client.html")
    return html_path.read_text(encoding="utf-8")


app = FastAPI(title="CollabDocs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

document_manager = DocumentManager()


@app.get("/", response_class=HTMLResponse)
async def root() -> HTMLResponse:
    """Serve the collaborative editor client."""
    return HTMLResponse(get_client_html())


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await document_manager.connect(websocket)
    try:
        while True:
            message = await websocket.receive_json()
            text = message.get("text")
            if text is None:
                continue
            await document_manager.update_text(str(text))
    except WebSocketDisconnect:
        await document_manager.disconnect(websocket)
    except Exception:
        await document_manager.disconnect(websocket)
        raise


@app.get("/state")
async def state() -> Dict[str, object]:
    """Expose the current state for monitoring/tests."""
    snapshot = await document_manager.snapshot()
    return {"text": snapshot["text"], "online": snapshot["online"]}
