"""
🚀 Pasaar Configuration for Google Cloud Platform

This module contains all configuration settings for Pasaar running on Google Cloud Platform.
"""

from pydantic import BaseSettings, validator
from typing import Optional, List
import os

class Settings(BaseSettings):
    """Application settings for Google Cloud Platform deployment"""
    
    # 🎯 Application Settings
    APP_NAME: str = "Pasaar"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 🌐 Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 4
    
    # 🔐 Security Settings
    SECRET_KEY: str = "your-secret-key-here"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # 🌍 CORS Settings
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "https://pasaar.com",
        "https://www.pasaar.com"
    ]
    
    # 🗄️ Database Settings (MongoDB Atlas)
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "pasaar"
    MONGODB_MAX_POOL_SIZE: int = 1000
    MONGODB_MIN_POOL_SIZE: int = 100
    
    # 🔄 Cache Settings (Memorystore for Redis)
    REDIS_URI: str = "redis://localhost:6379"
    REDIS_DB: int = 0
    REDIS_MAX_CONNECTIONS: int = 1000
    REDIS_MIN_CONNECTIONS: int = 100
    
    # 🔍 Search Settings (Elasticsearch)
    ELASTICSEARCH_URI: str = "http://localhost:9200"
    ELASTICSEARCH_INDEX_PREFIX: str = "pasaar"
    ELASTICSEARCH_MAX_CONNECTIONS: int = 100
    
    # 🤖 AI Services
    OPENAI_API_KEY: Optional[str] = None
    GOOGLE_VISION_API_KEY: Optional[str] = None
    AZURE_SPEECH_KEY: Optional[str] = None
    AZURE_SPEECH_REGION: str = "eastus"
    
    # 💳 Payment Settings
    RAZORPAY_KEY_ID: Optional[str] = None
    RAZORPAY_KEY_SECRET: Optional[str] = None
    GOOGLE_PAY_MERCHANT_ID: Optional[str] = None
    
    # 📱 SMS/WhatsApp Settings
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_PHONE_NUMBER: Optional[str] = None
    
    # 📁 File Storage (Cloud Storage)
    GOOGLE_CLOUD_PROJECT_ID: str = "pasaar-project"
    GOOGLE_CLOUD_STORAGE_BUCKET: str = "pasaar-storage"
    GOOGLE_CLOUD_STORAGE_REGION: str = "us-central1"
    
    # 📊 Monitoring (Cloud Operations)
    GOOGLE_CLOUD_MONITORING_ENABLED: bool = True
    GOOGLE_CLOUD_LOGGING_ENABLED: bool = True
    GOOGLE_CLOUD_TRACING_ENABLED: bool = True
    
    # 🚦 Rate Limiting
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 10000
    RATE_LIMIT_BURST_LIMIT: int = 1000
    RATE_LIMIT_WINDOW_SIZE: int = 60
    RATE_LIMIT_BLOCK_DURATION: int = 300
    
    # 💾 Caching
    CACHE_DEFAULT_TTL: int = 3600  # 1 hour
    CACHE_SESSION_TTL: int = 86400  # 24 hours
    CACHE_SEARCH_TTL: int = 1800  # 30 minutes
    CACHE_PRODUCT_TTL: int = 7200  # 2 hours
    CACHE_USER_TTL: int = 3600  # 1 hour
    
    # 🔄 Background Tasks
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    CELERY_WORKER_CONCURRENCY: int = 8
    CELERY_TASK_TIME_LIMIT: int = 3600
    CELERY_TASK_SOFT_TIME_LIMIT: int = 3000
    
    # 📈 Analytics
    GOOGLE_ANALYTICS_ID: Optional[str] = None
    GOOGLE_TAG_MANAGER_ID: Optional[str] = None
    
    # 🎨 AI Model Settings
    AI_MODEL_MAX_TOKENS: int = 4000
    AI_MODEL_TEMPERATURE: float = 0.7
    AI_MODEL_TOP_P: float = 0.9
    AI_MODEL_FREQUENCY_PENALTY: float = 0.0
    AI_MODEL_PRESENCE_PENALTY: float = 0.0
    
    # 🎤 Voice Processing
    VOICE_SAMPLE_RATE: int = 16000
    VOICE_CHANNELS: int = 1
    VOICE_FORMAT: str = "wav"
    VOICE_MAX_DURATION: int = 60  # seconds
    
    # 🖼️ Image Processing
    IMAGE_MAX_SIZE: int = 10 * 1024 * 1024  # 10MB
    IMAGE_ALLOWED_FORMATS: List[str] = ["jpg", "jpeg", "png", "webp"]
    IMAGE_THUMBNAIL_SIZE: tuple = (300, 300)
    IMAGE_PREVIEW_SIZE: tuple = (800, 600)
    IMAGE_FULL_SIZE: tuple = (1920, 1080)
    
    # 📍 Geocoding
    GOOGLE_MAPS_API_KEY: Optional[str] = None
    GEOCODING_PROVIDER: str = "google"  # google, opencage
    
    # 📱 Push Notifications
    FIREBASE_PROJECT_ID: Optional[str] = None
    FIREBASE_PRIVATE_KEY_ID: Optional[str] = None
    FIREBASE_PRIVATE_KEY: Optional[str] = None
    FIREBASE_CLIENT_EMAIL: Optional[str] = None
    FIREBASE_CLIENT_ID: Optional[str] = None
    
    # 🔐 KYC & Trust
    KYC_ENABLED: bool = True
    KYC_PROVIDER: str = "manual"  # manual, jumio, onfido
    TRUST_SCORE_ENABLED: bool = True
    TRUST_SCORE_ALGORITHM: str = "weighted"
    
    # 🌐 Localization
    DEFAULT_LANGUAGE: str = "en"
    SUPPORTED_LANGUAGES: List[str] = ["en", "hi", "es", "fr", "de", "zh", "ja", "ko"]
    TIMEZONE: str = "UTC"
    
    # 🔄 Offline Mode
    OFFLINE_MODE_ENABLED: bool = True
    OFFLINE_SYNC_INTERVAL: int = 300  # 5 minutes
    OFFLINE_DATA_RETENTION_DAYS: int = 30
    
    # 👥 Community Features
    COMMUNITY_ENABLED: bool = True
    COMMUNITY_MAX_MEMBERS: int = 10000
    COMMUNITY_VERIFICATION_ENABLED: bool = True
    
    # 📺 Live Streaming
    LIVE_STREAMING_ENABLED: bool = True
    LIVE_STREAMING_PROVIDER: str = "agora"  # agora, twilio, custom
    LIVE_STREAMING_MAX_DURATION: int = 7200  # 2 hours
    LIVE_STREAMING_MAX_VIEWERS: int = 10000
    
    # 💰 Escrow
    ESCROW_ENABLED: bool = True
    ESCROW_PROVIDER: str = "internal"  # internal, third_party
    ESCROW_HOLD_DURATION: int = 7  # days
    ESCROW_FEE_PERCENTAGE: float = 2.5
    
    # 🤖 Agent System
    AGENT_SYSTEM_ENABLED: bool = True
    AGENT_MAX_CONCURRENT_TASKS: int = 10
    AGENT_TASK_TIMEOUT: int = 3600  # 1 hour
    
    # 👨‍👩‍👧‍👦 Family Features
    FAMILY_FEATURES_ENABLED: bool = True
    FAMILY_MAX_MEMBERS: int = 10
    FAMILY_SHARED_WALLET_ENABLED: bool = True
    
    # 🎯 Performance Targets
    TARGET_RESPONSE_TIME_MS: int = 100
    MAX_CONCURRENT_USERS: int = 10_000_000
    TARGET_THROUGHPUT_RPS: int = 100_000
    
    # 🔧 Development Settings
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: Optional[str] = None
    
    # 🧪 Testing
    TESTING: bool = False
    TEST_DATABASE_URI: str = "mongodb://localhost:27017/test"
    TEST_REDIS_URI: str = "redis://localhost:6379/15"
    
    @validator("SECRET_KEY")
    def validate_secret_key(cls, v):
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long")
        return v
    
    @validator("MONGODB_URI")
    def validate_mongodb_uri(cls, v):
        if not v.startswith(("mongodb://", "mongodb+srv://")):
            raise ValueError("Invalid MongoDB URI format")
        return v
    
    @validator("REDIS_URI")
    def validate_redis_uri(cls, v):
        if not v.startswith(("redis://", "rediss://")):
            raise ValueError("Invalid Redis URI format")
        return v
    
    @validator("ELASTICSEARCH_URI")
    def validate_elasticsearch_uri(cls, v):
        if not v.startswith(("http://", "https://")):
            raise ValueError("Invalid Elasticsearch URI format")
        return v
    
    @validator("GOOGLE_CLOUD_PROJECT_ID")
    def validate_project_id(cls, v):
        if not v or len(v) < 6:
            raise ValueError("GOOGLE_CLOUD_PROJECT_ID must be at least 6 characters")
        return v
    
    @validator("GOOGLE_CLOUD_STORAGE_BUCKET")
    def validate_storage_bucket(cls, v):
        if not v or len(v) < 3:
            raise ValueError("GOOGLE_CLOUD_STORAGE_BUCKET must be at least 3 characters")
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()

