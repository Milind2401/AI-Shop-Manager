import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings and configuration."""
    
    # Ollama Configuration
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    
    # API Configuration
    app_name: str = "AI Inventory Management Service"
    app_version: str = "0.1.0"
    debug: bool = os.getenv("DEBUG", "True").lower() == "true"
    
    # Confidence Threshold
    confidence_threshold: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.6"))


settings = Settings()
