"""
Database connections and setup
"""

import asyncio
import logging
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as redis
from elasticsearch import AsyncElasticsearch
from app.core.config import settings

logger = logging.getLogger(__name__)

# Database clients
mongodb_client: Optional[AsyncIOMotorClient] = None
redis_client: Optional[redis.Redis] = None
elasticsearch_client: Optional[AsyncElasticsearch] = None


async def init_db():
    """Initialize database connections"""
    global mongodb_client, redis_client, elasticsearch_client
    
    try:
        # Initialize MongoDB
        mongodb_client = AsyncIOMotorClient(settings.MONGODB_URL)
        await mongodb_client.admin.command('ping')
        logger.info("✅ MongoDB connected successfully")
        
        # Initialize Redis
        redis_client = redis.from_url(settings.REDIS_URL)
        await redis_client.ping()
        logger.info("✅ Redis connected successfully")
        
        # Initialize Elasticsearch
        elasticsearch_client = AsyncElasticsearch([settings.ELASTICSEARCH_URL])
        await elasticsearch_client.ping()
        logger.info("✅ Elasticsearch connected successfully")
        
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        raise


async def close_db():
    """Close database connections"""
    global mongodb_client, redis_client, elasticsearch_client
    
    try:
        if mongodb_client:
            mongodb_client.close()
            logger.info("✅ MongoDB connection closed")
        
        if redis_client:
            await redis_client.close()
            logger.info("✅ Redis connection closed")
        
        if elasticsearch_client:
            await elasticsearch_client.close()
            logger.info("✅ Elasticsearch connection closed")
            
    except Exception as e:
        logger.error(f"❌ Error closing database connections: {e}")


def get_mongodb() -> AsyncIOMotorClient:
    """Get MongoDB client"""
    if not mongodb_client:
        raise RuntimeError("MongoDB client not initialized")
    return mongodb_client


def get_redis() -> redis.Redis:
    """Get Redis client"""
    if not redis_client:
        raise RuntimeError("Redis client not initialized")
    return redis_client


def get_elasticsearch() -> AsyncElasticsearch:
    """Get Elasticsearch client"""
    if not elasticsearch_client:
        raise RuntimeError("Elasticsearch client not initialized")
    return elasticsearch_client


def get_database():
    """Get database instance"""
    return get_mongodb().pasaar


# Database collections
def get_users_collection():
    """Get users collection"""
    return get_database().users


def get_products_collection():
    """Get products collection"""
    return get_database().products


def get_orders_collection():
    """Get orders collection"""
    return get_database().orders


def get_conversations_collection():
    """Get conversations collection"""
    return get_database().conversations


def get_communities_collection():
    """Get communities collection"""
    return get_database().communities


def get_kyc_collection():
    """Get KYC collection"""
    return get_database().kyc


def get_analytics_collection():
    """Get analytics collection"""
    return get_database().analytics


def get_ai_models_collection():
    """Get AI models collection"""
    return get_database().ai_models


def get_voice_data_collection():
    """Get voice data collection"""
    return get_database().voice_data


def get_image_data_collection():
    """Get image data collection"""
    return get_database().image_data


def get_live_streams_collection():
    """Get live streams collection"""
    return get_database().live_streams


def get_escrow_collection():
    """Get escrow collection"""
    return get_database().escrow


def get_notifications_collection():
    """Get notifications collection"""
    return get_database().notifications


def get_audit_logs_collection():
    """Get audit logs collection"""
    return get_database().audit_logs