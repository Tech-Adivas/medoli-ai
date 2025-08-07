"""
Enhanced Cache Service - Advanced Caching with Similarity Matching
Supports intelligent caching, similar query detection, and performance optimization
"""

from typing import Dict, Optional, List, Tuple, Any
import time
import json
import hashlib
import asyncio
from datetime import datetime, timedelta
import numpy as np
from dataclasses import dataclass, asdict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import redis
import structlog
import pickle
from collections import defaultdict

logger = structlog.get_logger()

@dataclass
class CacheEntry:
    query: str
    result: Dict[str, Any]
    timestamp: float
    provider_scores: Dict[str, float]
    confidence: float
    ttl: int  # Time to live in seconds
    access_count: int = 0
    last_accessed: float = None
    tags: List[str] = None
    
    def __post_init__(self):
        if self.last_accessed is None:
            self.last_accessed = time.time()
        if self.tags is None:
            self.tags = []

class QuerySimilarity:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.query_vectors = {}
        self.fitted = False

    def add_query(self, query: str, cache_key: str):
        """Add a new query to the similarity index"""
        if not self.fitted:
            # First query - initialize
            self.query_vectors[cache_key] = query
            if len(self.query_vectors) >= 2:
                self._refit_vectorizer()
        else:
            self.query_vectors[cache_key] = query
            if len(self.query_vectors) % 10 == 0:  # Refit every 10 queries
                self._refit_vectorizer()

    def find_similar(self, query: str, threshold: float = 0.85) -> List[Tuple[str, float]]:
        """Find similar queries above the threshold"""
        if not self.fitted or not self.query_vectors:
            return []

        try:
            # Transform the new query
            query_vector = self.vectorizer.transform([query])
            
            # Transform all cached queries
            cached_queries = list(self.query_vectors.values())
            cached_vectors = self.vectorizer.transform(cached_queries)
            
            # Calculate similarities
            similarities = cosine_similarity(query_vector, cached_vectors)[0]
            
            # Find matches above threshold
            similar_queries = []
            for i, similarity in enumerate(similarities):
                if similarity >= threshold:
                    cache_key = list(self.query_vectors.keys())[i]
                    similar_queries.append((cache_key, similarity))
            
            # Sort by similarity (highest first)
            similar_queries.sort(key=lambda x: x[1], reverse=True)
            return similar_queries
            
        except Exception as e:
            logger.error(f"Similarity search failed: {str(e)}")
            return []

    def _refit_vectorizer(self):
        """Refit the vectorizer with all queries"""
        try:
            queries = list(self.query_vectors.values())
            if len(queries) >= 2:
                self.vectorizer.fit(queries)
                self.fitted = True
        except Exception as e:
            logger.error(f"Vectorizer refit failed: {str(e)}")

