from typing import Dict, Any
from app.intents.base import BaseIntent
from app.llm.prompts import get_intent_prompt


class RecordPurchaseIntent(BaseIntent):
    """Intent handler for recording product purchases (adding to inventory)"""
    
    intent_name = "record_purchase"
    description = "Record a product purchase and add it to inventory"
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for record_purchase intent"""
        return get_intent_prompt("record_purchase")
    
    def extract_entities(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract entities from Ollama response for record_purchase
        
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
            "supplier": entities.get("supplier"),
            "purchase_date": entities.get("purchase_date"),
            "expiry_date": entities.get("expiry_date")
        }
        
        # Remove None values for optional fields (except required ones)
        return {k: v for k, v in extracted.items() if v is not None}
