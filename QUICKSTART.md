# CollabDocs - Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Setup Environment

**Windows:**
```powershell
.\setup.ps1
```

**Linux/macOS:**
```bash
chmod +x setup.sh run_server.sh run_test.sh
./setup.sh
```

### Step 2: Run Tests (Optional but Recommended)

**Windows:**
```powershell
.\run_test.ps1
```

**Linux/macOS:**
```bash
./run_test.sh
```

### Step 3: Start Server

**Windows:**
```powershell
.\run_server.ps1
```

**Linux/macOS:**
```bash
./run_server.sh
```

### Step 4: Open Browser

Navigate to: **http://localhost:8000**

---

## 🧪 Testing the Application

### Multi-User Test
1. Open **3 browser windows** at `http://localhost:8000`
2. Start typing in one window
3. Watch the text appear in all windows within 400ms
4. Notice the "Currently online: 3" counter

### LWW Conflict Test
1. Open **2 browser windows**
2. Disconnect one window's network (DevTools → Network → Offline)
3. Type different text in both windows
4. Reconnect the offline window
5. The most recent edit (by timestamp) wins

---

## 📋 What You Get

### ✅ Full Application
- Real-time collaborative editor
- WebSocket-based synchronization
- 400ms debounce optimization
- User presence display

### ✅ Comprehensive Tests
- 20+ unit and integration tests
- WebSocket communication tests
- Concurrency and LWW strategy tests
- Automated test reports

### ✅ Deployment Ready
- Docker support (Dockerfile + docker-compose)
- Environment setup scripts
- One-click test and run scripts
- Production-ready structure

### ✅ Documentation
- Detailed README
- Project overview
- Test report template
- API documentation

---

## 🐳 Docker Alternative

If you prefer Docker:

**Windows:**
```powershell
.\run_docker.ps1
```

**Linux/macOS:**
```bash
chmod +x run_docker.sh
./run_docker.sh
```

Then open: **http://localhost:8000**

---

## 📁 File Overview

```
CollabDocs/
├── app/main.py              # Backend (FastAPI + WebSocket)
├── static/index.html        # Frontend (HTML + JavaScript)
├── tests/test_collabdocs.py # Test suite
├── requirements.txt         # Dependencies
├── Dockerfile              # Container definition
├── setup.ps1/.sh           # Setup script
├── run_server.ps1/.sh      # Start server
├── run_test.ps1/.sh        # Run tests
└── README.md               # Full documentation
```

---

## 🎯 Features Checklist

- ✅ Real-time collaboration (multiple users)
- ✅ Last Write Wins conflict resolution
- ✅ User presence tracking
- ✅ 400ms debounce optimization
- ✅ WebSocket communication
- ✅ Comprehensive test suite
- ✅ Docker support
- ✅ Automated test reports

---

## 🆘 Need Help?

1. **Tests failing?** → Check `test_reports/` directory
2. **Server won't start?** → Check if port 8000 is available
3. **Connection issues?** → Check browser console for errors
4. **More details?** → See `README.md` for full documentation

---

**That's it! You're ready to collaborate! 🎉**