class EnhancedCacheService:
    def __init__(self, redis_client: Optional[redis.Redis] = None):
        self.redis = redis_client
        self.default_ttl = 3600  # 1 hour default
        self.similarity_engine = QuerySimilarity()
        
        # Fallback in-memory cache for testing
        self.memory_cache = {}
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'similar_hits': 0,
            'cache_size': 0
        }
        
        # Initialize similarity engine
        self._initialize_similarity_engine()
        
        # Medical query categories for better caching
        self.medical_categories = {
            'symptoms': ['fever', 'cough', 'headache', 'pain', 'fatigue'],
            'diagnosis': ['diagnosis', 'condition', 'disease', 'syndrome'],
            'treatment': ['treatment', 'medication', 'therapy', 'surgery'],
            'prevention': ['prevention', 'vaccine', 'screening', 'checkup']
        }
    
    def _initialize_similarity_engine(self):
        """Initialize the similarity engine"""
        self.similarity_engine = QuerySimilarity()
    
    async def get_cached_result(
        self,
        query: str,
        context: Dict = None,
        use_similarity: bool = True
    ) -> Optional[Dict[str, Any]]:
        """Get cached result for query"""
        try:
            cache_key = self._generate_cache_key(query, context)
            
            # Try exact match first
            cached_entry = await self._get_from_redis(cache_key)
            
            if cached_entry:
                # Cache hit
                self.cache_stats['hits'] += 1
                await self._update_access_stats(cache_key, cached_entry)
                return self._process_cache_hit(cached_entry)

            # Try similarity matching if enabled
            if use_similarity:
                similar_result = await self._find_similar_query(query, context)
                if similar_result:
                    self.cache_stats['similar_hits'] += 1
                    return similar_result

            # Cache miss
            self.cache_stats['misses'] += 1
            return None

        except Exception as e:
            logger.error(f"Cache get error: {str(e)}")
            self.cache_stats['misses'] += 1
            return None

    async def store_result(
        self,
        query: str,
        result: Dict[str, Any],
        context: Dict = None,
        provider_scores: Dict[str, float] = None,
        ttl: int = None,
        tags: List[str] = None
    ) -> bool:
        """Store result in cache"""
        try:
            cache_key = self._generate_cache_key(query, context)
            
            # Ensure result is a dictionary
            if not isinstance(result, dict):
                result = {"data": result}
            
            # Create cache entry
            entry = CacheEntry(
                query=query,
                result=result,
                timestamp=time.time(),
                provider_scores=provider_scores or {},
                confidence=result.get('confidence', 1.0) if isinstance(result, dict) else 1.0,
                ttl=ttl or self.default_ttl,
                tags=tags or self._generate_tags(query)
            )
            
            # Store in cache
            success = await self._store_in_redis(cache_key, entry, entry.ttl)
            
            if success:
                # Add to similarity engine
                self.similarity_engine.add_query(query, cache_key)
                self.cache_stats['sets'] += 1
                self.cache_stats['cache_size'] = len(self.memory_cache) if not self.redis else 0
            
            return success

        except Exception as e:
            logger.error(f"Cache store error: {str(e)}")
            return False

    async def _find_similar_query(
        self,
        query: str,
        context: Dict = None
    ) -> Optional[Dict[str, Any]]:
        """Find similar queries using TF-IDF similarity"""
        try:
            # Find similar queries
            similar_queries = self.similarity_engine.find_similar(
                query, 
                threshold=self.similarity_threshold
            )
            
            if not similar_queries:
                return None

            # Get the most similar cached result
            best_match_key, similarity = similar_queries[0]
            cached_entry = await self._get_from_redis(best_match_key)
            
            if cached_entry:
                adapted_result = self._adapt_cached_result(
                    cached_entry, 
                    query, 
                    similarity
                )
                await self._update_access_stats(best_match_key, cached_entry)
                return adapted_result

            return None

        except Exception as e:
            logger.error(f"Similar query search error: {str(e)}")
            return None

    def _adapt_cached_result(
        self,
        cached_entry: CacheEntry,
        new_query: str,
        similarity: float
    ) -> Dict[str, Any]:
        """Adapt cached result for the new query"""
        adapted_result = cached_entry.result.copy()
        
        # Adjust confidence based on similarity
        original_confidence = adapted_result.get('confidence', 1.0)
        adapted_confidence = original_confidence * similarity * 0.95
        
        adapted_result.update({
            'confidence': adapted_confidence,
            'source': 'cache_similar',
            'original_query': cached_entry.query,
            'similarity_score': similarity,
            'cache_metadata': {
                'cached_at': cached_entry.timestamp,
                'original_confidence': original_confidence,
                'adapted_confidence': adapted_confidence,
                'cache_tags': cached_entry.tags
            }
        })
        
        return adapted_result

    def _calculate_adaptive_ttl(self, query: str, result: Dict[str, Any]) -> int:
        """Calculate adaptive TTL based on query type and result confidence"""
        base_ttl = self.default_ttl
        
        # Adjust based on confidence
        confidence = result.get('confidence', 1.0)
        confidence_multiplier = 0.5 + (confidence * 0.5)  # 0.5 to 1.0
        
        # Adjust based on query type
        query_lower = query.lower()
        
        # Medical emergencies - shorter TTL
        emergency_keywords = ['emergency', 'urgent', 'severe', 'critical', 'chest pain']
        if any(keyword in query_lower for keyword in emergency_keywords):
            return int(base_ttl * 0.25 * confidence_multiplier)  # 15 minutes
        
        # General symptoms - medium TTL
        symptom_keywords = ['symptom', 'pain', 'ache', 'fever']
        if any(keyword in query_lower for keyword in symptom_keywords):
            return int(base_ttl * 0.5 * confidence_multiplier)  # 30 minutes
        
        # General medical info - longer TTL
        info_keywords = ['what is', 'information', 'about', 'definition']
        if any(keyword in query_lower for keyword in info_keywords):
            return int(base_ttl * 2 * confidence_multiplier)  # 2 hours
        
        return int(base_ttl * confidence_multiplier)

    def _generate_tags(self, query: str) -> List[str]:
        """Generate tags for query categorization"""
        try:
            tags = []
            query_lower = query.lower()
            
            # Add medical category tags
            for category, keywords in self.medical_categories.items():
                if any(keyword in query_lower for keyword in keywords):
                    tags.append(category)
            
            # Add general tags
            if '?' in query:
                tags.append('question')
                if len(query.split()) > 10:
                    tags.append('detailed')
                if any(word in query_lower for word in ['urgent', 'emergency', 'immediate']):
                    tags.append('urgent')
            
            return tags
        except Exception as e:
            logger.error(f"Tag generation failed: {str(e)}")
            return []

    def _generate_cache_key(self, query: str, context: Dict = None) -> str:
        """Generate cache key from query and context"""
        try:
            # Create a hash of the query
            query_hash = hashlib.md5(query.encode()).hexdigest()[:16]
            
            # Add context hash if provided
            if context:
                context_str = json.dumps(context, sort_keys=True)
                context_hash = hashlib.md5(context_str.encode()).hexdigest()[:8]
                return f"cache:{query_hash}:{context_hash}"
            else:
                return f"cache:{query_hash}"
        except Exception as e:
            logger.error(f"Cache key generation failed: {str(e)}")
            # Fallback to simple hash
            return f"cache:{hashlib.md5(query.encode()).hexdigest()[:16]}"

    async def _get_from_redis(self, cache_key: str) -> Optional[CacheEntry]:
        """Get entry from Redis or fallback to memory cache"""
        try:
            if self.redis and hasattr(self.redis, 'get'):
                # Try Redis first
                data = self.redis.get(cache_key)
                if data:
                    return pickle.loads(data)
                # Redis returned None, check memory cache
                if cache_key in self.memory_cache:
                    entry = self.memory_cache[cache_key]
                    # Check if expired
                    if time.time() - entry.timestamp < entry.ttl:
                        return entry
                    else:
                        # Remove expired entry
                        del self.memory_cache[cache_key]
            else:
                # Fallback to memory cache
                if cache_key in self.memory_cache:
                    entry = self.memory_cache[cache_key]
                    # Check if expired
                    if time.time() - entry.timestamp < entry.ttl:
                        return entry
                    else:
                        # Remove expired entry
                        del self.memory_cache[cache_key]
            return None
        except Exception as e:
            logger.error(f"Failed to get from cache: {str(e)}")
            # Try memory cache as fallback
            try:
                if cache_key in self.memory_cache:
                    entry = self.memory_cache[cache_key]
                    # Check if expired
                    if time.time() - entry.timestamp < entry.ttl:
                        return entry
                    else:
                        # Remove expired entry
                        del self.memory_cache[cache_key]
            except Exception as fallback_error:
                logger.error(f"Memory cache fallback also failed: {str(fallback_error)}")
            return None

    async def _store_in_redis(self, cache_key: str, entry: CacheEntry, ttl: int) -> bool:
        """Store entry in Redis or fallback to memory cache"""
        try:
            if self.redis and hasattr(self.redis, 'setex'):
                # Try Redis first
                data = pickle.dumps(entry)
                result = self.redis.setex(cache_key, ttl, data)
                # Redis setex returns True on success, but some implementations might return None
                if result is not False:  # Accept True or None as success
                    return True
                else:
                    # Redis failed, fall back to memory cache
                    self.memory_cache[cache_key] = entry
                    self.cache_stats['sets'] += 1
                    self.cache_stats['cache_size'] = len(self.memory_cache)
                    return True
            else:
                # Fallback to memory cache
                self.memory_cache[cache_key] = entry
                self.cache_stats['sets'] += 1
                self.cache_stats['cache_size'] = len(self.memory_cache)
                return True
        except Exception as e:
            logger.error(f"Failed to store in cache: {str(e)}")
            # Fallback to memory cache on error
            try:
                self.memory_cache[cache_key] = entry
                self.cache_stats['sets'] += 1
                self.cache_stats['cache_size'] = len(self.memory_cache)
                return True
            except Exception as fallback_error:
                logger.error(f"Memory cache fallback also failed: {str(fallback_error)}")
                return False

    async def _update_access_stats(
        self,
        cache_key: str,
        entry: CacheEntry
    ):
        """Update access statistics for cached entry"""
        try:
            entry.access_count += 1
            entry.last_accessed = time.time()
            
            # Update in Redis
            redis_key = f"{self.cache_prefix}{cache_key}"
            entry_data = json.dumps(asdict(entry))
            
            # Get current TTL and preserve it
            current_ttl = self.redis.ttl(redis_key)
            if current_ttl > 0:
                self.redis.setex(redis_key, current_ttl, entry_data)
            
        except Exception as e:
            logger.error(f"Access stats update error: {str(e)}")

    def _process_cache_hit(self, cached_entry: CacheEntry) -> Dict[str, Any]:
        """Process cache hit and return formatted result"""
        result = cached_entry.result.copy()
        result['source'] = 'cache_direct'
        result['cache_metadata'] = {
            'cached_at': cached_entry.timestamp,
            'access_count': cached_entry.access_count,
            'cache_tags': cached_entry.tags,
            'original_confidence': cached_entry.confidence
        }
        return result

    async def invalidate_cache(
        self,
        pattern: str = None,
        tags: List[str] = None,
        older_than: int = None
    ) -> int:
        """Invalidate cache entries based on criteria"""
        try:
            invalidated_count = 0
            
            # Handle Redis cache invalidation
            if self.redis and hasattr(self.redis, 'keys'):
                if pattern:
                    # Invalidate by pattern - check all keys
                    all_keys = self.redis.keys(f"{self.cache_prefix}*")
                    
                    for redis_key in all_keys:
                        try:
                            cached_data = self.redis.get(redis_key)
                            if cached_data:
                                entry = pickle.loads(cached_data)
                                # Check if pattern matches the original query
                                if pattern in entry.query:
                                    self.redis.delete(redis_key)
                                    invalidated_count += 1
                        except Exception as e:
                            logger.error(f"Error checking cache entry: {str(e)}")
                
                if tags or older_than:
                    # Need to check individual entries
                    all_keys = self.redis.keys(f"{self.cache_prefix}*")
                    
                    for redis_key in all_keys:
                        should_invalidate = False
                        
                        try:
                            cached_data = self.redis.get(redis_key)
                            if cached_data:
                                entry = pickle.loads(cached_data)
                                
                                # Check tags
                                if tags and any(tag in entry.tags for tag in tags):
                                    should_invalidate = True
                                
                                # Check age
                                if older_than and (time.time() - entry.timestamp) > older_than:
                                    should_invalidate = True
                                
                                if should_invalidate:
                                    self.redis.delete(redis_key)
                                    invalidated_count += 1
                        
                        except Exception as e:
                            logger.error(f"Error checking cache entry: {str(e)}")
            
            # Handle memory cache invalidation
            if self.memory_cache:
                keys_to_remove = []
                
                for cache_key, entry in self.memory_cache.items():
                    should_invalidate = False
                    
                    # Check pattern in original query
                    if pattern and pattern in entry.query:
                        should_invalidate = True
                    
                    # Check tags
                    if tags and any(tag in entry.tags for tag in tags):
                        should_invalidate = True
                    
                    # Check age
                    if older_than and (time.time() - entry.timestamp) > older_than:
                        should_invalidate = True
                    
                    if should_invalidate:
                        keys_to_remove.append(cache_key)
                
                # Remove invalidated entries
                for key in keys_to_remove:
                    del self.memory_cache[key]
                    invalidated_count += 1
            
            logger.info(f"Invalidated {invalidated_count} cache entries")
            return invalidated_count
            
        except Exception as e:
            logger.error(f"Cache invalidation error: {str(e)}")
            return 0

    async def get_cache_statistics(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics"""
        try:
            # Update cache size
            self.cache_stats['cache_size'] = self.redis.scard(f"{self.cache_prefix}queries")
            
            # Calculate hit rate
            total_requests = self.cache_stats['total_requests']
            if total_requests > 0:
                hit_rate = (self.cache_stats['hits'] + self.cache_stats['similar_hits']) / total_requests
                direct_hit_rate = self.cache_stats['hits'] / total_requests
                similar_hit_rate = self.cache_stats['similar_hits'] / total_requests
            else:
                hit_rate = direct_hit_rate = similar_hit_rate = 0
            
            return {
                **self.cache_stats,
                'hit_rate': hit_rate,
                'direct_hit_rate': direct_hit_rate,
                'similar_hit_rate': similar_hit_rate,
                'similarity_threshold': self.similarity_threshold,
                'default_ttl': self.default_ttl
            }
            
        except Exception as e:
            logger.error(f"Cache statistics error: {str(e)}")
            return self.cache_stats

    async def optimize_cache(self) -> Dict[str, Any]:
        """Optimize cache by removing least used entries"""
        try:
            optimization_stats = {
                'entries_removed': 0,
                'space_freed': 0,
                'optimization_time': time.time()
            }
            
            # Get all cache entries and their access stats
            all_keys = self.redis.smembers(f"{self.cache_prefix}queries")
            entries_with_stats = []
            
            for cache_key in all_keys:
                redis_key = f"{self.cache_prefix}{cache_key.decode()}"
                try:
                    cached_data = self.redis.get(redis_key)
                    if cached_data:
                        entry_dict = json.loads(cached_data)
                        entry = CacheEntry(**entry_dict)
                        
                        # Calculate score for removal (lower = more likely to remove)
                        age_hours = (time.time() - entry.timestamp) / 3600
                        access_frequency = entry.access_count / max(age_hours, 1)
                        confidence_factor = entry.confidence
                        
                        removal_score = access_frequency * confidence_factor
                        entries_with_stats.append((cache_key.decode(), removal_score, entry))
                
                except Exception as e:
                    logger.error(f"Error processing cache entry: {str(e)}")
            
            # Sort by removal score (lowest first)
            entries_with_stats.sort(key=lambda x: x[1])
            
            # Remove bottom 10% of entries if cache is large
            if len(entries_with_stats) > 100:
                remove_count = max(10, len(entries_with_stats) // 10)
                for i in range(remove_count):
                    cache_key, _, entry = entries_with_stats[i]
                    redis_key = f"{self.cache_prefix}{cache_key}"
                    self.redis.delete(redis_key)
                    optimization_stats['entries_removed'] += 1
            
            logger.info(f"Cache optimization completed", **optimization_stats)
            return optimization_stats
            
        except Exception as e:
            logger.error(f"Cache optimization error: {str(e)}")
            return {'error': str(e)} 
    
    # Add missing methods for test compatibility
    async def set(self, key: str, value: Any, ttl: int = None) -> bool:
        """Set cache entry with TTL"""
        try:
            # Create a proper cache entry
            entry = CacheEntry(
                query=key,
                result=value,
                timestamp=time.time(),
                provider_scores={},
                confidence=1.0,
                ttl=ttl or self.default_ttl
            )
            return await self.store_result(key, value, ttl=ttl or self.default_ttl)
        except Exception as e:
            logger.error(f"Cache set failed: {str(e)}")
            return False
    
    async def get(self, key: str) -> Optional[Any]:
        """Get cache entry"""
        try:
            result = await self.get_cached_result(key)
            if result and 'result' in result:
                return result['result']
            return result  # Return the full result if no 'result' key
        except Exception as e:
            logger.error(f"Cache get failed: {str(e)}")
            return None
    
    async def set_with_similarity(self, key: str, value: Any, ttl: int = None) -> bool:
        """Set cache entry with similarity matching"""
        return await self.store_result(key, value, ttl=ttl or self.default_ttl)
    
    async def set_bulk(self, data: Dict[str, Any]) -> bool:
        """Set multiple cache entries"""
        try:
            tasks = [self.set(key, value) for key, value in data.items()]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            return all(not isinstance(r, Exception) for r in results)
        except Exception as e:
            logger.error(f"Bulk cache set failed: {str(e)}")
            return False
    
    # Add missing methods for test compatibility
    async def get_similar(self, query: str, threshold: float = 0.8) -> List[Tuple[str, float]]:
        """Get similar queries from cache"""
        return self.similarity_engine.find_similar(query, threshold)
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return await self.get_cache_statistics()
    
    async def get_bulk(self, keys: List[str]) -> Dict[str, Any]:
        """Get multiple cache entries"""
        results = {}
        for key in keys:
            result = await self.get(key)
            if result is not None:
                results[key] = result
        return results 