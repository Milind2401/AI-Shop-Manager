import logging
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from app.intents.registry import IntentRegistry
from app.validators.schema_validator import SchemaValidator
from app.llm.ollama_client import ollama_client
from app.config import settings
from app.schemas.base import IntentResponse, ErrorResponse

logger = logging.getLogger(__name__)

router = APIRouter()


class ProcessCommandRequest(BaseModel):
    """Request schema for command processing"""
    command: str = Field(..., min_length=1, description="Natural language command")


class ProcessCommandResponse(BaseModel):
    """Response schema for command processing

    Note: entities is intentionally flexible (can be a dict for single commands or a list of
    per-command results for batch inputs)."""
    success: bool
    intent: Optional[str]
    confidence: Optional[float]
    entities: Optional[Any]
    error: Optional[str]
    validation_errors: Optional[Dict[str, Any]]


@router.post("/api/process-command", response_model=ProcessCommandResponse)
async def process_command(request: ProcessCommandRequest) -> ProcessCommandResponse:
    """
    Process a natural language command and extract intent + entities
    
    Args:
        request: ProcessCommandRequest with natural language command
    
    Returns:
        ProcessCommandResponse with intent recognition results
    """
    user_input = request.command.strip()
    
    if not user_input:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Command cannot be empty"
        )
    
    try:
        logger.info(f"Processing command: {user_input[:200]}")

        # Classify the single input (no splitting)
        from app.llm.classifier import classifier as intent_classifier

        clf = intent_classifier.classify(user_input)
        logger.info(f"Classifier output: {clf}")
        identified_intent = clf.get("identified_intent")
        clf_conf = clf.get("confidence", 0.0) or 0.0
        blocked = clf.get("blocked", False)
        blocked_reason = clf.get("blocked_reason")

        if blocked:
            logger.warning(f"Command blocked by classifier: {blocked_reason}")
            return ProcessCommandResponse(
                success=False,
                intent=None,
                confidence=None,
                entities=None,
                error=blocked_reason,
                validation_errors=None
            )

        if not (identified_intent and IntentRegistry.is_registered(identified_intent) and clf_conf >= settings.confidence_threshold):
            logger.warning(f"Classifier uncertain: intent={identified_intent}, confidence={clf_conf}")
            return ProcessCommandResponse(
                success=False,
                intent=None,
                confidence=clf_conf,
                entities=None,
                error=f"Could not determine intent. Classifier confidence {clf_conf} is below threshold {settings.confidence_threshold} or intent is unknown.",
                validation_errors=None
            )

        # Invoke the chosen intent handler
        intent = IntentRegistry.get(identified_intent)
        logger.info(f"Invoking intent handler: {identified_intent}")
        handler_result = intent.process(user_input)
        logger.info(f"Handler result: {handler_result}")
        handler_conf = handler_result.get("confidence", 0.0) or 0.0
        handler_error = handler_result.get("error")

        if handler_error and isinstance(handler_error, dict):
            return ProcessCommandResponse(
                success=False,
                intent=identified_intent,
                confidence=handler_conf,
                entities=handler_result.get("entities"),
                error="Entity validation failed",
                validation_errors=handler_error
            )

        # Semantic check for future dates (only for record_purchase)
        try:
            from datetime import date as _date, datetime as _datetime
            entities_check = handler_result.get("entities") or {}
            if identified_intent == "record_purchase":
                pd = entities_check.get("purchase_date")
                if pd is not None:
                    parsed = None
                    if isinstance(pd, _date):
                        parsed = pd
                    elif isinstance(pd, str) and pd.strip().lower() != "null":
                        try:
                            parsed = _date.fromisoformat(pd)
                        except Exception:
                            try:
                                parsed = _datetime.fromisoformat(pd).date()
                            except Exception:
                                parsed = None
                    if parsed is not None:
                        today = _date.today()
                        if parsed > today:
                            msg = f"Invalid purchase_date: {pd} is in the future"
                            logger.warning(msg)
                            return ProcessCommandResponse(
                                success=False,
                                intent=None,
                                confidence=handler_conf,
                                entities=None,
                                error=msg,
                                validation_errors=None
                            )
        except Exception as e:
            logger.exception(f"Error during semantic checks: {e}")

        logger.info("Semantic checks completed")

        # If intent handler confidence below threshold, return failure
        if handler_conf < settings.confidence_threshold:
            return ProcessCommandResponse(
                success=False,
                intent=None,
                confidence=handler_conf,
                entities=None,
                error=f"Could not determine intent. Minimum confidence threshold is {settings.confidence_threshold}",
                validation_errors=None
            )

        # Success
        logger.info(f"Successfully processed command: intent={identified_intent}, confidence={handler_conf}")
        return ProcessCommandResponse(
            success=True,
            intent=identified_intent,
            confidence=handler_conf,
            entities=handler_result.get("entities"),
            error=None,
            validation_errors=None
        )
        
    except Exception as e:
        logger.exception(f"Error processing command: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing command: {str(e)}"
        )


@router.get("/api/health")
async def health_check() -> Dict[str, Any]:
    """Health check endpoint"""
    ollama_available = ollama_client.is_available()
    
    return {
        "status": "healthy" if ollama_available else "degraded",
        "version": settings.app_version,
        "ollama_connected": ollama_available,
        "available_intents": IntentRegistry.get_intent_names()
    }


@router.get("/api/intents")
async def list_intents() -> Dict[str, Any]:
    """List all available intents"""
    intents = {}
    
    for intent_name in IntentRegistry.get_intent_names():
        intent = IntentRegistry.get(intent_name)
        required_fields, optional_fields = SchemaValidator.get_required_fields(intent_name)
        
        intents[intent_name] = {
            "description": intent.description,
            "required_fields": required_fields,
            "optional_fields": optional_fields
        }
    
    return {
        "count": len(intents),
        "intents": intents
    }


@router.get("/")
async def root() -> Dict[str, Any]:
    """Root endpoint with service information"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "endpoints": {
            "health": "/api/health",
            "process": "/api/process-command",
            "intents": "/api/intents",
            "docs": "/docs"
        }
    }