# 🚀 Performance Configuration
PERFORMANCE_CONFIG = {
    "target_response_time_ms": settings.TARGET_RESPONSE_TIME_MS,
    "max_concurrent_users": settings.MAX_CONCURRENT_USERS,
    "target_throughput_rps": settings.TARGET_THROUGHPUT_RPS,
    "database_connection_pool_size": settings.MONGODB_MAX_POOL_SIZE,
    "redis_connection_pool_size": settings.REDIS_MAX_CONNECTIONS,
    "elasticsearch_connection_pool_size": settings.ELASTICSEARCH_MAX_CONNECTIONS,
}

# 🎨 UI/UX Configuration
UI_CONFIG = {
    "default_language": settings.DEFAULT_LANGUAGE,
    "supported_languages": settings.SUPPORTED_LANGUAGES,
    "timezone": settings.TIMEZONE,
    "offline_mode_enabled": settings.OFFLINE_MODE_ENABLED,
    "community_enabled": settings.COMMUNITY_ENABLED,
    "live_streaming_enabled": settings.LIVE_STREAMING_ENABLED,
    "escrow_enabled": settings.ESCROW_ENABLED,
    "agent_system_enabled": settings.AGENT_SYSTEM_ENABLED,
    "family_features_enabled": settings.FAMILY_FEATURES_ENABLED,
}

