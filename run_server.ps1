# CollabDocs Server Startup Script for Windows
# Starts the FastAPI server with uvicorn

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "CollabDocs Server" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment is activated
if (-not $env:VIRTUAL_ENV) {
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    & ".\venv\Scripts\Activate.ps1"
}

# Set environment variables
$env:PYTHONUNBUFFERED = "1"

# Server configuration
$host = if ($env:HOST) { $env:HOST } else { "0.0.0.0" }
$port = if ($env:PORT) { $env:PORT } else { "8000" }
$reload = if ($env:RELOAD) { $env:RELOAD } else { "true" }

Write-Host "Starting CollabDocs server..." -ForegroundColor Green
Write-Host "Host: $host" -ForegroundColor Gray
Write-Host "Port: $port" -ForegroundColor Gray
Write-Host ""
Write-Host "Access the application at:" -ForegroundColor Yellow
Write-Host "  http://localhost:$port" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start server with auto-reload for development
if ($reload -eq "true") {
    & python -m uvicorn app.main:app --host $host --port $port --reload
} else {
    & python -m uvicorn app.main:app --host $host --port $port
}
