# CollabDocs 📝

A real-time collaborative document editing web application that allows multiple users to edit the same text simultaneously.

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

## ✨ Features

### 🤝 Real-time Collaboration
- Support multiple users editing the same document simultaneously
- Instant synchronization of changes across all connected clients
- WebSocket-based communication for low-latency updates

### ⚡ Concurrency Handling
- **Last Write Wins (LWW)** strategy for conflict resolution
- Timestamp-based update ordering
- Deterministic conflict resolution

### 👥 User Presence
- Display current number of online users
- Real-time user count updates
- Connection status indicators

### 🚀 Performance Optimization
- 400ms debounce mechanism on client side
- Efficient WebSocket message handling
- Optimized for documents up to 1MB in size

## 🏗️ Architecture

```
CollabDocs/
├── app/
│   ├── __init__.py          # Application initialization
│   └── main.py              # FastAPI application & WebSocket logic
├── static/
│   └── index.html           # Client-side UI with JavaScript
├── tests/
│   ├── __init__.py
│   └── test_collabdocs.py   # Comprehensive test suite
├── test_reports/            # Generated test reports (auto-created)
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker container definition
├── docker-compose.yml      # Docker Compose configuration
├── pytest.ini              # Pytest configuration
├── .gitignore              # Git ignore rules
├── setup.sh / setup.ps1    # Environment setup scripts
├── run_server.sh / .ps1    # Server startup scripts
├── run_test.sh / .ps1      # Test execution scripts
├── run_docker.sh / .ps1    # Docker deployment scripts
└── README.md               # This file
```

## 📋 Requirements

- **Python:** 3.10 or higher
- **pip:** Latest version
- **Docker:** (optional) For containerized deployment

## 🚀 Quick Start

### Option 1: Local Development

#### For Windows (PowerShell):

```powershell
# 1. Setup environment
.\setup.ps1

# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 3. Start the server
.\run_server.ps1
```

#### For Linux/macOS (Bash):

```bash
# 1. Setup environment
chmod +x setup.sh run_server.sh run_test.sh
./setup.sh

# 2. Activate virtual environment
source venv/bin/activate

# 3. Start the server
./run_server.sh
```

#### Access the application:
Open your browser and navigate to: **http://localhost:8000**

### Option 2: Docker Deployment

#### For Windows:
```powershell
.\run_docker.ps1
```

#### For Linux/macOS:
```bash
chmod +x run_docker.sh
./run_docker.sh
```

## 🧪 Running Tests

### Automated Test Suite

#### For Windows:
```powershell
.\run_test.ps1
```

#### For Linux/macOS:
```bash
./run_test.sh
```

### Manual Testing

```bash
# Activate virtual environment first
pytest tests/ -v

# Run specific test categories
pytest tests/ -v -m unit
pytest tests/ -v -m integration
pytest tests/ -v -m websocket

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

### Test Reports

All test reports are automatically generated in the `test_reports/` directory:
- **Text Report:** `test_report_YYYYMMDD_HHMMSS.txt`
- **HTML Report:** `test_report_YYYYMMDD_HHMMSS.html` (if pytest-html installed)
- **Coverage Report:** `coverage_html_YYYYMMDD_HHMMSS/` (if pytest-cov installed)

## 📊 Test Coverage

The test suite includes:

### Unit Tests
- ✅ DocumentStore class (initialization, updates, LWW strategy)
- ✅ ConnectionManager class (connections, broadcasting, user count)

### Integration Tests
- ✅ REST API endpoints (health, document retrieval, reset)
- ✅ WebSocket communication (connection, sync, updates)
- ✅ Multi-client collaboration

### Concurrency Tests
- ✅ Last Write Wins conflict resolution
- ✅ Rapid update handling

### Performance Tests
- ✅ Debounce mechanism verification
- ✅ Large document handling

## 🔧 Configuration

### Environment Variables

```bash
# Server host (default: 0.0.0.0)
HOST=0.0.0.0

# Server port (default: 8000)
PORT=8000

# Enable auto-reload for development (default: true)
RELOAD=true

