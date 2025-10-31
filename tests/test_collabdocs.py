import asyncio
from pathlib import Path
from typing import Any, Dict

import pytest
from fastapi.testclient import TestClient

from app.main import app, document_manager


@pytest.fixture(autouse=True)
def reset_document_state() -> None:
    """Ensure each test starts with a clean document."""
    asyncio.run(document_manager.reset())
    yield
    asyncio.run(document_manager.reset())


def wait_for_type(socket, expected: str) -> Dict[str, Any]:
    for _ in range(5):
        message = socket.receive_json()
        if message.get("type") == expected:
            return message
    raise AssertionError(f"Did not receive message of type {expected}")


def test_root_serves_client_html() -> None:
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert "CollabDocs" in response.text
        assert "textarea" in response.text


def test_websocket_updates_and_presence() -> None:
    with TestClient(app) as client:
        with client.websocket_connect("/ws") as ws1:
            snapshot = wait_for_type(ws1, "snapshot")
            assert snapshot["text"] == ""
            assert snapshot["online"] == 1

            presence = wait_for_type(ws1, "presence")
            assert presence["online"] == 1

            with client.websocket_connect("/ws") as ws2:
                snapshot2 = wait_for_type(ws2, "snapshot")
                assert snapshot2["online"] == 2

                # Existing client receives updated presence count.
                presence_for_ws1 = wait_for_type(ws1, "presence")
                assert presence_for_ws1["online"] == 2

                presence_for_ws2 = wait_for_type(ws2, "presence")
                assert presence_for_ws2["online"] == 2

                # First client updates the document.
                ws1.send_json({"text": "hello"})
                update_for_ws1 = wait_for_type(ws1, "update")
                assert update_for_ws1["text"] == "hello"
                assert update_for_ws1["online"] == 2

                update_for_ws2 = wait_for_type(ws2, "update")
                assert update_for_ws2["text"] == "hello"
                assert update_for_ws2["online"] == 2

                # Second client overwrites, confirming LWW behaviour.
                ws2.send_json({"text": "world"})
                update_for_ws2_again = wait_for_type(ws2, "update")
                assert update_for_ws2_again["text"] == "world"

                update_for_ws1_again = wait_for_type(ws1, "update")
                assert update_for_ws1_again["text"] == "world"

        state_response = client.get("/state")
        assert state_response.status_code == 200
        state = state_response.json()
        assert state["text"] == "world"
        assert state["online"] == 0


def test_client_contains_debounce_constant() -> None:
    client_html = (Path(__file__).resolve().parents[1] / "app" / "client.html").read_text(encoding="utf-8")
    assert "DEBOUNCE_MS = 400" in client_html
