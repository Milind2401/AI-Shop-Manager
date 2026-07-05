# Local development helpers

Write-Host "Starting infrastructure (Postgres, Ollama, Qdrant)..."
docker compose -f docker/docker-compose.dev.yml up -d postgres ollama qdrant

Write-Host "Pull a local LLM model (first run only):"
Write-Host "  docker exec -it <ollama-container> ollama pull llama3.2"
