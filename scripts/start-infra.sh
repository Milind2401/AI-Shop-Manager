#!/usr/bin/env bash
set -euo pipefail
docker compose -f docker/docker-compose.dev.yml up -d postgres ollama qdrant
echo "Pull a local LLM: docker exec -it \$(docker compose -f docker/docker-compose.dev.yml ps -q ollama) ollama pull llama3.2"
