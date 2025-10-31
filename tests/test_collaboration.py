"""Integration tests for the CollabDocs collaborative editing workflow."""

from __future__ import annotations

import itertools
from typing import Callable

from fastapi.testclient import TestClient


def _next_message(ws, predicate: Callable[[dict], bool]) -> dict:
    """Consume WebSocket messages until the predicate returns True."""

    # Limit to prevent infinite loops in the unlikely event of no message.
    for _ in itertools.repeat(None, 10):
        message = ws.receive_json()
        if predicate(message):
            return message
    raise AssertionError("Expected message not received from WebSocket stream")


def test_document_updates_broadcast_and_resolve_last_writer(client: TestClient) -> None:
    """Latest update should propagate to every participant using LWW semantics."""

    with client.websocket_connect("/ws/document") as ws_a:
        # Initial snapshot & presence count for user A.
        init_a = ws_a.receive_json()
        assert init_a["type"] == "document"
        presence_a = _next_message(ws_a, lambda msg: msg["type"] == "presence")
        assert presence_a["count"] == 1

        with client.websocket_connect("/ws/document") as ws_b:
            init_b = ws_b.receive_json()
            assert init_b["type"] == "document"

            # Both participants should see a presence update reflecting two users.
            presence_a = _next_message(ws_a, lambda msg: msg["type"] == "presence")
            presence_b = _next_message(ws_b, lambda msg: msg["type"] == "presence")
            assert presence_a["count"] == 2
            assert presence_b["count"] == 2

            # A performs an update which should broadcast to both clients.
            ws_a.send_json({"type": "update", "content": "Hello, world!"})
            update_a = _next_message(ws_a, lambda msg: msg["type"] == "document")
            update_b = _next_message(ws_b, lambda msg: msg["type"] == "document")
            assert update_a["content"] == "Hello, world!"
            assert update_b["content"] == "Hello, world!"
            first_version = update_a["version"]
            assert first_version == update_b["version"] >= 1

            # B writes afterwards; the second write should win globally.
            ws_b.send_json({"type": "update", "content": "Last writer wins"})
            update_a2 = _next_message(ws_a, lambda msg: msg["type"] == "document")
            update_b2 = _next_message(ws_b, lambda msg: msg["type"] == "document")
            assert update_a2["content"] == "Last writer wins"
            assert update_b2["content"] == "Last writer wins"
            assert update_a2["version"] == update_b2["version"] > first_version

        # After B disconnects, the presence count should drop back to one.
        presence_after = _next_message(ws_a, lambda msg: msg["type"] == "presence")
        assert presence_after["count"] == 1


def test_presence_broadcasts_on_connect_and_disconnect(client: TestClient) -> None:
    """Presence counter should reflect active connections in real time."""

    with client.websocket_connect("/ws/document") as ws_a:
        ws_a.receive_json()  # initial document snapshot
        presence = _next_message(ws_a, lambda msg: msg["type"] == "presence")
        assert presence["count"] == 1

        with client.websocket_connect("/ws/document") as ws_b:
            ws_b.receive_json()
            presence_a = _next_message(ws_a, lambda msg: msg["type"] == "presence")
            presence_b = _next_message(ws_b, lambda msg: msg["type"] == "presence")
            assert presence_a["count"] == 2
            assert presence_b["count"] == 2

        # ws_b context closes here; ws_a should be notified about the departure.
        presence_after = _next_message(ws_a, lambda msg: msg["type"] == "presence")
        assert presence_after["count"] == 1