import logging
from typing import Dict, Any
from app.llm.prompts import get_classification_prompt
from app.llm.ollama_client import ollama_client

logger = logging.getLogger(__name__)


class IntentClassifier:
    """Simple classifier wrapper that asks the LLM to identify the user's intent."""

    @classmethod
    def classify(cls, user_input: str) -> Dict[str, Any]:
        """
        Classify the user input into one of the known intents.

        Returns a dict with keys:
          - identified_intent: str or None
          - confidence: float (0.0-1.0)
          - reasoning: str (optional)
        """
        try:
            prompt = get_classification_prompt()
            # Send combined prompt: system classification prompt + user input
            response = ollama_client.generate(prompt=user_input, system=prompt, temperature=0.0)

            if response.get("error"):
                logger.error(f"Classifier: Ollama error: {response['error']}")
                return {"identified_intent": None, "confidence": 0.0, "reasoning": response.get("error")}

            text = response.get("response", "")
            json_data = ollama_client.extract_json_from_response(text)

            if not json_data:
                logger.warning("Classifier: failed to parse JSON from response")
                return {"identified_intent": None, "confidence": 0.0, "reasoning": "Failed to parse response"}

            identified = json_data.get("identified_intent") or json_data.get("intent")
            confidence = float(json_data.get("confidence", 0.0) or 0.0)
            reasoning = json_data.get("reasoning")
            blocked = bool(json_data.get("blocked", False))
            blocked_reason = json_data.get("blocked_reason")

            return {
                "identified_intent": identified,
                "confidence": confidence,
                "reasoning": reasoning,
                "blocked": blocked,
                "blocked_reason": blocked_reason,
            }

        except Exception as e:
            logger.exception("Classifier: exception during classification")
            return {"identified_intent": None, "confidence": 0.0, "reasoning": str(e), "blocked": False, "blocked_reason": None}


# Module-level helper
classifier = IntentClassifier()