# 🔒 Security Configuration
SECURITY_CONFIG = {
    "jwt_algorithm": settings.JWT_ALGORITHM,
    "access_token_expire_minutes": settings.ACCESS_TOKEN_EXPIRE_MINUTES,
    "refresh_token_expire_days": settings.REFRESH_TOKEN_EXPIRE_DAYS,
    "rate_limit_requests_per_minute": settings.RATE_LIMIT_REQUESTS_PER_MINUTE,
    "rate_limit_burst_limit": settings.RATE_LIMIT_BURST_LIMIT,
    "kyc_enabled": settings.KYC_ENABLED,
    "trust_score_enabled": settings.TRUST_SCORE_ENABLED,
}

# 💾 Cache Configuration
CACHE_CONFIG = {
    "default_ttl": settings.CACHE_DEFAULT_TTL,
    "session_ttl": settings.CACHE_SESSION_TTL,
    "search_ttl": settings.CACHE_SEARCH_TTL,
    "product_ttl": settings.CACHE_PRODUCT_TTL,
    "user_ttl": settings.CACHE_USER_TTL,
}

# 🤖 AI Configuration
AI_CONFIG = {
    "max_tokens": settings.AI_MODEL_MAX_TOKENS,
    "temperature": settings.AI_MODEL_TEMPERATURE,
    "top_p": settings.AI_MODEL_TOP_P,
    "frequency_penalty": settings.AI_MODEL_FREQUENCY_PENALTY,
    "presence_penalty": settings.AI_MODEL_PRESENCE_PENALTY,
    "openai_api_key": settings.OPENAI_API_KEY,
    "google_vision_api_key": settings.GOOGLE_VISION_API_KEY,
    "azure_speech_key": settings.AZURE_SPEECH_KEY,
    "azure_speech_region": settings.AZURE_SPEECH_REGION,
}

