import time
from fastapi.testclient import TestClient
from collabdocs.app.main import app


client = TestClient(app)


def wait_for(ws, predicate, timeout=2.0):
    end = time.time() + timeout
    seen = []
    while time.time() < end:
        try:
            msg = ws.receive_json(timeout=0.2)
            seen.append(msg)
            if predicate(msg):
                return seen
        except Exception:
            pass
    return seen


def test_presence_and_init():
    with client.websocket_connect("/ws") as ws1:
        init1 = ws1.receive_json()
        assert init1["type"] == "init"
        assert init1["user_count"] == 1
        with client.websocket_connect("/ws") as ws2:
            init2 = ws2.receive_json()
            assert init2["type"] == "init"
            # Poll /state until user_count == 2
            end = time.time() + 2.0
            got = False
            while time.time() < end:
                r = client.get("/state")
                assert r.status_code == 200
                if r.json()["user_count"] == 2:
                    got = True
                    break
                time.sleep(0.05)
            assert got, "Did not observe user_count == 2 via /state"


def test_update_propagation():
    with client.websocket_connect("/ws") as ws1:
        ws1.receive_json()  # init
        with client.websocket_connect("/ws") as ws2:
            ws2.receive_json()  # init
            content = "Hello World"
            ws1.send_json({"type": "update", "content": content})
            # Poll state for content
            end = time.time() + 2.0
            observed = False
            while time.time() < end:
                r = client.get("/state")
                assert r.status_code == 200
                if r.json()["content"] == content:
                    observed = True
                    break
                time.sleep(0.05)
            assert observed, "Content update not reflected in /state"


def test_last_write_wins():
    with client.websocket_connect("/ws") as ws1:
        ws1.receive_json()  # init
        with client.websocket_connect("/ws") as ws2:
            ws2.receive_json()  # init
            ws1.send_json({"type": "update", "content": "First"})
            # tiny delay to ensure ordering difference in same thread environment
            time.sleep(0.01)
            ws2.send_json({"type": "update", "content": "Second"})
            end = time.time() + 3.0
            final = None
            last_version = -1
            while time.time() < end:
                r = client.get("/state")
                assert r.status_code == 200
                data = r.json()
                final = data["content"]
                last_version = data["version"]
                if final == "Second":
                    break
                time.sleep(0.05)
            assert final == "Second", f"Expected 'Second' got {final} (version={last_version})"
