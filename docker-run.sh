#!/bin/bash

# NS Checker - Docker Run Script
# This script builds and runs the NS Checker in a Docker container
# When you exit (Ctrl+C), it automatically removes the container

set -e

# Configuration
IMAGE_NAME="ns-checker"
CONTAINER_NAME="ns-checker-app"
PORT="5000"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🐳 NS Checker - Docker Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "Please start Docker Desktop and try again."
    exit 1
fi

# Check if container is already running
if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo "⚠️  Container '${CONTAINER_NAME}' already exists."
    echo "Removing old container..."
    docker rm -f ${CONTAINER_NAME} > /dev/null 2>&1
    echo "✓ Old container removed"
    echo ""
fi

# Build Docker image
echo "🔨 Building Docker image..."
docker build -t ${IMAGE_NAME}:latest . || {
    echo "❌ Failed to build Docker image"
    exit 1
}
echo "✓ Docker image built successfully"
echo ""

# Run the container
echo "🚀 Starting NS Checker container..."
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "   NS Checker is running! ✨"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🌐 Open your browser and go to:"
echo "   👉 http://localhost:${PORT}"
echo ""
echo "📝 Container name: ${CONTAINER_NAME}"
echo "🏷️  Image name: ${IMAGE_NAME}:latest"
echo ""
echo "⚠️  Press Ctrl+C to stop and remove the container"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Trap to handle cleanup on exit
cleanup() {
    echo ""
    echo ""
    echo "🛑 Stopping container..."
    docker stop ${CONTAINER_NAME} > /dev/null 2>&1
    echo "✓ Container stopped"

    echo "🗑️  Removing container..."
    docker rm ${CONTAINER_NAME} > /dev/null 2>&1
    echo "✓ Container removed"

    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  👋 NS Checker stopped and cleaned up!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "💡 The Docker image is still available."
    echo "   Run this script again to start a new container."
    echo ""
    exit 0
}

# Set trap to catch Ctrl+C and other exit signals
trap cleanup INT TERM EXIT

# Run the container with automatic removal flag
docker run --rm \
    --name ${CONTAINER_NAME} \
    -p ${PORT}:5000 \
    ${IMAGE_NAME}:latest

# This line should not be reached due to trap, but just in case
wait

