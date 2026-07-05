from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class IntentType(str, Enum):
    """Predefined intent types"""
    RECORD_PURCHASE = "record_purchase"
    COMPLETE_SALE = "complete_sale"


class IntentResponse(BaseModel):
    """Response schema for intent recognition"""
    intent: IntentType
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score between 0 and 1")
    entities: Dict[str, Any] = Field(default_factory=dict, description="Extracted entities")
    error: Optional[str] = None
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "intent": "record_purchase",
                "confidence": 0.98,
                "entities": {
                    "product_name": "Maggi",
                    "quantity": 20,
                    "unit_price": 12,
                    "supplier": "ABC Traders",
                    "purchase_date": "2026-07-04"
                },
                "error": None
            }
        }
    }


class ErrorResponse(BaseModel):
    """Response schema for errors"""
    error: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = None
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "error": "Invalid intent",
                "details": {
                    "field": "product_name",
                    "reason": "Product name is required for record_purchase intent"
                }
            }
        }
    }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    ollama_connected: bool
