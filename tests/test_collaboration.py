import pytest
from fastapi.testclient import TestClient

from app.main import DEFAULT_DOCUMENT, app, document_state


@pytest.fixture(autouse=True)
def reset_document_state():
    document_state["content"] = DEFAULT_DOCUMENT
    document_state["timestamp"] = 0.0
    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def _drain_initial_messages(ws):
    # Initial state followed by presence broadcast.
    initial = ws.receive_json()
    assert initial["type"] == "initial_state"
    presence = ws.receive_json()
    assert presence["type"] == "presence"
    return initial, presence


def test_initial_connection_receives_state_and_presence(client):
    with client.websocket_connect("/ws") as connection:
        initial, presence = _drain_initial_messages(connection)
        assert initial["content"] == DEFAULT_DOCUMENT
        assert isinstance(initial["users"], int)
        assert presence["users"] >= 1


def test_last_write_wins_across_clients(client):
    with client.websocket_connect("/ws") as first:
        _drain_initial_messages(first)

        with client.websocket_connect("/ws") as second:
            _drain_initial_messages(second)
            # First connection receives a presence update reflecting the newcomer.
            newcomer_presence = first.receive_json()
            assert newcomer_presence == {"type": "presence", "users": 2}

            first_timestamp = 1_000_000
            update_payload = {"content": "Draft v1", "timestamp": first_timestamp}
            first.send_json(update_payload)

            update_first = first.receive_json()
            update_second = second.receive_json()
            assert update_first["type"] == "document_update"
            assert update_second == update_first
            assert update_first["content"] == "Draft v1"

            # Older timestamp should be rejected and trigger a state echo.
            stale_payload = {"content": "Old edit", "timestamp": first_timestamp - 5}
            second.send_json(stale_payload)
            stale_response = second.receive_json()
            assert stale_response["content"] == "Draft v1"

            # Newer timestamp must take over.
            fresh_payload = {"content": "Draft v2", "timestamp": first_timestamp + 250}
            second.send_json(fresh_payload)
            latest_to_first = first.receive_json()
            latest_to_second = second.receive_json()
            assert latest_to_first["content"] == "Draft v2"
            assert latest_to_second == latest_to_first


def test_invalid_payload_returns_error(client):
    with client.websocket_connect("/ws") as connection:
        _drain_initial_messages(connection)
        connection.send_text("not json")
        error_message = connection.receive_json()
        assert error_message["type"] == "error"
        assert "Invalid JSON" in error_message["detail"]
