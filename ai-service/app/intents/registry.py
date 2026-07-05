import logging
from typing import Dict, Optional
from app.intents.base import BaseIntent
from app.intents.record_purchase import RecordPurchaseIntent
from app.intents.complete_sale import CompleteSaleIntent

logger = logging.getLogger(__name__)


class IntentRegistry:
    """Registry for managing and discovering intents"""
    
    _intents: Dict[str, BaseIntent] = {}
    
    @classmethod
    def register(cls, intent: BaseIntent) -> None:
        """
        Register an intent handler
        
        Args:
            intent: Instance of a BaseIntent subclass
        """
        intent_name = intent.intent_name
        cls._intents[intent_name] = intent
        logger.info(f"Registered intent: {intent_name}")
    
    @classmethod
    def get(cls, intent_name: str) -> Optional[BaseIntent]:
        """
        Get an intent handler by name
        
        Args:
            intent_name: The name of the intent
        
        Returns:
            Intent handler or None if not found
        """
        return cls._intents.get(intent_name)
    
    @classmethod
    def get_all(cls) -> Dict[str, BaseIntent]:
        """Get all registered intents"""
        return cls._intents.copy()
    
    @classmethod
    def get_intent_names(cls) -> list[str]:
        """Get list of all registered intent names"""
        return list(cls._intents.keys())
    
    @classmethod
    def is_registered(cls, intent_name: str) -> bool:
        """Check if an intent is registered"""
        return intent_name in cls._intents


# Initialize default intents
def initialize_intents():
    """Initialize all default intent handlers"""
    IntentRegistry.register(RecordPurchaseIntent())
    IntentRegistry.register(CompleteSaleIntent())
    logger.info("Intent registry initialized with default intents")


# Auto-initialize on module import
initialize_intents()
