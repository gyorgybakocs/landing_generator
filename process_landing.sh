#!/usr/bin/env bash
set -euo pipefail

CONTAINER_NAME="${LANDING_CONTAINER:-landing-builder}"

docker exec "${CONTAINER_NAME}" python3 /app/src/landing_consumer.py "$@"

