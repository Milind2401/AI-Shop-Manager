from typing import Dict, Any
from app.intents.base import BaseIntent
from app.llm.prompts import get_intent_prompt


class CompleteSaleIntent(BaseIntent):
    """Intent handler for recording product sales (removing from inventory)"""
    
    intent_name = "complete_sale"
    description = "Record a product sale and remove it from inventory"
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for complete_sale intent"""
        return get_intent_prompt("complete_sale")
    
    def extract_entities(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract entities from Ollama response for complete_sale
        
        Args:
            response: Response containing entities data
        
        Returns:
            Dictionary of extracted entities
        """
        entities = response.get("entities", {})
        
        # Ensure entity structure matches schema
        extracted = {
            "product_name": entities.get("product_name"),
            "quantity": entities.get("quantity"),
            "unit_price": entities.get("unit_price"),
            "customer": entities.get("customer"),
            "sale_date": entities.get("sale_date")
        }
        
        # Remove None values for optional fields (except required ones)
        return {k: v for k, v in extracted.items() if v is not None}
