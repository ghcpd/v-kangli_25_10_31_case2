#!/bin/bash

# CollabDocs Docker Startup Script
# Builds and runs the application using Docker Compose

set -e

echo "======================================"
echo "CollabDocs Docker Deployment"
echo "======================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed."
    echo "Please install Docker from https://www.docker.com/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed."
    echo "Please install Docker Compose."
    exit 1
fi

echo "Building Docker image..."
docker-compose build

echo ""
echo "Starting CollabDocs container..."
docker-compose up -d

echo ""
echo "======================================"
echo "✓ CollabDocs is now running!"
echo "======================================"
echo ""
echo "Access the application at:"
echo "  http://localhost:8000"
echo ""
echo "To view logs, run:"
echo "  docker-compose logs -f"
echo ""
echo "To stop the server, run:"
echo "  docker-compose down"
echo ""
