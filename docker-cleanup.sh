#!/bin/bash

# Clean up Docker containers and optionally images for NS Checker

IMAGE_NAME="ns-checker"
CONTAINER_NAME="ns-checker-app"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🧹 NS Checker - Docker Cleanup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "Please start Docker Desktop and try again."
    exit 1
fi

# Stop and remove container if it exists
if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo "🛑 Stopping container: ${CONTAINER_NAME}"
    docker stop ${CONTAINER_NAME} > /dev/null 2>&1
    echo "✓ Container stopped"

    echo "🗑️  Removing container: ${CONTAINER_NAME}"
    docker rm ${CONTAINER_NAME} > /dev/null 2>&1
    echo "✓ Container removed"
else
    echo "ℹ️  No running container found"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Do you want to remove the Docker image?"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "⚠️  This will require rebuilding the image next time"
echo ""
read -p "Remove image '${IMAGE_NAME}:latest'? (y/N): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    if docker images --format '{{.Repository}}:{{.Tag}}' | grep -q "^${IMAGE_NAME}:latest$"; then
        echo "🗑️  Removing Docker image: ${IMAGE_NAME}:latest"
        docker rmi ${IMAGE_NAME}:latest
        echo "✓ Image removed"
    else
        echo "ℹ️  Image not found"
    fi
else
    echo "ℹ️  Keeping Docker image"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ✅ Cleanup complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

