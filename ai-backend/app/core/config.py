"""
Configuration settings for Medora AI
"""

import os
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv
from pydantic import Field, field_validator, ConfigDict

# Load environment variables
load_dotenv("config.env")

class Settings(BaseSettings):
    """Application settings"""
    
    model_config = ConfigDict(
        env_file="config.env",
        extra="allow"  # Allow extra fields from environment variables
    )
    
    # AI Service API Keys - Multiple Providers
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    AZURE_OPENAI_API_KEY: str = os.getenv("AZURE_OPENAI_API_KEY", "")
    AZURE_OPENAI_ENDPOINT: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    COHERE_API_KEY: str = os.getenv("COHERE_API_KEY", "")
    MISTRAL_API_KEY: str = os.getenv("MISTRAL_API_KEY", "")
    
    # OpenAI Configuration
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    
    # Azure Configuration
    AZURE_OPENAI_API_VERSION: str = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
    
    # Provider Priority Settings
    ENABLE_ENSEMBLE_MODE: bool = os.getenv("ENABLE_ENSEMBLE_MODE", "true").lower() == "true"
    ENSEMBLE_THRESHOLD: float = float(os.getenv("ENSEMBLE_THRESHOLD", "0.7"))
    MAX_ENSEMBLE_PROVIDERS: int = int(os.getenv("MAX_ENSEMBLE_PROVIDERS", "3"))
    
    # Provider-specific Model Configurations
    PROVIDER_MODELS: dict = {
        "openai": {
            "chat": "gpt-3.5-turbo",
            "chat_fallback": "gpt-3.5-turbo",
            "embedding": "text-embedding-ada-002",
            "vision": "gpt-4-vision-preview",
            "speech": "whisper-1",
            "tts": "tts-1"
        },
        "anthropic": {
            "chat": "claude-3-sonnet-20240229",
            "chat_fallback": "claude-3-haiku-20240307",
            "embedding": "claude-3-sonnet-20240229"
        },
        "google": {
            "chat": "gemini-1.5-flash",
            "chat_fallback": "gemini-1.5-flash",
            "vision": "gemini-1.5-flash"
        },
        "azure": {
            "chat": "gpt-4",
            "chat_fallback": "gpt-35-turbo",
            "embedding": "text-embedding-ada-002"
        },
        "cohere": {
            "chat": "command",
            "chat_fallback": "command-light",
            "embedding": "embed-english-v3.0"
        },
        "mistral": {
            "chat": "mistral-large-latest",
            "chat_fallback": "mistral-medium-latest",
            "embedding": "mistral-embed"
        }
    }
    
    # Task-specific Provider Rankings
    TASK_PROVIDER_RANKINGS: dict = {
        "general_chat": ["openai", "anthropic", "google", "azure", "cohere", "mistral"],
        "medical_diagnosis": ["openai", "anthropic", "azure"],
        "symptom_analysis": ["openai", "anthropic", "google"],
        "emergency": ["openai", "anthropic", "fallback"],
        "image_analysis": ["openai", "google"],
        "nutrition": ["openai", "anthropic", "google"],
        "mental_health": ["anthropic", "openai", "azure"]
    }
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./medora_dev.db")
    
    # Security
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "dev-secret-key-change-in-production")
    ENCRYPTION_KEY: str = os.getenv("ENCRYPTION_KEY", "dev-encryption-key-32-chars")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    
    # CORS Settings
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:8080"]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1", "0.0.0.0"]
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Medical AI Models
    MEDICAL_MODELS: dict = {
        "xray": "microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224",
        "ecg": "cardiology-ai/ecg-classifier",
        "ultrasound": "ultrasound-ai/ultrasound-classifier",
        "mri": "radiology-ai/mri-classifier"
    }
    
    # Language Models
    LANGUAGE_MODELS: dict = {
        "en": "gpt-4",
        "hi": "gpt-4",  # Hindi
        "ta": "gpt-4",  # Tamil
        "te": "gpt-4",  # Telugu
        "bn": "gpt-4",  # Bengali
        "mr": "gpt-4",  # Marathi
        "gu": "gpt-4",  # Gujarati
        "kn": "gpt-4",  # Kannada
        "ml": "gpt-4",  # Malayalam
        "pa": "gpt-4",  # Punjabi
        "or": "gpt-4",  # Odia
        "as": "gpt-4"   # Assamese
    }
    
    # MedGemma Configuration
    MEDGEMMA_MODEL_PATH: str = os.getenv("MEDGEMMA_MODEL_PATH", "microsoft/DialoGPT-medium")
    MEDGEMMA_DEVICE: str = os.getenv("MEDGEMMA_DEVICE", "auto")
    MEDGEMMA_CACHE_DIR: str = os.getenv("MEDGEMMA_CACHE_DIR", "./models")
    MEDGEMMA_MAX_LENGTH: int = int(os.getenv("MEDGEMMA_MAX_LENGTH", "512"))
    MEDGEMMA_TEMPERATURE: float = float(os.getenv("MEDGEMMA_TEMPERATURE", "0.7"))
    

    
    # Old Config class removed - using model_config instead

# Global settings instance
settings = Settings() 