# 📱 Notification Configuration
NOTIFICATION_CONFIG = {
    "firebase_project_id": settings.FIREBASE_PROJECT_ID,
    "firebase_private_key_id": settings.FIREBASE_PRIVATE_KEY_ID,
    "firebase_private_key": settings.FIREBASE_PRIVATE_KEY,
    "firebase_client_email": settings.FIREBASE_CLIENT_EMAIL,
    "firebase_client_id": settings.FIREBASE_CLIENT_ID,
    "twilio_account_sid": settings.TWILIO_ACCOUNT_SID,
    "twilio_auth_token": settings.TWILIO_AUTH_TOKEN,
    "twilio_phone_number": settings.TWILIO_PHONE_NUMBER,
}

# 💳 Payment Configuration
PAYMENT_CONFIG = {
    "razorpay_key_id": settings.RAZORPAY_KEY_ID,
    "razorpay_key_secret": settings.RAZORPAY_KEY_SECRET,
    "google_pay_merchant_id": settings.GOOGLE_PAY_MERCHANT_ID,
    "escrow_enabled": settings.ESCROW_ENABLED,
    "escrow_provider": settings.ESCROW_PROVIDER,
    "escrow_hold_duration": settings.ESCROW_HOLD_DURATION,
    "escrow_fee_percentage": settings.ESCROW_FEE_PERCENTAGE,
}

# 📊 Analytics Configuration
ANALYTICS_CONFIG = {
    "google_analytics_id": settings.GOOGLE_ANALYTICS_ID,
    "google_tag_manager_id": settings.GOOGLE_TAG_MANAGER_ID,
    "google_maps_api_key": settings.GOOGLE_MAPS_API_KEY,
    "monitoring_enabled": settings.GOOGLE_CLOUD_MONITORING_ENABLED,
    "logging_enabled": settings.GOOGLE_CLOUD_LOGGING_ENABLED,
    "tracing_enabled": settings.GOOGLE_CLOUD_TRACING_ENABLED,
}

# 🗄️ Database Configuration
DATABASE_CONFIG = {
    "mongodb_uri": settings.MONGODB_URI,
    "mongodb_db_name": settings.MONGODB_DB_NAME,
    "mongodb_max_pool_size": settings.MONGODB_MAX_POOL_SIZE,
    "mongodb_min_pool_size": settings.MONGODB_MIN_POOL_SIZE,
    "redis_uri": settings.REDIS_URI,
    "redis_db": settings.REDIS_DB,
    "redis_max_connections": settings.REDIS_MAX_CONNECTIONS,
    "redis_min_connections": settings.REDIS_MIN_CONNECTIONS,
    "elasticsearch_uri": settings.ELASTICSEARCH_URI,
    "elasticsearch_index_prefix": settings.ELASTICSEARCH_INDEX_PREFIX,
    "elasticsearch_max_connections": settings.ELASTICSEARCH_MAX_CONNECTIONS,
}

# 📁 Storage Configuration
STORAGE_CONFIG = {
    "google_cloud_project_id": settings.GOOGLE_CLOUD_PROJECT_ID,
    "google_cloud_storage_bucket": settings.GOOGLE_CLOUD_STORAGE_BUCKET,
    "google_cloud_storage_region": settings.GOOGLE_CLOUD_STORAGE_REGION,
    "image_max_size": settings.IMAGE_MAX_SIZE,
    "image_allowed_formats": settings.IMAGE_ALLOWED_FORMATS,
    "image_thumbnail_size": settings.IMAGE_THUMBNAIL_SIZE,
    "image_preview_size": settings.IMAGE_PREVIEW_SIZE,
    "image_full_size": settings.IMAGE_FULL_SIZE,
}

