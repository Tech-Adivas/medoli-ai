"""
Configuration settings for Medora AI
"""

import os
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv("config.env")

class Settings(BaseSettings):
    """Application settings"""
    
    # AI Service API Keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    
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
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8080",
        "http://127.0.0.1:8080"
    ]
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
    
    class Config:
        env_file = "config.env"

# Global settings instance
settings = Settings() 