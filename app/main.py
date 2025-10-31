"""
CollabDocs - Main FastAPI Application
Handles WebSocket connections for real-time collaborative editing
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from datetime import datetime
import json
import asyncio
from typing import Dict, Set
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="CollabDocs", version="1.0.0")

# Document storage with Last Write Wins (LWW) strategy
class DocumentStore:
    def __init__(self):
        self.content: str = ""
        self.last_modified: datetime = datetime.now()
        self.version: int = 0
    
    def update(self, new_content: str, timestamp: datetime) -> bool:
        """
        Update document using Last Write Wins strategy
        Returns True if update was applied
        """
        if timestamp >= self.last_modified:
            self.content = new_content
            self.last_modified = timestamp
            self.version += 1
            logger.info(f"Document updated to version {self.version}")
            return True
        return False
    
    def get_content(self) -> Dict:
        return {
            "content": self.content,
            "version": self.version,
            "last_modified": self.last_modified.isoformat()
        }

# Connection manager for WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: Dict, exclude: WebSocket = None):
        """Broadcast message to all connected clients except the sender"""
        disconnected = set()
        for connection in self.active_connections:
            if connection != exclude:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"Error sending message: {e}")
                    disconnected.add(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)
    
    def get_user_count(self) -> int:
        return len(self.active_connections)

# Initialize global instances
document = DocumentStore()
manager = ConnectionManager()

@app.get("/", response_class=HTMLResponse)
async def get_index():
    """Serve the main HTML page"""
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return """
        <html>
            <head><title>CollabDocs</title></head>
            <body>
                <h1>CollabDocs</h1>
                <p>Error: static/index.html not found. Please ensure the file exists.</p>
            </body>
        </html>
        """

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "active_users": manager.get_user_count()
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time collaboration
    
    Message format:
    - Client to Server: {"type": "update", "content": "...", "timestamp": "..."}
    - Server to Client: {"type": "update", "content": "...", "version": 123, "user_count": 3}
    - Server to Client: {"type": "sync", "content": "...", "version": 123}
    - Server to Client: {"type": "user_count", "count": 3}
    """
    await manager.connect(websocket)
    
    try:
        # Send initial sync message with current document state
        await websocket.send_json({
            "type": "sync",
            "content": document.content,
            "version": document.version,
            "user_count": manager.get_user_count()
        })
        
        # Notify all clients about user count change
        await manager.broadcast({
            "type": "user_count",
            "count": manager.get_user_count()
        })
        
        # Handle incoming messages
        while True:
            data = await websocket.receive_json()
            
            if data.get("type") == "update":
                content = data.get("content", "")
                timestamp_str = data.get("timestamp")
                
                try:
                    timestamp = datetime.fromisoformat(timestamp_str)
                except (ValueError, TypeError):
                    timestamp = datetime.now()
                
                # Update document with LWW strategy
                if document.update(content, timestamp):
                    # Broadcast update to all other clients
                    await manager.broadcast({
                        "type": "update",
                        "content": content,
                        "version": document.version,
                        "user_count": manager.get_user_count()
                    }, exclude=websocket)
                    
                    # Acknowledge to sender
                    await websocket.send_json({
                        "type": "ack",
                        "version": document.version,
                        "user_count": manager.get_user_count()
                    })
            
            elif data.get("type") == "ping":
                # Respond to ping with user count
                await websocket.send_json({
                    "type": "pong",
                    "user_count": manager.get_user_count()
                })
    
    except WebSocketDisconnect:
        logger.info("Client disconnected normally")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket)
        # Notify remaining clients about user count change
        await manager.broadcast({
            "type": "user_count",
            "count": manager.get_user_count()
        })

@app.get("/api/document")
async def get_document():
    """Get current document content"""
    return document.get_content()

@app.post("/api/document/reset")
async def reset_document():
    """Reset document to empty state (for testing)"""
    document.content = ""
    document.version = 0
    document.last_modified = datetime.now()
    
    # Notify all clients
    await manager.broadcast({
        "type": "update",
        "content": "",
        "version": 0,
        "user_count": manager.get_user_count()
    })
    
    return {"status": "reset", "version": 0}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
