# CollabDocs Docker Startup Script for Windows
# Builds and runs the application using Docker Compose

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "CollabDocs Docker Deployment" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
try {
    docker --version | Out-Null
} catch {
    Write-Host "Error: Docker is not installed." -ForegroundColor Red
    Write-Host "Please install Docker from https://www.docker.com/" -ForegroundColor Yellow
    exit 1
}

# Check if Docker Compose is installed
try {
    docker-compose --version | Out-Null
} catch {
    Write-Host "Error: Docker Compose is not installed." -ForegroundColor Red
    Write-Host "Please install Docker Compose." -ForegroundColor Yellow
    exit 1
}

Write-Host "Building Docker image..." -ForegroundColor Yellow
docker-compose build

Write-Host ""
Write-Host "Starting CollabDocs container..." -ForegroundColor Yellow
docker-compose up -d

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "✓ CollabDocs is now running!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Access the application at:" -ForegroundColor Yellow
Write-Host "  http://localhost:8000" -ForegroundColor White
Write-Host ""
Write-Host "To view logs, run:" -ForegroundColor Yellow
Write-Host "  docker-compose logs -f" -ForegroundColor White
Write-Host ""
Write-Host "To stop the server, run:" -ForegroundColor Yellow
Write-Host "  docker-compose down" -ForegroundColor White
Write-Host ""
