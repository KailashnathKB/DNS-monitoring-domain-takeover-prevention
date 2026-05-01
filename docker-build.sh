#!/bin/bash

# Build Docker image only (without running)

IMAGE_NAME="ns-checker"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🔨 Building NS Checker Docker Image"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "Please start Docker Desktop and try again."
    exit 1
fi

# Build the image
echo "Building image: ${IMAGE_NAME}:latest"
echo ""

docker build -t ${IMAGE_NAME}:latest . || {
    echo ""
    echo "❌ Failed to build Docker image"
    exit 1
}

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ✅ Docker image built successfully!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🏷️  Image: ${IMAGE_NAME}:latest"
echo ""
echo "📦 Image details:"
docker images | grep ${IMAGE_NAME}
echo ""
echo "🚀 To run the container, execute:"
echo "   ./docker-run.sh"
echo ""

