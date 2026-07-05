# AI Shop Manager

Monorepo for a local shop automation platform: **Angular** frontend, **Spring Boot** backend, and **Python AI** orchestration service (local LLM + vector DB).

## Structure

```
ai-shop-manager/
├── backend/                 # Spring Boot — API, auth, PostgreSQL, intent routing
│   └── src/main/java/com/aishopmanager/
│       ├── controller/      # POST /api/prompt
│       ├── client/          # calls Python AI service
│       ├── service/prompt/  # PromptService, IntentRouter
│       ├── handler/         # INVENTORY.*, SALES.*, *.QUERY handlers
│       ├── domain/          # JPA entities
│       ├── dto/             # request/response contracts
│       └── repository/
├── frontend/                # Angular SPA
│   └── src/app/
│       ├── core/            # PromptService, models
│       ├── features/prompt/ # NL input, result, confirm UI
│       └── shared/
├── ai-service/              # Python FastAPI — intent + entity extraction
│   └── app/
│       ├── api/routes/      # POST /v1/prompt/interpret
│       ├── orchestrators/
│       ├── llm/             # Ollama client
│       └── vector/          # Qdrant / embeddings
├── shared/                  # JSON schemas & OpenAPI contracts
├── docker/                  # Postgres, Ollama, Qdrant, services
├── scripts/                 # Local dev helpers
└── docs/
```

## Request flow

```
User prompt → Angular → POST /api/prompt → Spring Boot
  → POST /v1/prompt/interpret (Python + local LLM)
  → intent + entities → IntentRouter → handler → PostgreSQL
```

## Quick start

### Infrastructure (Postgres, Ollama, Qdrant)
```powershell
.\scripts\start-infra.ps1
```

### AI service (Python)
```bash
cd ai-service
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

### Backend
```bash
cd backend
./mvnw spring-boot:run
```

### Frontend (development)
```bash
cd frontend
npm install
npm start
```

Copy `.env.example` to `.env` and adjust URLs as needed.

## API entry points

| Layer    | Endpoint                    | Purpose                          |
|----------|-----------------------------|----------------------------------|
| Angular  | `POST /api/prompt`          | Submit any shop command          |
| Python   | `POST /v1/prompt/interpret` | Classify intent, extract fields  |

Inventory, sales, and queries are handled by **intent** (`INVENTORY.ADD`, `SALES.RECORD`, etc.), not separate URLs.
