# AI Inventory Management Service

An intelligent local LLM-powered service that converts natural language commands into structured operations for shop inventory management. Designed to work seamlessly with a Spring Boot backend service.

## Features

- 🤖 **Local LLM Integration**: Uses Ollama for completely local, private inference
- 📝 **Natural Language Processing**: Understands shop operations in natural language
- 🎯 **Intent Recognition**: Automatically identifies user intent (add product, sell product, etc.)
- 📊 **Structured Output**: Returns validated JSON ready for database operations
- 🔧 **Extensible Architecture**: Easy to add new intents without modifying core logic
- ✅ **Validation**: Built-in schema validation for data quality
- 📚 **Auto Documentation**: Interactive API docs at `/docs`

## Prerequisites

- **Python 3.9+**
- **Ollama** (running locally on default port 11434)
- **Ollama Model**: Mistral, Llama 2, or similar (~7B parameters recommended)

### Install Ollama

1. Download from https://ollama.ai
2. Install and run:
   ```bash
   ollama pull mistral  # or any other model
   ollama serve
   ```
3. Ollama will be available at `http://localhost:11434`

## Installation

### 1. Clone/Setup Project

```bash
cd /path/to/ai-service
```

### 2. Create Virtual Environment

```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Unix/Mac:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment (Optional)

Create `.env` file in project root:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral
CONFIDENCE_THRESHOLD=0.6
DEBUG=True
```

## Usage

### Start the Service

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Or use Python directly:

```bash
python app/main.py
```

The service will be available at `http://localhost:8000`

### Interactive API Documentation

Visit `http://localhost:8000/docs` to explore the API with Swagger UI

### Example Requests

#### Health Check

```bash
curl http://localhost:8000/api/health
```

Response:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "ollama_connected": true,
  "available_intents": ["record_purchase", "complete_sale"]
}
```

#### List Available Intents

```bash
curl http://localhost:8000/api/intents
```

Response:
```json
{
  "count": 2,
  "intents": {
    "record_purchase": {
      "description": "Record a product purchase and add it to inventory",
      "required_fields": ["product_name", "quantity", "unit_price"],
      "optional_fields": ["supplier", "purchase_date", "expiry_date"]
    },
    "complete_sale": {
      "description": "Record a product sale and remove it from inventory",
      "required_fields": ["product_name", "quantity"],
      "optional_fields": ["unit_price", "customer", "sale_date"]
    }
  }
}
```

#### Process Natural Language Command

```bash
curl -X POST http://localhost:8000/api/process-command \
  -H "Content-Type: application/json" \
  -d '{
    "command": "Add 20 units of Maggi at 12 rupees each from ABC Traders on 2026-07-04"
  }'
```

Response:
```json
{
  "success": true,
  "intent": "record_purchase",
  "confidence": 0.98,
  "entities": {
    "product_name": "Maggi",
    "quantity": 20,
    "unit_price": 12.0,
    "supplier": "ABC Traders",
    "purchase_date": "2026-07-04"
  },
  "error": null,
  "validation_errors": null
}
```

#### Sale Command Example

```bash
curl -X POST http://localhost:8000/api/process-command \
  -H "Content-Type: application/json" \
  -d '{
    "command": "Sell 5 Maggi packets to John Retail Store at 15 rupees each today"
  }'
```

Response:
```json
{
  "success": true,
  "intent": "complete_sale",
  "confidence": 0.95,
  "entities": {
    "product_name": "Maggi",
    "quantity": 5,
    "unit_price": 15.0,
    "customer": "John Retail Store",
    "sale_date": "2026-07-05"
  },
  "error": null,
  "validation_errors": null
}
```

## API Reference

### POST /api/process-command

Process a natural language command and extract intent + entities.

**Request:**
```json
{
  "command": "Natural language command"
}
```

**Response (Success):**
```json
{
  "success": true,
  "intent": "record_purchase",
  "confidence": 0.98,
  "entities": {...},
  "error": null,
  "validation_errors": null
}
```

**Response (Failed Validation):**
```json
{
  "success": false,
  "intent": "record_purchase",
  "confidence": 0.85,
  "entities": {...},
  "error": "Entity validation failed",
  "validation_errors": {
    "unit_price": {
      "type": "value_error.number.not_gt",
      "message": "ensure this value is greater than 0"
    }
  }
}
```

### GET /api/health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "ollama_connected": true,
  "available_intents": ["record_purchase", "complete_sale"]
}
```

### GET /api/intents

List all available intents with their schemas.

**Response:**
```json
{
  "count": 2,
  "intents": {...}
}
```

## Supported Intents

### 1. record_purchase (Add to Inventory)

**Description**: Record a product purchase and add it to inventory

**Required Fields**:
- `product_name`: Name of the product
- `quantity`: Quantity (must be > 0)
- `unit_price`: Price per unit (must be > 0)

**Optional Fields**:
- `supplier`: Name of supplier
- `purchase_date`: Date in YYYY-MM-DD format
- `expiry_date`: Expiry date in YYYY-MM-DD format

**Example Natural Language**:
- "Add 20 Maggi packets at 12 rupees each"
- "Purchase 50 units of rice from XYZ Traders on 2026-07-04"
- "Record purchase: 100 kg sugar at 45 per kg, expires 2026-12-31"

