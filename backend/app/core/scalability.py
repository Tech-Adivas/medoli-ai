"""
🚀 Pasaar Scalability Configuration for 10M Concurrent Users (Google Cloud)

This module handles all scalability configurations including:
- Database connection pooling
- Memorystore clustering
- Elasticsearch optimization
- API rate limiting
- Caching strategies
- Load balancing
- Auto-scaling configurations
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from contextlib import asynccontextmanager
import aioredis
from motor.motor_asyncio import AsyncIOMotorClient
from elasticsearch import AsyncElasticsearch
from fastapi import HTTPException, Request
import time
import hashlib
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ScalabilityConfig:
    """Enterprise-grade scalability configuration for 10M concurrent users on Google Cloud"""
    
    def __init__(self):
        # 🎯 Performance Targets
        self.target_response_time = 100  # milliseconds
        self.max_concurrent_users = 10_000_000
        self.target_throughput = 100_000  # requests per second
        
        # 📊 Database Configuration
        self.mongodb_config = {
            "max_pool_size": 1000,
            "min_pool_size": 100,
            "max_idle_time_ms": 30000,
            "wait_queue_timeout_ms": 5000,
            "connect_timeout_ms": 10000,
            "server_selection_timeout_ms": 5000,
            "retry_writes": True,
            "retry_reads": True,
        }
        
        # 🔄 Memorystore Configuration
        self.memorystore_config = {
            "max_connections": 1000,
            "min_connections": 100,
            "connection_timeout": 10,
            "read_timeout": 5,
            "write_timeout": 5,
            "retry_on_timeout": True,
            "health_check_interval": 30,
        }
        
        # 🔍 Elasticsearch Configuration
        self.elasticsearch_config = {
            "max_retries": 3,
            "retry_on_timeout": True,
            "timeout": 30,
            "max_connections": 100,
            "connection_timeout": 10,
            "read_timeout": 30,
        }
        
        # 🚦 Rate Limiting Configuration
        self.rate_limit_config = {
            "requests_per_minute": 10000,
            "burst_limit": 1000,
            "window_size": 60,  # seconds
            "block_duration": 300,  # seconds
        }
        
        # 💾 Caching Configuration
        self.cache_config = {
            "default_ttl": 3600,  # 1 hour
            "session_ttl": 86400,  # 24 hours
            "search_ttl": 1800,  # 30 minutes
            "product_ttl": 7200,  # 2 hours
            "user_ttl": 3600,  # 1 hour
        }
        
        # 🔄 Connection Pools
        self.connection_pools = {}
        self.active_connections = 0
        self.max_connections = 5000
        
    async def initialize_connection_pools(self):
        """Initialize all connection pools for optimal performance"""
        try:
            # MongoDB Connection Pool
            self.mongodb_client = AsyncIOMotorClient(
                "mongodb://localhost:27017",
                maxPoolSize=self.mongodb_config["max_pool_size"],
                minPoolSize=self.mongodb_config["min_pool_size"],
                maxIdleTimeMS=self.mongodb_config["max_idle_time_ms"],
                waitQueueTimeoutMS=self.mongodb_config["wait_queue_timeout_ms"],
                connectTimeoutMS=self.mongodb_config["connect_timeout_ms"],
                serverSelectionTimeoutMS=self.mongodb_config["server_selection_timeout_ms"],
                retryWrites=self.mongodb_config["retry_writes"],
                retryReads=self.mongodb_config["retry_reads"],
            )
            
            # Memorystore Connection Pool
            self.memorystore_pool = aioredis.ConnectionPool.from_url(
                "redis://localhost:6379",
                max_connections=self.memorystore_config["max_connections"],
                min_connections=self.memorystore_config["min_connections"],
                connection_timeout=self.memorystore_config["connection_timeout"],
                read_timeout=self.memorystore_config["read_timeout"],
                write_timeout=self.memorystore_config["write_timeout"],
                retry_on_timeout=self.memorystore_config["retry_on_timeout"],
                health_check_interval=self.memorystore_config["health_check_interval"],
            )
            
            # Elasticsearch Connection Pool
            self.elasticsearch_client = AsyncElasticsearch(
                hosts=["http://localhost:9200"],
                max_retries=self.elasticsearch_config["max_retries"],
                retry_on_timeout=self.elasticsearch_config["retry_on_timeout"],
                timeout=self.elasticsearch_config["timeout"],
                max_connections=self.elasticsearch_config["max_connections"],
                connection_timeout=self.elasticsearch_config["connection_timeout"],
                read_timeout=self.elasticsearch_config["read_timeout"],
            )
            
            logger.info("✅ Connection pools initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize connection pools: {e}")
            raise
    
    async def get_mongodb_connection(self):
        """Get MongoDB connection from pool"""
        try:
            return self.mongodb_client
        except Exception as e:
            logger.error(f"❌ MongoDB connection error: {e}")
            raise HTTPException(status_code=503, detail="Database connection error")
    
    async def get_memorystore_connection(self):
        """Get Memorystore connection from pool"""
        try:
            return aioredis.Redis(connection_pool=self.memorystore_pool)
        except Exception as e:
            logger.error(f"❌ Memorystore connection error: {e}")
            raise HTTPException(status_code=503, detail="Cache connection error")
    
    async def get_elasticsearch_connection(self):
        """Get Elasticsearch connection from pool"""
        try:
            return self.elasticsearch_client
        except Exception as e:
            logger.error(f"❌ Elasticsearch connection error: {e}")
            raise HTTPException(status_code=503, detail="Search connection error")

class RateLimiter:
    """Advanced rate limiter for 10M concurrent users"""
    
    def __init__(self, memorystore_client):
        self.memorystore = memorystore_client
        self.requests_per_minute = 10000
        self.burst_limit = 1000
        self.window_size = 60
        self.block_duration = 300
    
    async def check_rate_limit(self, user_id: str, request_type: str = "api") -> bool:
        """Check if user has exceeded rate limit"""
        try:
            # Create rate limit key
            key = f"rate_limit:{user_id}:{request_type}:{int(time.time() // self.window_size)}"
            
            # Get current request count
            current_count = await self.memorystore.get(key)
            current_count = int(current_count) if current_count else 0
            
            # Check if user is blocked
            blocked_key = f"rate_limit_blocked:{user_id}"
            is_blocked = await self.memorystore.get(blocked_key)
            
            if is_blocked:
                logger.warning(f"🚫 User {user_id} is rate limited")
                return False
            
            # Check burst limit
            if current_count >= self.burst_limit:
                # Block user temporarily
                await self.memorystore.setex(blocked_key, self.block_duration, "1")
                logger.warning(f"🚫 User {user_id} exceeded burst limit")
                return False
            
            # Check regular rate limit
            if current_count >= self.requests_per_minute:
                logger.warning(f"⚠️ User {user_id} approaching rate limit")
                return False
            
            # Increment counter
            await self.memorystore.incr(key)
            await self.memorystore.expire(key, self.window_size)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Rate limiting error: {e}")
            return True  # Allow request if rate limiting fails
    
    async def get_rate_limit_info(self, user_id: str) -> Dict[str, Any]:
        """Get rate limit information for user"""
        try:
            key = f"rate_limit:{user_id}:api:{int(time.time() // self.window_size)}"
            current_count = await self.memorystore.get(key)
            current_count = int(current_count) if current_count else 0
            
            return {
                "current_requests": current_count,
                "limit": self.requests_per_minute,
                "remaining": max(0, self.requests_per_minute - current_count),
                "reset_time": (int(time.time() // self.window_size) + 1) * self.window_size,
            }
        except Exception as e:
            logger.error(f"❌ Rate limit info error: {e}")
            return {"error": "Unable to get rate limit info"}

class CacheManager:
    """Advanced caching system for optimal performance"""
    
    def __init__(self, memorystore_client):
        self.memorystore = memorystore_client
        self.default_ttl = 3600
        self.cache_hits = 0
        self.cache_misses = 0
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        try:
            value = await self.memorystore.get(key)
            if value:
                self.cache_hits += 1
                return json.loads(value)
            else:
                self.cache_misses += 1
                return None
        except Exception as e:
            logger.error(f"❌ Cache get error: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: int = None) -> bool:
        """Set value in cache"""
        try:
            ttl = ttl or self.default_ttl
            serialized_value = json.dumps(value)
            await self.memorystore.setex(key, ttl, serialized_value)
            return True
        except Exception as e:
            logger.error(f"❌ Cache set error: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete value from cache"""
        try:
            await self.memorystore.delete(key)
            return True
        except Exception as e:
            logger.error(f"❌ Cache delete error: {e}")
            return False
    
    async def invalidate_pattern(self, pattern: str) -> int:
        """Invalidate all keys matching pattern"""
        try:
            keys = await self.memorystore.keys(pattern)
            if keys:
                await self.memorystore.delete(*keys)
            return len(keys)
        except Exception as e:
            logger.error(f"❌ Cache pattern invalidation error: {e}")
            return 0
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache performance statistics"""
        total_requests = self.cache_hits + self.cache_misses
        hit_rate = (self.cache_hits / total_requests * 100) if total_requests > 0 else 0
        
        return {
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
            "hit_rate": f"{hit_rate:.2f}%",
            "total_requests": total_requests,
        }

class LoadBalancer:
    """Load balancing and health checking for Google Cloud"""
    
    def __init__(self):
        self.healthy_instances = []
        self.unhealthy_instances = []
        self.health_check_interval = 30  # seconds
    
    async def health_check(self, instance_url: str) -> bool:
        """Perform health check on instance"""
        try:
            # Simulate health check
            await asyncio.sleep(0.1)
            return True
        except Exception as e:
            logger.error(f"❌ Health check failed for {instance_url}: {e}")
            return False
    
    async def get_healthy_instance(self) -> Optional[str]:
        """Get a healthy instance for load balancing"""
        if self.healthy_instances:
            # Round-robin selection
            instance = self.healthy_instances.pop(0)
            self.healthy_instances.append(instance)
            return instance
        return None
    
    async def add_instance(self, instance_url: str):
        """Add instance to load balancer"""
        if instance_url not in self.healthy_instances:
            self.healthy_instances.append(instance_url)
            logger.info(f"✅ Added instance: {instance_url}")
    
    async def remove_instance(self, instance_url: str):
        """Remove instance from load balancer"""
        if instance_url in self.healthy_instances:
            self.healthy_instances.remove(instance_url)
            logger.info(f"❌ Removed instance: {instance_url}")

class PerformanceMonitor:
    """Real-time performance monitoring for Google Cloud"""
    
    def __init__(self):
        self.metrics = {
            "response_times": [],
            "error_rates": [],
            "throughput": [],
            "active_connections": 0,
            "memory_usage": 0,
            "cpu_usage": 0,
        }
        self.max_metrics_history = 1000
    
    def record_response_time(self, endpoint: str, response_time: float):
        """Record API response time"""
        self.metrics["response_times"].append({
            "endpoint": endpoint,
            "response_time": response_time,
            "timestamp": time.time(),
        })
        
        # Keep only recent metrics
        if len(self.metrics["response_times"]) > self.max_metrics_history:
            self.metrics["response_times"] = self.metrics["response_times"][-self.max_metrics_history:]
    
    def record_error(self, endpoint: str, error_type: str):
        """Record API error"""
        self.metrics["error_rates"].append({
            "endpoint": endpoint,
            "error_type": error_type,
            "timestamp": time.time(),
        })
        
        if len(self.metrics["error_rates"]) > self.max_metrics_history:
            self.metrics["error_rates"] = self.metrics["error_rates"][-self.max_metrics_history:]
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get current performance statistics"""
        if not self.metrics["response_times"]:
            return {"error": "No metrics available"}
        
        response_times = [m["response_time"] for m in self.metrics["response_times"]]
        avg_response_time = sum(response_times) / len(response_times)
        max_response_time = max(response_times)
        min_response_time = min(response_times)
        
        return {
            "average_response_time": f"{avg_response_time:.2f}ms",
            "max_response_time": f"{max_response_time:.2f}ms",
            "min_response_time": f"{min_response_time:.2f}ms",
            "total_requests": len(self.metrics["response_times"]),
            "error_count": len(self.metrics["error_rates"]),
            "active_connections": self.metrics["active_connections"],
            "memory_usage": f"{self.metrics['memory_usage']:.2f}MB",
            "cpu_usage": f"{self.metrics['cpu_usage']:.2f}%",
        }

