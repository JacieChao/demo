#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PLATFORMS="linux/amd64,linux/arm64"
REGISTRY="docker.io/wangx"
SERVER_IMAGE="relink-demo-server:v0.2.0"
CLIENT_IMAGE="relink-demo-client:v0.2.0"

# 确保 buildx builder 存在
if ! docker buildx inspect multiarch-builder &>/dev/null; then
  docker buildx create --name multiarch-builder --driver docker-container --bootstrap --use
else
  docker buildx use multiarch-builder
fi

uv lock

docker buildx build \
  --builder multiarch-builder \
  --platform "$PLATFORMS" \
  -f docker/Dockerfile.server \
  -t "${REGISTRY}/${SERVER_IMAGE}" \
  --push \
  .

docker buildx build \
  --builder multiarch-builder \
  --platform "$PLATFORMS" \
  -f docker/Dockerfile.client \
  -t "${REGISTRY}/${CLIENT_IMAGE}" \
  --push \
  .

echo "Multi-arch images built and pushed:"
echo "  ${REGISTRY}/${SERVER_IMAGE} (${PLATFORMS})"
echo "  ${REGISTRY}/${CLIENT_IMAGE} (${PLATFORMS})"
