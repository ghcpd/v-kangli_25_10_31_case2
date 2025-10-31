import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from .server_state import state_manager
from .models import UpdateMessage
from pathlib import Path
import asyncio
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="CollabDocs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
async def index():
    html = (static_dir / "index.html").read_text(encoding="utf-8")
    return HTMLResponse(html)


@app.get("/state")
async def get_state():
    return {"content": state_manager.doc.content, "version": state_manager.doc.version, "user_count": await state_manager.user_count()}


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    await state_manager.register(ws)
    try:
        # Send init message
        user_count = await state_manager.user_count()
        await ws.send_json({
            "type": "init",
            "content": state_manager.doc.content,
            "version": state_manager.doc.version,
            "user_count": user_count,
        })
        # Broadcast presence (will also reach this client, harmless)
        presence_msg = {"type": "presence", "user_count": user_count}
        await state_manager.broadcast(presence_msg)
        while True:
            raw = await ws.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                await ws.send_json({"type": "error", "message": "Invalid JSON"})
                continue
            if data.get("type") == "update":
                try:
                    msg = UpdateMessage(**data)
                except Exception:
                    await ws.send_json({"type": "error", "message": "Invalid update payload"})
                    continue
                doc_state = await state_manager.update_document(msg.content)
                user_count = await state_manager.user_count()
                update_msg = {"type": "doc_update", "content": doc_state.content, "version": doc_state.version, "user_count": user_count}
                # Send to everyone including sender for simplicity
                await state_manager.broadcast(update_msg)
            else:
                await ws.send_json({"type": "error", "message": "Unknown message type"})
    except WebSocketDisconnect:
        pass
    finally:
        await state_manager.unregister(ws)
        user_count = await state_manager.user_count()
        await state_manager.broadcast({"type": "presence", "user_count": user_count})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("collabdocs.app.main:app", host="0.0.0.0", port=8000, reload=False)