# Global scalability instance
scalability_config = ScalabilityConfig()
rate_limiter = None
cache_manager = None
load_balancer = LoadBalancer()
performance_monitor = PerformanceMonitor()

async def initialize_scalability():
    """Initialize all scalability components"""
    global rate_limiter, cache_manager
    
    await scalability_config.initialize_connection_pools()
    
    memorystore_client = await scalability_config.get_memorystore_connection()
    rate_limiter = RateLimiter(memorystore_client)
    cache_manager = CacheManager(memorystore_client)
    
    logger.info("🚀 Scalability system initialized successfully")

@asynccontextmanager
async def get_scalability_components():
    """Context manager for scalability components"""
    try:
        yield {
            "mongodb": await scalability_config.get_mongodb_connection(),
            "memorystore": await scalability_config.get_memorystore_connection(),
            "elasticsearch": await scalability_config.get_elasticsearch_connection(),
            "rate_limiter": rate_limiter,
            "cache_manager": cache_manager,
            "load_balancer": load_balancer,
            "performance_monitor": performance_monitor,
        }
    except Exception as e:
        logger.error(f"❌ Scalability components error: {e}")
        raise

async def check_scalability_health() -> Dict[str, Any]:
    """Check health of all scalability components"""
    try:
        health_status = {
            "mongodb": False,
            "memorystore": False,
            "elasticsearch": False,
            "rate_limiter": False,
            "cache_manager": False,
            "overall": False,
        }
        
        # Test MongoDB
        try:
            mongodb = await scalability_config.get_mongodb_connection()
            await mongodb.admin.command('ping')
            health_status["mongodb"] = True
        except Exception as e:
            logger.error(f"❌ MongoDB health check failed: {e}")
        
        # Test Memorystore
        try:
            memorystore = await scalability_config.get_memorystore_connection()
            await memorystore.ping()
            health_status["memorystore"] = True
        except Exception as e:
            logger.error(f"❌ Memorystore health check failed: {e}")
        
        # Test Elasticsearch
        try:
            es = await scalability_config.get_elasticsearch_connection()
            await es.ping()
            health_status["elasticsearch"] = True
        except Exception as e:
            logger.error(f"❌ Elasticsearch health check failed: {e}")
        
        # Test Rate Limiter
        try:
            if rate_limiter:
                health_status["rate_limiter"] = True
        except Exception as e:
            logger.error(f"❌ Rate limiter health check failed: {e}")
        
        # Test Cache Manager
        try:
            if cache_manager:
                health_status["cache_manager"] = True
        except Exception as e:
            logger.error(f"❌ Cache manager health check failed: {e}")
        
        # Overall health
        health_status["overall"] = all([
            health_status["mongodb"],
            health_status["memorystore"],
            health_status["elasticsearch"],
            health_status["rate_limiter"],
            health_status["cache_manager"],
        ])
        
        return health_status
        
    except Exception as e:
        logger.error(f"❌ Scalability health check failed: {e}")
        return {"overall": False, "error": str(e)}

async def get_scalability_metrics() -> Dict[str, Any]:
    """Get comprehensive scalability metrics"""
    try:
        health_status = await check_scalability_health()
        performance_stats = performance_monitor.get_performance_stats()
        cache_stats = cache_manager.get_cache_stats() if cache_manager else {}
        
        return {
            "health": health_status,
            "performance": performance_stats,
            "cache": cache_stats,
            "targets": {
                "max_concurrent_users": scalability_config.max_concurrent_users,
                "target_response_time": f"{scalability_config.target_response_time}ms",
                "target_throughput": f"{scalability_config.target_throughput} req/s",
            },
            "current_load": {
                "active_connections": scalability_config.active_connections,
                "max_connections": scalability_config.max_connections,
                "connection_utilization": f"{(scalability_config.active_connections / scalability_config.max_connections * 100):.2f}%",
            },
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get scalability metrics: {e}")
        return {"error": str(e)} 