### 2. complete_sale (Remove from Inventory)

**Description**: Record a product sale and remove it from inventory

**Required Fields**:
- `product_name`: Name of the product
- `quantity`: Quantity sold (must be > 0)

**Optional Fields**:
- `unit_price`: Selling price per unit (must be > 0)
- `customer`: Name of customer
- `sale_date`: Date in YYYY-MM-DD format

**Example Natural Language**:
- "Sell 5 Maggi packets"
- "Complete sale: 10 kg rice to John Retail at 50 per kg"
- "Sold 3 sugar packets to ABC Store today at 45 each"

## Adding New Intents

The system is designed to be extensible. To add a new intent:

### 1. Define Entity Schema

Create a new schema in `app/schemas/entities.py`:

```python
class YourNewIntentEntities(BaseModel):
    """Entity schema for your_new_intent"""
    field1: str = Field(..., description="Required field")
    field2: Optional[int] = Field(None, description="Optional field")
```

### 2. Create System Prompt

Add to `app/llm/prompts.py`:

```python
YOUR_NEW_INTENT_PROMPT = """You are an inventory assistant...
Respond with JSON format:
{
    "intent": "your_new_intent",
    "confidence": 0.95,
    "entities": {...}
}
"""
```

### 3. Create Intent Handler

Create `app/intents/your_new_intent.py`:

```python
from app.intents.base import BaseIntent
from app.llm.prompts import get_intent_prompt

class YourNewIntent(BaseIntent):
    intent_name = "your_new_intent"
    description = "Description of your intent"
    
    def get_system_prompt(self) -> str:
        return get_intent_prompt("your_new_intent")
    
    def extract_entities(self, response: Dict[str, Any]) -> Dict[str, Any]:
        entities = response.get("entities", {})
        return {
            "field1": entities.get("field1"),
            "field2": entities.get("field2"),
        }
```

### 4. Register Intent

Update `app/intents/registry.py`:

```python
from app.intents.your_new_intent import YourNewIntent

def initialize_intents():
    IntentRegistry.register(RecordPurchaseIntent())
    IntentRegistry.register(CompleteSaleIntent())
    IntentRegistry.register(YourNewIntent())  # Add this
```

### 5. Update Schema Validator

Update the mapping in `app/validators/schema_validator.py`:

```python
ENTITY_SCHEMAS = {
    "record_purchase": RecordPurchaseEntities,
    "complete_sale": CompleteSaleEntities,
    "your_new_intent": YourNewIntentEntities,  # Add this
}
```

## Testing

### Run Unit Tests

```bash
pytest tests/test_validators.py -v
```

### Run API Tests

```bash
pytest tests/test_api.py -v
```

### Run All Tests

```bash
pytest tests/ -v
```

**Note**: Some tests marked with `@pytest.mark.skip` require Ollama running. Unskip them for full testing.

## Architecture

```
app/
├── main.py              # FastAPI application entry point
├── config.py            # Configuration settings
├── intents/
│   ├── base.py         # Base intent class
│   ├── record_purchase.py
│   ├── complete_sale.py
│   └── registry.py     # Intent registry
├── schemas/
│   ├── base.py         # API response schemas
│   └── entities.py     # Entity schemas per intent
├── validators/
│   └── schema_validator.py  # JSON schema validation
├── llm/
│   ├── ollama_client.py    # Ollama integration
│   └── prompts.py          # System prompts
└── api/
    └── routes.py       # API endpoints
```

## Troubleshooting

### Ollama Connection Failed

**Error**: `Ollama connection failed`

**Solution**:
1. Ensure Ollama is running: `ollama serve`
2. Check URL in .env or code (default: `http://localhost:11434`)
3. Test connection: `curl http://localhost:11434/api/tags`

### Low Confidence Scores

**Issue**: Intent recognition confidence is too low

**Solutions**:
1. Improve prompts in `app/llm/prompts.py`
2. Lower confidence threshold in `.env` (default: 0.6)
3. Use a more capable model (e.g., Mistral 7B instead of Llama 2 7B)

### Model Not Found

**Error**: `Model 'mistral' not found`

**Solution**:
1. Pull the model: `ollama pull mistral`
2. List available models: `ollama list`
3. Update OLLAMA_MODEL in `.env`

### Validation Errors

Check the `validation_errors` field in the response. It contains specific field errors and reasons.

## Performance Considerations

- **Model Size**: Smaller models (7B) are faster but less accurate. Larger models (13B+) are slower but more accurate.
- **Confidence Threshold**: Lower threshold = more results but more false positives
- **Timeout**: Default is 30 seconds for Ollama requests

## Integration with Spring Boot

The service returns JSON in this format for your Spring Boot backend:

```json
{
  "success": true,
  "intent": "record_purchase",
  "confidence": 0.98,
  "entities": {
    "product_name": "Maggi",
    "quantity": 20,
    "unit_price": 12.0,
    "supplier": "ABC Traders",
    "purchase_date": "2026-07-04"
  },
  "error": null,
  "validation_errors": null
}
```

Your Spring Boot service can:
1. Check `success` flag
2. Use `intent` to determine which database operation to perform
3. Use `entities` as parameters for the database update
4. Log `error` or `validation_errors` for debugging

## License

MIT

## Support

For issues, questions, or feature requests, please open an issue or contact the development team.
