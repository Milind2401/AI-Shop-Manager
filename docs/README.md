# Architecture

## Services

| Service     | Port  | Role                                      |
|-------------|-------|-------------------------------------------|
| frontend    | 4200  | Angular UI — text/voice prompt input      |
| backend     | 8080  | Spring Boot — auth, routing, DB writes    |
| ai-service  | 8000  | FastAPI — LLM orchestration               |
| postgres    | 5432  | Primary database                          |
| ollama      | 11434 | Local LLM                                 |
| qdrant      | 6333  | Vector DB for product matching            |

## Contracts

- `shared/schemas/prompt-interpretation.schema.json` — AI response shape
- `shared/openapi/ai-service.openapi.yaml` — Python service API

## Intent handlers (Spring Boot)

Handlers live under `backend/.../handler/` and are registered automatically via `IntentRouter`.

Add a new business area by:

1. Defining intents in `ai-service/app/intents/registry.py`
2. Adding entity schema under `ai-service/app/intents/schemas/`
3. Creating a new `*IntentHandler` in Spring Boot
