import logging
from typing import Any, Dict, Optional, Type
from pydantic import BaseModel, ValidationError
from app.schemas.entities import RecordPurchaseEntities, CompleteSaleEntities

logger = logging.getLogger(__name__)


class SchemaValidator:
    """Validates extracted entities against predefined schemas"""
    
    ENTITY_SCHEMAS = {
        "record_purchase": RecordPurchaseEntities,
        "complete_sale": CompleteSaleEntities,
    }
    
    @classmethod
    def get_schema(cls, intent: str) -> Optional[Type[BaseModel]]:
        """Get the Pydantic schema for an intent"""
        return cls.ENTITY_SCHEMAS.get(intent)
    
    @classmethod
    def validate(cls, intent: str, entities: Dict[str, Any]) -> tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate entities against the schema for the given intent
        
        Args:
            intent: The intent type (e.g., "record_purchase")
            entities: Dictionary of extracted entities
        
        Returns:
            Tuple of (is_valid, error_dict or None)
        """
        schema = cls.get_schema(intent)
        
        if not schema:
            return False, {"error": f"Unknown intent: {intent}"}
        
        try:
            # Try to validate the entities
            validated = schema(**entities)
            logger.debug(f"Entities validated successfully for intent {intent}")
            return True, None
        except ValidationError as e:
            logger.error(f"Validation failed for intent {intent}: {e}")
            
            # Build detailed error information
            errors = {}
            for error in e.errors():
                field = '.'.join(str(x) for x in error['loc'])
                errors[field] = {
                    "type": error['type'],
                    "message": error['msg']
                }
            
            return False, errors
    
    @classmethod
    def get_required_fields(cls, intent: str) -> tuple[list[str], list[str]]:
        """
        Get required and optional fields for an intent
        
        Args:
            intent: The intent type
        
        Returns:
            Tuple of (required_fields, optional_fields)
        """
        schema = cls.get_schema(intent)
        
        if not schema:
            return [], []
        
        required = []
        optional = []
        
        for field_name, field_info in schema.model_fields.items():
            if field_info.is_required():
                required.append(field_name)
            else:
                optional.append(field_name)
        
        return required, optional
    
    @classmethod
    def validate_confidence(cls, confidence: float, threshold: float = 0.6) -> tuple[bool, Optional[str]]:
        """
        Validate confidence score
        
        Args:
            confidence: The confidence score (0.0 - 1.0)
            threshold: Minimum acceptable confidence
        
        Returns:
            Tuple of (is_valid, error_message or None)
        """
        if not (0.0 <= confidence <= 1.0):
            return False, "Confidence must be between 0.0 and 1.0"
        
        if confidence < threshold:
            return False, f"Confidence {confidence} is below threshold {threshold}"
        
        return True, None