# 🔄 Background Tasks Configuration
CELERY_CONFIG = {
    "broker_url": settings.CELERY_BROKER_URL,
    "result_backend": settings.CELERY_RESULT_BACKEND,
    "worker_concurrency": settings.CELERY_WORKER_CONCURRENCY,
    "task_time_limit": settings.CELERY_TASK_TIME_LIMIT,
    "task_soft_time_limit": settings.CELERY_TASK_SOFT_TIME_LIMIT,
}

# 🎤 Voice Configuration
VOICE_CONFIG = {
    "sample_rate": settings.VOICE_SAMPLE_RATE,
    "channels": settings.VOICE_CHANNELS,
    "format": settings.VOICE_FORMAT,
    "max_duration": settings.VOICE_MAX_DURATION,
    "azure_speech_key": settings.AZURE_SPEECH_KEY,
    "azure_speech_region": settings.AZURE_SPEECH_REGION,
}

# 📺 Live Streaming Configuration
LIVE_STREAMING_CONFIG = {
    "enabled": settings.LIVE_STREAMING_ENABLED,
    "provider": settings.LIVE_STREAMING_PROVIDER,
    "max_duration": settings.LIVE_STREAMING_MAX_DURATION,
    "max_viewers": settings.LIVE_STREAMING_MAX_VIEWERS,
}

# 👥 Community Configuration
COMMUNITY_CONFIG = {
    "enabled": settings.COMMUNITY_ENABLED,
    "max_members": settings.COMMUNITY_MAX_MEMBERS,
    "verification_enabled": settings.COMMUNITY_VERIFICATION_ENABLED,
}

# 🤖 Agent Configuration
AGENT_CONFIG = {
    "enabled": settings.AGENT_SYSTEM_ENABLED,
    "max_concurrent_tasks": settings.AGENT_MAX_CONCURRENT_TASKS,
    "task_timeout": settings.AGENT_TASK_TIMEOUT,
}

# 👨‍👩‍👧‍👦 Family Configuration
FAMILY_CONFIG = {
    "enabled": settings.FAMILY_FEATURES_ENABLED,
    "max_members": settings.FAMILY_MAX_MEMBERS,
    "shared_wallet_enabled": settings.FAMILY_SHARED_WALLET_ENABLED,
}

# 🔄 Offline Configuration
OFFLINE_CONFIG = {
    "enabled": settings.OFFLINE_MODE_ENABLED,
    "sync_interval": settings.OFFLINE_SYNC_INTERVAL,
    "data_retention_days": settings.OFFLINE_DATA_RETENTION_DAYS,
}

# 🔐 KYC Configuration
KYC_CONFIG = {
    "enabled": settings.KYC_ENABLED,
    "provider": settings.KYC_PROVIDER,
    "trust_score_enabled": settings.TRUST_SCORE_ENABLED,
    "trust_score_algorithm": settings.TRUST_SCORE_ALGORITHM,
}

# 🌐 Localization Configuration
LOCALIZATION_CONFIG = {
    "default_language": settings.DEFAULT_LANGUAGE,
    "supported_languages": settings.SUPPORTED_LANGUAGES,
    "timezone": settings.TIMEZONE,
}

# 📈 Logging Configuration
LOGGING_CONFIG = {
    "level": settings.LOG_LEVEL,
    "format": settings.LOG_FORMAT,
    "file": settings.LOG_FILE,
    "testing": settings.TESTING,
}

# 🧪 Testing Configuration
TESTING_CONFIG = {
    "testing": settings.TESTING,
    "test_database_uri": settings.TEST_DATABASE_URI,
    "test_redis_uri": settings.TEST_REDIS_URI,
}