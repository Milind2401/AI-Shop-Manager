# AI Inventory Management Service - Complete Architecture & Flow Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [End-to-End Request Flow](#end-to-end-request-flow)
3. [Architecture Diagram](#architecture-diagram)
4. [Component Breakdown](#component-breakdown)
5. [File-by-File Explanation](#file-by-file-explanation)
6. [Data Flow](#data-flow)
7. [Error Handling](#error-handling)
8. [Integration Points](#integration-points)

---

## System Overview

### What is This Service?

The **AI Inventory Management Service** is a FastAPI-based microservice that:
- Accepts **natural language commands** from users
- Uses a **local LLM (Ollama)** to understand user intent
- Extracts **structured data** from the command
- **Validates** the data against predefined schemas
- Returns **JSON responses** that your Spring Boot backend can use to update the database

### Key Characteristics
- **100% Local Processing**: No external API calls, all inference happens on your machine
- **Intent-Based**: Recognizes what the user wants to do (add product, sell product, check info, etc.)
- **Extensible**: Easy to add new intents without modifying core code
- **Type-Safe**: Uses Pydantic for schema validation
- **REST API**: Simple HTTP endpoints for integration

---

## End-to-End Request Flow

### Complete Scenario: Adding a Product

```
User Input (Natural Language)
        ↓
"Add 20 units of Maggi at 12 rupees each from ABC Traders"
        ↓
HTTP POST /api/process-command
        ↓
FastAPI Receives Request
        ↓
Process Command Handler (app/api/routes.py)
        ↓
Try Each Registered Intent:
  ├─ record_purchase.process() → Confidence: 0.98 ✓
  ├─ complete_sale.process() → Confidence: 0.15
  └─ check_product_info.process() → Confidence: 0.12
        ↓
Select Best Match (record_purchase - 0.98)
        ↓
Validate Entities Against Schema
  - product_name: "Maggi" ✓
  - quantity: 20 ✓
  - unit_price: 12 ✓
  - supplier: "ABC Traders" ✓
        ↓
All Valid ✓
        ↓
Return Success Response:
{
  "success": true,
  "intent": "record_purchase",
  "confidence": 0.98,
  "entities": {...},
  "error": null,
  "validation_errors": null
}
        ↓
Spring Boot Backend Receives Response
        ↓
Extracts entities and updates database
```

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CLIENT (Spring Boot)                             │
│                                                                           │
│  Sends: "Add 20 Maggi at 12 rupees"                                     │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │
                               │ HTTP POST
                               │ /api/process-command
                               │
┌──────────────────────────────▼──────────────────────────────────────────┐
│                    FASTAPI APPLICATION (Port 8000)                       │
│                                                                           │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ API Routes Layer (app/api/routes.py)                            │   │
│  │  - POST /api/process-command                                    │   │
│  │  - GET /api/health                                              │   │
│  │  - GET /api/intents                                             │   │
│  │  - GET /                                                        │   │
│  └────────────────────┬─────────────────────────────────────────────┘   │
│                       │                                                   │
│  ┌────────────────────▼─────────────────────────────────────────────┐   │
│  │ Intent Registry (app/intents/registry.py)                       │   │
│  │                                                                  │   │
│  │  Registered Intents:                                            │   │
│  │  ├─ record_purchase                                             │   │
│  │  ├─ complete_sale                                               │   │
│  │  └─ check_product_info (extensible)                             │   │
│  └────────────────────┬─────────────────────────────────────────────┘   │
│                       │                                                   │
│  ┌────────────────────▼─────────────────────────────────────────────┐   │
│  │ Intent Processing Loop                                          │   │
│  │                                                                  │   │
│  │  For each registered intent:                                    │   │
│  │    1. Call intent.process(user_input)                           │   │
│  │    2. Get confidence score                                      │   │
│  │    3. Track best match                                          │   │
│  │    4. Compare with threshold (0.6)                              │   │
│  └────────────────────┬─────────────────────────────────────────────┘   │
│                       │                                                   │
│  ┌────────────────────▼─────────────────────────────────────────────┐   │
│  │ Each Intent Handler (app/intents/*.py)                          │   │
│  │                                                                  │   │
│  │  1. Get System Prompt                                           │   │
│  │  2. Send to Ollama Client                                       │   │
│  │  3. Parse JSON Response                                         │   │
│  │  4. Extract Entities                                            │   │
│  │  5. Validate Against Schema                                     │   │
│  │  6. Return Result                                               │   │
│  └────────────────────┬─────────────────────────────────────────────┘   │
│                       │                                                   │
│  ┌────────────────────▼─────────────────────────────────────────────┐   │
│  │ Ollama Client (app/llm/ollama_client.py)                        │   │
│  │                                                                  │   │
│  │  - Connect to Ollama Server (localhost:11434)                   │   │
│  │  - Send prompt + user input                                     │   │
│  │  - Receive LLM response                                         │   │
│  │  - Extract JSON from response text                              │   │
│  │  - Handle timeouts & errors                                     │   │
│  └────────────────────┬─────────────────────────────────────────────┘   │
│                       │                                                   │
└───────────────────────┼───────────────────────────────────────────────────┘
                        │
                        │ HTTP /api/generate
                        │
┌───────────────────────▼───────────────────────────────────────────────────┐
│                    OLLAMA SERVER (Port 11434)                              │
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────┐    │
│  │ LLM Model (Mistral / Llama 2 / etc.)                             │    │
│  │                                                                  │    │
│  │ System Prompt: "You are an inventory assistant..."              │    │
│  │ User Prompt: "Add 20 Maggi at 12 rupees"                        │    │
│  │                                                                  │    │
│  │ Output: JSON with intent, confidence, entities                  │    │
│  └──────────────────────────────────────────────────────────────────┘    │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
```

---

## Component Breakdown

### 1. **FastAPI Application Core**
- **Entry Point**: `app/main.py`
- **Purpose**: Initialize FastAPI app, set up middleware, include routes
- **Responsibilities**:
  - CORS middleware configuration
  - Startup/shutdown event handlers
  - Auto documentation generation

### 2. **API Routes**
- **File**: `app/api/routes.py`
- **Purpose**: Define all HTTP endpoints
- **Endpoints**:
  - `POST /api/process-command` → Main command processor
  - `GET /api/health` → Health check
  - `GET /api/intents` → List available intents
  - `GET /` → Service info

### 3. **Intent System**
- **Registry**: `app/intents/registry.py`
  - Manages all intent handlers
  - Factory pattern for discovering intents
  - Initialization of default intents

- **Base Class**: `app/intents/base.py`
  - Abstract base for all intents
  - Defines process() method signature
  - Handles LLM communication pipeline

- **Individual Intents**:
  - `app/intents/record_purchase.py` → Add product intent
  - `app/intents/complete_sale.py` → Sell product intent
  - `app/intents/check_product_info.py` → Check info intent (template)

### 4. **LLM Integration**
- **Ollama Client**: `app/llm/ollama_client.py`
  - HTTP communication with Ollama
  - JSON extraction from responses
  - Error handling & retries
  - Connection health checks

- **System Prompts**: `app/llm/prompts.py`
  - Prompt templates for each intent
  - Instructions for LLM behavior
  - JSON format specifications

### 5. **Schema & Validation**
- **Base Schemas**: `app/schemas/base.py`
  - IntentType enum
  - API response models
  - Error response models

- **Entity Schemas**: `app/schemas/entities.py`
  - Pydantic models for each intent
  - Field definitions & constraints
  - Example values for documentation

- **Schema Validator**: `app/validators/schema_validator.py`
  - Validates extracted entities
  - Confidence score validation
  - Required/optional field checking
  - Detailed error reporting

### 6. **Configuration**
- **File**: `app/config.py`
- **Purpose**: Load environment variables
- **Manages**:
  - Ollama URL & model name
  - Confidence threshold
  - Debug mode
  - API version

---

## File-by-File Explanation

### Project Structure
```
ai-service/
├── app/
│   ├── main.py                 # FastAPI initialization
│   ├── config.py               # Configuration loader
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py           # HTTP endpoints
│   ├── intents/
│   │   ├── __init__.py
│   │   ├── base.py             # Abstract base class
│   │   ├── record_purchase.py  # Add product intent
│   │   ├── complete_sale.py    # Sell product intent
│   │   └── registry.py         # Intent discovery
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── base.py             # Response models
│   │   └── entities.py         # Entity models
│   ├── validators/
│   │   ├── __init__.py
│   │   └── schema_validator.py # Validation logic
│   └── llm/
│       ├── __init__.py
│       ├── ollama_client.py    # LLM communication
│       └── prompts.py          # System prompts
├── tests/
│   ├── test_validators.py      # Validation tests
│   └── test_api.py             # API endpoint tests
├── requirements.txt            # Python dependencies
├── README.md                   # Setup & usage guide
├── ARCHITECTURE.md             # This file
├── Dockerfile                  # Container configuration
├── docker-compose.yml          # Local dev environment
├── .env.example                # Environment template
└── start.bat / start.sh        # Startup scripts
```

### Core Files Detailed

#### **app/main.py**
```python
# What it does:
# 1. Creates FastAPI application instance
# 2. Adds CORS middleware (allows all origins)
# 3. Includes API routes
# 4. Defines startup/shutdown events
# 5. Logs initialized intents

# Key functions:
- startup_event()    # Runs on server start
- shutdown_event()   # Runs on server stop
```

#### **app/config.py**
```python
# What it does:
# Loads configuration from environment variables
# Provides default values if not set
# Makes settings accessible throughout app

# Key settings:
- ollama_base_url      # Where Ollama runs (default: http://localhost:11434)
- ollama_model         # Which model to use (default: mistral)
- confidence_threshold # Min confidence for accepting intents (default: 0.6)
- app_version          # API version (default: 0.1.0)
```

#### **app/api/routes.py**
```python
# What it does:
# Defines all REST API endpoints
# Processes incoming commands
# Routes to appropriate intent handlers

# Main endpoint flow:
POST /api/process-command
  ├─ Validate request
  ├─ Get all registered intents
  ├─ Process user input with each intent
  ├─ Select best match (highest confidence)
  ├─ Check confidence >= threshold
  ├─ Return success or failure response
  └─ Include validation errors if any
```

#### **app/intents/base.py**
```python
# What it does:
# Provides abstract base class for all intents
# Defines standard processing pipeline

# BaseIntent class:
class BaseIntent(ABC):
    def process(user_input: str) -> Dict:
        1. Get system prompt
        2. Call Ollama
        3. Parse JSON response
        4. Extract entities
        5. Validate against schema
        6. Return result with confidence
```

#### **app/intents/record_purchase.py**
```python
# What it does:
# Handles "add product to inventory" requests

# Process flow:
1. System prompt tells LLM to look for purchase-related terms
2. User says: "Add 20 Maggi at 12 rupees from ABC Traders"
3. LLM extracts:
   - product_name: "Maggi"
   - quantity: 20
   - unit_price: 12
   - supplier: "ABC Traders"
4. Validates each field is correct type and value
5. Returns validated JSON
```

#### **app/intents/registry.py**
```python
# What it does:
# Manages intent registration and discovery
# Implements factory pattern

# Registry operations:
- register(intent)        # Add new intent
- get(intent_name)        # Retrieve by name
- get_all()               # Get all intents
- get_intent_names()      # Get list of names
- is_registered()         # Check existence
```

#### **app/llm/ollama_client.py**
```python
# What it does:
# Communicates with Ollama LLM server
# Sends prompts and receives responses
# Handles errors and timeouts

# Main methods:
- is_available()              # Check Ollama connectivity
- generate(prompt, system)    # Send prompt, get response
- extract_json_from_response()# Parse JSON from text
```

#### **app/llm/prompts.py**
```python
# What it does:
# Contains system prompts for each intent
# Guides LLM behavior

# Each prompt specifies:
- What intent to recognize
- JSON format to return
- Rules for extraction
- Confidence scoring logic

# Example:
RECORD_PURCHASE_PROMPT = """
You are an inventory assistant.
If user wants to ADD/RECORD a purchase, respond with JSON:
{
    "intent": "record_purchase",
    "confidence": 0.95,
    "entities": {...}
}
"""
```

#### **app/schemas/base.py**
```python
# What it does:
# Defines API response and error models
# Uses Pydantic for validation

# Models:
- IntentType       # Enum of valid intents
- IntentResponse   # Success response format
- ErrorResponse    # Error response format
- HealthResponse   # Health check response
```

#### **app/schemas/entities.py**
```python
# What it does:
# Defines entity schemas for each intent
# Specifies required vs optional fields
# Adds validation constraints

# RecordPurchaseEntities:
- product_name (required, str)
- quantity (required, int > 0)
- unit_price (required, float > 0)
- supplier (optional, str)
- purchase_date (optional, date)
- expiry_date (optional, date)
```

#### **app/validators/schema_validator.py**
```python
# What it does:
# Validates extracted entities
# Checks required fields are present
# Validates field types and constraints

# Main methods:
- validate(intent, entities)      # Validate entity dict
- get_schema(intent)              # Get Pydantic model
- get_required_fields(intent)     # List required fields
- validate_confidence(score)      # Validate confidence
```

---

## Data Flow

### Request Data Flow (Step-by-Step)

```
1. CLIENT → SERVICE
   Input:  {"command": "Add 20 Maggi at 12 rupees each"}
   
2. SERVICE: Parse Request
   Extract:  command = "Add 20 Maggi at 12 rupees each"
   Validate: command not empty ✓
   
3. SERVICE: Intent Processing
   For each registered intent:
     - Call: intent.process(command)
     - Get:  {intent, confidence, entities, error}
     - Compare confidence with best match
   
4. INTENT: Get System Prompt
   From:  app/llm/prompts.py
   Get:   RECORD_PURCHASE_PROMPT
   
5. INTENT: Send to Ollama
   Request: POST http://localhost:11434/api/generate
   Payload: {
     "model": "mistral",
     "prompt": "[System Prompt]\n[User Input]",
     "stream": false
   }
   
6. OLLAMA: Process
   LLM Model receives:
     - System: "Recognize purchase intent..."
     - User: "Add 20 Maggi at 12 rupees each"
   LLM generates:
     JSON: {intent, confidence, entities}
   
7. INTENT: Parse Response
   Extract JSON from response text
   Parse into Python dict:
   {
     "intent": "record_purchase",
     "confidence": 0.98,
     "entities": {
       "product_name": "Maggi",
       "quantity": 20,
       "unit_price": 12.0
     }
   }
   
8. INTENT: Extract & Validate
   Call: extract_entities(json_response)
   Result:
   {
     "product_name": "Maggi",
     "quantity": 20,
     "unit_price": 12.0
   }
   
   Call: schema_validator.validate("record_purchase", entities)
   Check:
     - product_name is string ✓
     - quantity is int > 0 ✓
     - unit_price is float > 0 ✓
   Result: (True, None)
   
9. SERVICE: Select Best Intent
   Best: record_purchase (0.98) > threshold (0.6) ✓
   
10. SERVICE: Return Response
    {
      "success": true,
      "intent": "record_purchase",
      "confidence": 0.98,
      "entities": {
        "product_name": "Maggi",
        "quantity": 20,
        "unit_price": 12.0
      },
      "error": null,
      "validation_errors": null
    }
    
11. CLIENT → DATABASE
    Spring Boot receives response
    Extracts entities
    Executes INSERT query
    Updates inventory database
```

---

## Error Handling

### Scenario 1: Unknown Intent
```
User Input: "Tell me a joke about products"

Process:
  - record_purchase confidence: 0.05 (below 0.6)
  - complete_sale confidence: 0.04 (below 0.6)
  - check_product_info confidence: 0.03 (below 0.6)
  - No intent >= threshold

Response:
{
  "success": false,
  "intent": null,
  "confidence": null,
  "entities": null,
  "error": "Could not determine intent. Minimum confidence threshold is 0.6",
  "validation_errors": null
}
```

### Scenario 2: Missing Required Field
```
User Input: "Add Maggi for 12 rupees"
(quantity is missing)

Process:
  - LLM extracts: {product_name: "Maggi", unit_price: 12}
  - Validation error: quantity field required
  
Response:
{
  "success": false,
  "intent": "record_purchase",
  "confidence": 0.75,
  "entities": {"product_name": "Maggi", "unit_price": 12},
  "error": "Entity validation failed",
  "validation_errors": {
    "quantity": {
      "type": "value_error.missing",
      "message": "field required"
    }
  }
}
```

### Scenario 3: Invalid Field Value
```
User Input: "Add -5 Maggi at 12 rupees"
(negative quantity)

Process:
  - LLM extracts: {product_name: "Maggi", quantity: -5, unit_price: 12}
  - Validation error: quantity must be > 0
  
Response:
{
  "success": false,
  "intent": "record_purchase",
  "confidence": 0.92,
  "entities": {...},
  "error": "Entity validation failed",
  "validation_errors": {
    "quantity": {
      "type": "value_error.number.not_gt",
      "message": "ensure this value is greater than 0"
    }
  }
}
```

### Scenario 4: Ollama Connection Failed
```
Process:
  - Ollama server not running
  - Connection timeout after 30 seconds
  
Response:
{
  "success": false,
  "intent": "record_purchase",
  "confidence": 0.0,
  "entities": {},
  "error": "Request timeout",
  "validation_errors": null
}
```

---

## Integration Points

### 1. Spring Boot Backend Integration

**What Spring Boot Will Receive:**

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
    "purchase_date": "2026-07-05"
  },
  "error": null,
  "validation_errors": null
}
```

**What Spring Boot Should Do:**

```java
@PostMapping("/process-intent")
public ResponseEntity<InventoryResponse> processIntent(
    @RequestBody IntentResponse response) {
    
    if (!response.isSuccess()) {
        // Log error
        return error(response.getError());
    }
    
    String intent = response.getIntent();
    Map<String, Object> entities = response.getEntities();
    
    switch(intent) {
        case "record_purchase":
            return recordPurchase(entities);
        case "complete_sale":
            return completeSale(entities);
        case "check_product_info":
            return checkProductInfo(entities);
        default:
            return error("Unknown intent");
    }
}

private ResponseEntity recordPurchase(Map entities) {
    String productName = (String) entities.get("product_name");
    Integer quantity = (Integer) entities.get("quantity");
    Double unitPrice = (Double) entities.get("unit_price");
    
    // Update database
    inventoryService.addProduct(productName, quantity, unitPrice);
    
    return ok(new InventoryResponse("Product added successfully"));
}
```

### 2. Network Communication

```
Spring Boot (Port 8080)
        ↕ HTTP
AI Service (Port 8000)
        ↕ HTTP
Ollama (Port 11434)
```

### 3. Configuration Integration

**Spring Boot application.properties:**
```properties
ai-service.url=http://localhost:8000
ai-service.timeout=60000
ai-service.retry-attempts=3
```

### 4. Database Schema

**What Gets Stored After AI Processing:**

```sql
-- Product Purchase
INSERT INTO inventory_transactions (
    transaction_type,
    product_name,
    quantity,
    unit_price,
    supplier,
    purchase_date,
    ai_confidence,
    created_at
) VALUES (
    'PURCHASE',
    'Maggi',
    20,
    12.0,
    'ABC Traders',
    '2026-07-05',
    0.98,
    NOW()
);

-- Product Update
UPDATE inventory_stock SET
    stock = stock + 20
WHERE product_name = 'Maggi';
```

---

## Processing Pipeline Summary

### Quick Reference

```
Natural Language Input
        ↓
FastAPI Receives Request
        ↓
Extract command from JSON
        ↓
Validate command not empty
        ↓
Get all registered intents from registry
        ↓
For each intent (parallel scoring):
  ├─ Create intent handler instance
  ├─ Get system prompt for this intent
  ├─ Send prompt + command to Ollama
  ├─ Parse LLM response as JSON
  ├─ Extract entities from JSON
  ├─ Validate entities against schema
  └─ Return score + result
        ↓
Compare all scores
        ↓
Select intent with highest confidence
        ↓
Check confidence >= threshold (0.6)
        ↓
IF valid:
  Return success with entities
ELSE IF too low:
  Return error "Could not determine intent"
ELSE IF validation failed:
  Return error with field-level problems
        ↓
JSON Response sent to client
        ↓
Spring Boot processes response
        ↓
Updates database accordingly
```

---

## Extending the System

### Adding New Intent Checklist

- [ ] Create entity schema in `app/schemas/entities.py`
- [ ] Add system prompt in `app/llm/prompts.py`
- [ ] Create intent handler in `app/intents/new_intent.py`
- [ ] Import in `app/intents/registry.py`
- [ ] Register in `initialize_intents()`
- [ ] Update `ENTITY_SCHEMAS` in validator
- [ ] Update `IntentType` enum (optional)
- [ ] Test via `/api/process-command`
- [ ] Add unit tests in `tests/test_intents.py`
- [ ] Update documentation

That's it! No changes needed to routes, middleware, or core logic.

---

## Performance Considerations

### Latency Breakdown

```
Request to Response Time:

FastAPI parsing:           ~1ms
Intent lookup:             ~1ms
Ollama communication:      ~1000-3000ms (LLM inference)
Entity extraction:         ~1ms
Schema validation:         ~1ms
Response formatting:       ~1ms
                           ─────────────────
Total:                     ~1000-3000ms (typically 1-3 seconds)
```

### Optimization Tips

1. **Model Selection**: Smaller models (7B) are faster, larger (13B+) more accurate
2. **Confidence Threshold**: Lowering increases false positives but reduces rejections
3. **Cache**: LLM models are cached in memory after first load
4. **Parallel Processing**: Can handle multiple requests concurrently

---

## Troubleshooting Guide

### Issue: Low Confidence Scores

**Solution:**
- Improve system prompts in `app/llm/prompts.py`
- Use a better LLM model (Mistral 7B > Llama 2 7B)
- Provide more context in prompts
- Lower threshold in `.env` (with caution)

### Issue: Validation Errors

**Check:**
- Entity field types in schemas
- Field value constraints (> 0, string length, etc.)
- Date formats (must be YYYY-MM-DD)

### Issue: Ollama Connection Failed

**Check:**
- Is Ollama running? `ollama serve`
- Is model pulled? `ollama pull mistral`
- Port 11434 open and accessible
- Firewall not blocking connections

### Issue: Service Not Starting

**Check:**
- Dependencies installed: `pip install -r requirements.txt`
- Python 3.9+
- No port conflicts (8000, 11434)
- Check logs for specific errors

---

## Summary

This AI service creates a complete bridge between **natural language** and **structured database operations**:

1. **User speaks naturally** → AI understands intent
2. **AI extracts data** → Structured and validated
3. **Backend processes** → Updates database
4. **Cycle repeats** → Completely extensible

The modular design means you can add new intents without touching the core logic, making this system future-proof and maintainable.