# Python unbuffered output
PYTHONUNBUFFERED=1
```

### Debounce Configuration

The client-side debounce delay can be adjusted in `static/index.html`:

```javascript
// In CollabDocsClient constructor
this.debounceDelay = 400; // milliseconds
```

## 📡 API Documentation

### REST Endpoints

#### GET `/`
- **Description:** Serve the main HTML page
- **Response:** HTML content

#### GET `/api/health`
- **Description:** Health check endpoint
- **Response:**
  ```json
  {
    "status": "healthy",
    "version": "1.0.0",
    "active_users": 3
  }
  ```

#### GET `/api/document`
- **Description:** Get current document state
- **Response:**
  ```json
  {
    "content": "Document text...",
    "version": 42,
    "last_modified": "2025-10-31T12:34:56.789"
  }
  ```

#### POST `/api/document/reset`
- **Description:** Reset document to empty state
- **Response:**
  ```json
  {
    "status": "reset",
    "version": 0
  }
  ```

### WebSocket Protocol

#### Endpoint: `ws://localhost:8000/ws`

#### Client → Server Messages:

**Update Document:**
```json
{
  "type": "update",
  "content": "Updated document text...",
  "timestamp": "2025-10-31T12:34:56.789"
}
```

**Ping:**
```json
{
  "type": "ping"
}
```

#### Server → Client Messages:

**Initial Sync:**
```json
{
  "type": "sync",
  "content": "Current document text...",
  "version": 42,
  "user_count": 3
}
```

**Document Update:**
```json
{
  "type": "update",
  "content": "Updated document text...",
  "version": 43,
  "user_count": 3
}
```

**Acknowledgment:**
```json
{
  "type": "ack",
  "version": 43,
  "user_count": 3
}
```

**User Count Update:**
```json
{
  "type": "user_count",
  "count": 4
}
```

**Pong:**
```json
{
  "type": "pong",
  "user_count": 3
}
```

## 🎯 Usage Example

### Testing Multi-User Collaboration

1. Start the server:
   ```bash
   ./run_server.sh  # or run_server.ps1
   ```

2. Open multiple browser windows/tabs at `http://localhost:8000`

3. Start typing in any window - you'll see:
   - Changes appear in all other windows within 400ms
   - User count updates when windows connect/disconnect
   - Connection status indicators for each client

### Testing Last Write Wins

1. Open two browser windows
2. Disconnect one window from the internet (or pause in DevTools)
3. Edit in both windows
4. Reconnect the disconnected window
5. The most recent edit (by timestamp) will be preserved

## 🐛 Troubleshooting

### Issue: WebSocket connection fails
**Solution:** Ensure the server is running and check firewall settings

### Issue: Changes not syncing
**Solution:** Check browser console for errors, verify WebSocket connection status

### Issue: Tests failing
**Solution:** 
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Run tests with verbose output
pytest tests/ -v --tb=long
```

### Issue: Port already in use
**Solution:**
```bash
# Change port in environment variable
export PORT=8001  # Linux/macOS
$env:PORT = "8001"  # Windows PowerShell

# Or kill process using port 8000
# Linux/macOS: lsof -ti:8000 | xargs kill
# Windows: netstat -ano | findstr :8000
```

## 🔒 Security Considerations

- Currently designed for trusted environments
- No authentication/authorization implemented
- Consider adding user authentication for production
- Implement rate limiting for WebSocket messages
- Validate and sanitize all client input

## 📈 Performance Tips

1. **Network Optimization:**
   - Adjust debounce delay based on network conditions
   - Use compression for large documents

2. **Scalability:**
   - Consider Redis for distributed deployments
   - Implement connection pooling
   - Add horizontal scaling with load balancer

3. **Client Optimization:**
   - Implement differential sync for large documents
   - Add client-side caching

## 🛠️ Development

### Code Structure

**Backend (`app/main.py`):**
- `DocumentStore`: Manages document state and LWW logic
- `ConnectionManager`: Handles WebSocket connections
- FastAPI routes: REST API endpoints
- WebSocket endpoint: Real-time communication

**Frontend (`static/index.html`):**
- `CollabDocsClient`: WebSocket client class
- Debounced input handling
- UI state management

### Adding New Features

1. **Backend changes:** Modify `app/main.py`
2. **Frontend changes:** Modify `static/index.html`
3. **Add tests:** Update `tests/test_collabdocs.py`
4. **Run tests:** `./run_test.sh` or `.\run_test.ps1`

## 📝 License

MIT License - feel free to use this project for learning or commercial purposes.

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure all tests pass
5. Submit a pull request

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review test reports in `test_reports/`
- Check application logs

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [WebSocket Protocol](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)
- [Pytest Documentation](https://docs.pytest.org/)

## 🔄 Version History

### v1.0.0 (2025-10-31)
- Initial release
- Real-time collaboration with WebSocket
- Last Write Wins conflict resolution
- User presence tracking
- 400ms debounce optimization
- Comprehensive test suite
- Docker support
- Full documentation

---

**Built with ❤️ for collaborative editing**