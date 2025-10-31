import asyncio
from dataclasses import dataclass
from typing import Set, Optional
from fastapi import WebSocket


@dataclass
class DocumentState:
    content: str = ""
    version: int = 0  # monotonically increasing


class StateManager:
    def __init__(self) -> None:
        self._lock = asyncio.Lock()
        self.doc = DocumentState()
        self.connections: Set[WebSocket] = set()

    async def register(self, ws: WebSocket) -> None:
        async with self._lock:
            self.connections.add(ws)

    async def unregister(self, ws: WebSocket) -> None:
        async with self._lock:
            self.connections.discard(ws)

    async def update_document(self, new_content: str) -> DocumentState:
        async with self._lock:
            self.doc.version += 1
            self.doc.content = new_content
            return DocumentState(content=self.doc.content, version=self.doc.version)

    async def broadcast(self, message: dict, exclude: Optional[WebSocket] = None) -> None:
        to_remove = []
        async with self._lock:
            targets = list(self.connections)
        for ws in targets:
            if exclude is not None and ws is exclude:
                continue
            try:
                await ws.send_json(message)
            except Exception:
                to_remove.append(ws)
        if to_remove:
            async with self._lock:
                for ws in to_remove:
                    self.connections.discard(ws)

    async def user_count(self) -> int:
        async with self._lock:
            return len(self.connections)

state_manager = StateManager()
