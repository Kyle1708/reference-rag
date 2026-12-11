#!/bin/bash
set -e

# Extract version from pyproject.toml
VERSION=$(awk -F'"' '/^version =/ {print $2}' reference_rag_slim/pyproject.toml)

if [ -z "$VERSION" ]; then
  echo "Error: Could not extract version from reference_rag_slim/pyproject.toml"
  exit 1
fi

echo "Building Docker images for version: $VERSION"
echo ""

# Build slim image (reference-rag-slim)
echo "Building slim image (reference-rag-slim)..."
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --tag ghcr.io/kyle1708/reference-rag-slim:latest \
  --tag ghcr.io/kyle1708/reference-rag-slim:$VERSION \
  --file docker/Dockerfile.slim \
  --push \
  .

echo "✓ Slim image built and pushed"
echo ""

# Build full image (reference-rag)
echo "Building full image (reference-rag)..."
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --tag ghcr.io/kyle1708/reference-rag:latest \
  --tag ghcr.io/kyle1708/reference-rag:$VERSION \
  --file docker/Dockerfile \
  --push \
  .

echo "✓ Full image built and pushed"
