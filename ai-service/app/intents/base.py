import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from app.llm.ollama_client import ollama_client
from app.validators.schema_validator import SchemaValidator

logger = logging.getLogger(__name__)


class BaseIntent(ABC):
    """Base class for all intent handlers"""
    
    intent_name: str
    description: str
    
    def __init__(self):
        self.validator = SchemaValidator()
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this intent"""
        pass
    
    @abstractmethod
    def extract_entities(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract entities from Ollama response
        
        Args:
            response: Raw response from Ollama with 'response' field containing JSON text
        
        Returns:
            Dictionary of extracted entities
        """
        pass
    
    def process(self, user_input: str) -> Dict[str, Any]:
        """
        Process user input and extract intent + entities
        
        Args:
            user_input: Natural language user input
        
        Returns:
            Dictionary with intent, confidence, entities, and any errors
        """
        try:
            # Get system prompt and generate response from Ollama
            system_prompt = self.get_system_prompt()
            ollama_response = ollama_client.generate(
                prompt=user_input,
                system=system_prompt,
                temperature=0.3
            )
            
            if ollama_response.get("error"):
                logger.error(f"Ollama error: {ollama_response['error']}")
                return {
                    "intent": self.intent_name,
                    "confidence": 0.0,
                    "entities": {},
                    "error": ollama_response["error"]
                }
            
            # Extract JSON from response
            response_text = ollama_response.get("response", "")
            json_data = ollama_client.extract_json_from_response(response_text)
            
            if not json_data:
                logger.error(f"Could not extract JSON from Ollama response: {response_text}")
                return {
                    "intent": self.intent_name,
                    "confidence": 0.0,
                    "entities": {},
                    "error": "Failed to parse response as JSON"
                }
            
            # Extract entities
            entities = self.extract_entities(json_data)
            confidence = json_data.get("confidence", 0.0)
            
            # Validate entities against schema
            is_valid, errors = self.validator.validate(self.intent_name, entities)
            
            result = {
                "intent": self.intent_name,
                "confidence": confidence,
                "entities": entities,
                "error": None
            }
            
            if not is_valid:
                logger.warning(f"Entity validation failed: {errors}")
                result["error"] = errors
            
            return result
            
        except Exception as e:
            logger.exception(f"Error processing intent {self.intent_name}")
            return {
                "intent": self.intent_name,
                "confidence": 0.0,
                "entities": {},
                "error": str(e)
            }
