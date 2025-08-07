"""
Unified Search Service
Handles concurrent searches across multiple data sources:
- External AI Providers
- Local Systems
- Cloud Systems  
- Web Ingestion
"""

import asyncio
import logging
import time
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import threading

# Import existing services
from app.services.advanced_rag_core import AdvancedRAGService
from app.services.multi_provider_ai import MultiProviderAIManager
from app.services.verified_web_ingestion_service import VerifiedWebIngestionService
from app.services.content_verification_service import ContentVerificationService
from app.services.web_document_ingestion_service import WebDocumentIngestionService

logger = logging.getLogger(__name__)

@dataclass
class SearchSource:
    """Configuration for a search source"""
    name: str
    type: str  # 'local', 'cloud', 'web', 'ai_provider'
    enabled: bool = True
    priority: int = 1  # Higher number = higher priority
    timeout: float = 30.0
    max_results: int = 10
    weight: float = 1.0  # Weight for result ranking

@dataclass
class SearchResult:
    """Result from a search source"""
    source_name: str
    source_type: str
    content: str
    url: Optional[str] = None
    title: Optional[str] = None
    confidence_score: float = 0.0
    relevance_score: float = 0.0
    processing_time: float = 0.0
    metadata: Dict[str, Any] = None
    verification_status: Optional[str] = None

@dataclass
class UnifiedSearchQuery:
    """Query for unified search"""
    query: str
    sources: List[str] = None  # Specific sources to search
    max_results_per_source: int = 10
    total_max_results: int = 50
    timeout: float = 60.0
    enable_verification: bool = True
    enable_reranking: bool = True
    language: str = "en"
    user_id: Optional[str] = None
    session_id: Optional[str] = None

@dataclass
class UnifiedSearchResponse:
    """Response from unified search"""
    query: str
    results: List[SearchResult]
    total_results: int
    sources_searched: List[str]
    sources_failed: List[str]
    processing_time: float
    verification_stats: Dict[str, Any]
    ranking_stats: Dict[str, Any]
    timestamp: datetime

class UnifiedSearchService:
    """
    Unified search service that searches across multiple data sources concurrently
    """
    
    def __init__(self):
        # Initialize search sources
        self.search_sources = {
            # Local RAG System
            "local_rag": SearchSource(
                name="local_rag",
                type="local",
                enabled=True,
                priority=1,
                timeout=30.0,
                max_results=20,
                weight=1.0
            ),
            
            # Cloud Storage
            "cloud_storage": SearchSource(
                name="cloud_storage", 
                type="cloud",
                enabled=True,
                priority=2,
                timeout=45.0,
                max_results=15,
                weight=0.9
            ),
            
            # Web Ingestion (Verified)
            "web_ingestion": SearchSource(
                name="web_ingestion",
                type="web", 
                enabled=True,
                priority=3,
                timeout=60.0,
                max_results=10,
                weight=0.8
            ),
            
            # External AI Providers
            "ai_providers": SearchSource(
                name="ai_providers",
                type="ai_provider",
                enabled=True,
                priority=4,
                timeout=40.0,
                max_results=5,
                weight=0.7
            )
        }
        
        # Initialize services
        self.rag_service = AdvancedRAGService()
        self.ai_manager = MultiProviderAIManager()
        self.web_ingestion_service = VerifiedWebIngestionService()
        self.verification_service = ContentVerificationService()
        
        # Concurrency control
        self.executor = ThreadPoolExecutor(max_workers=10)
        self.process_executor = ProcessPoolExecutor(max_workers=4)
        self.lock = threading.RLock()
        
        # Statistics
        self.stats = {
            "total_searches": 0,
            "successful_searches": 0,
            "failed_searches": 0,
            "average_processing_time": 0.0,
            "source_performance": {},
            "cache_hits": 0,
            "cache_misses": 0
        }
        
        # Cache for search results
        self.search_cache = {}
        self.cache_size_limit = 1000
        
        logger.info("Unified Search Service initialized")
    
    async def search(self, search_query: UnifiedSearchQuery) -> UnifiedSearchResponse:
        """
        Perform unified search across all enabled sources
        """
        start_time = time.time()
        
        try:
            logger.info(f"Starting unified search: {search_query.query}")
            
            # Determine which sources to search
            sources_to_search = self._get_sources_to_search(search_query.sources)
            
            # Create search tasks for each source
            search_tasks = []
            for source_name in sources_to_search:
                source_config = self.search_sources[source_name]
                if source_config.enabled:
                    task = self._search_source(search_query, source_config)
                    search_tasks.append((source_name, task))
            
            # Execute all searches concurrently
            logger.info(f"Executing {len(search_tasks)} concurrent searches")
            search_results = await asyncio.gather(
                *[task for _, task in search_tasks],
                return_exceptions=True
            )
            
            # Process results
            all_results = []
            sources_searched = []
            sources_failed = []
            
            for i, (source_name, _) in enumerate(search_tasks):
                result = search_results[i]
                
                if isinstance(result, Exception):
                    logger.error(f"Search failed for {source_name}: {str(result)}")
                    sources_failed.append(source_name)
                else:
                    sources_searched.append(source_name)
                    all_results.extend(result)
            
            # Verify results if enabled
            if search_query.enable_verification:
                all_results = await self._verify_results(all_results)
            
            # Rerank results if enabled
            if search_query.enable_reranking:
                all_results = await self._rerank_results(search_query.query, all_results)
            
            # Limit total results
            final_results = all_results[:search_query.total_max_results]
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Update statistics
            self._update_statistics(processing_time, sources_searched, sources_failed)
            
            # Create response
            response = UnifiedSearchResponse(
                query=search_query.query,
                results=final_results,
                total_results=len(final_results),
                sources_searched=sources_searched,
                sources_failed=sources_failed,
                processing_time=processing_time,
                verification_stats=self._get_verification_stats(all_results),
                ranking_stats=self._get_ranking_stats(final_results),
                timestamp=datetime.now()
            )
            
            logger.info(f"Unified search completed: {len(final_results)} results in {processing_time:.2f}s")
            return response
            
        except Exception as e:
            logger.error(f"Unified search failed: {str(e)}")
            raise
    
    async def _search_source(self, search_query: UnifiedSearchQuery, source_config: SearchSource) -> List[SearchResult]:
        """
        Search a specific source
        """
        start_time = time.time()
        
        try:
            if source_config.type == "local":
                return await self._search_local_rag(search_query, source_config)
            elif source_config.type == "cloud":
                return await self._search_cloud_storage(search_query, source_config)
            elif source_config.type == "web":
                return await self._search_web_ingestion(search_query, source_config)
            elif source_config.type == "ai_provider":
                return await self._search_ai_providers(search_query, source_config)
            else:
                logger.warning(f"Unknown source type: {source_config.type}")
                return []
                
        except Exception as e:
            logger.error(f"Search failed for {source_config.name}: {str(e)}")
            return []
    
    async def _search_local_rag(self, search_query: UnifiedSearchQuery, source_config: SearchSource) -> List[SearchResult]:
        """Search local RAG system"""
        try:
            # Use the advanced RAG service
            from app.services.advanced_rag_core import AdvancedRAGQuery
            
            rag_query = AdvancedRAGQuery(
                query=search_query.query,
                max_results=source_config.max_results,
                similarity_threshold=0.7,
                enable_reranking=True
            )
            
            rag_response = await self.rag_service.query(rag_query)
            
            results = []
            for chunk in rag_response.retrieved_chunks:
                result = SearchResult(
                    source_name=source_config.name,
                    source_type=source_config.type,
                    content=chunk.content,
                    url=chunk.source_path,
                    title=chunk.metadata.get("title", ""),
                    confidence_score=rag_response.confidence_score,
                    relevance_score=chunk.similarity_score,
                    processing_time=rag_response.processing_time_ms / 1000,
                    metadata=chunk.metadata,
                    verification_status="verified"  # Local content is pre-verified
                )
                results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Local RAG search failed: {str(e)}")
            return []
    
    async def _search_cloud_storage(self, search_query: UnifiedSearchQuery, source_config: SearchSource) -> List[SearchResult]:
        """Search cloud storage systems"""
        try:
            # This would integrate with cloud storage APIs
            # For now, we'll simulate cloud storage search
            
            # Simulate cloud storage search
            await asyncio.sleep(0.5)  # Simulate network delay
            
            # Mock results from cloud storage
            cloud_results = [
                SearchResult(
                    source_name=source_config.name,
                    source_type=source_config.type,
                    content=f"Cloud storage result for: {search_query.query}",
                    url="https://cloud-storage.example.com/doc1",
                    title="Cloud Document 1",
                    confidence_score=0.8,
                    relevance_score=0.75,
                    processing_time=0.5,
                    metadata={"storage_type": "s3", "bucket": "documents"},
                    verification_status="pending"
                ),
                SearchResult(
                    source_name=source_config.name,
                    source_type=source_config.type,
                    content=f"Another cloud result: {search_query.query}",
                    url="https://cloud-storage.example.com/doc2", 
                    title="Cloud Document 2",
                    confidence_score=0.7,
                    relevance_score=0.65,
                    processing_time=0.5,
                    metadata={"storage_type": "gcs", "bucket": "archive"},
                    verification_status="pending"
                )
            ]
            
            return cloud_results[:source_config.max_results]
            
        except Exception as e:
            logger.error(f"Cloud storage search failed: {str(e)}")
            return []
    
    async def _search_web_ingestion(self, search_query: UnifiedSearchQuery, source_config: SearchSource) -> List[SearchResult]:
        """Search web ingestion system"""
        try:
            # Search through previously ingested web documents
            # This would query the web ingestion service's knowledge base
            
            # For now, we'll simulate web search
            await asyncio.sleep(1.0)  # Simulate web search delay
            
            # Mock web results
            web_results = [
                SearchResult(
                    source_name=source_config.name,
                    source_type=source_config.type,
                    content=f"Web search result for: {search_query.query}",
                    url="https://example.com/article1",
                    title="Web Article 1",
                    confidence_score=0.85,
                    relevance_score=0.8,
                    processing_time=1.0,
                    metadata={"domain": "example.com", "content_type": "article"},
                    verification_status="verified"
                ),
                SearchResult(
                    source_name=source_config.name,
                    source_type=source_config.type,
                    content=f"Another web result: {search_query.query}",
                    url="https://docs.example.com/page1",
                    title="Documentation Page",
                    confidence_score=0.9,
                    relevance_score=0.85,
                    processing_time=1.0,
                    metadata={"domain": "docs.example.com", "content_type": "documentation"},
                    verification_status="verified"
                )
            ]
            
            return web_results[:source_config.max_results]
            
        except Exception as e:
            logger.error(f"Web ingestion search failed: {str(e)}")
            return []
    
    async def _search_ai_providers(self, search_query: UnifiedSearchQuery, source_config: SearchSource) -> List[SearchResult]:
        """Search external AI providers"""
        try:
            # Use the multi-provider AI manager
            ai_response = await self.ai_manager.generate_response(
                prompt=search_query.query,
                model_type="chat",
                context={"search_type": "information_retrieval"},
                language=search_query.language,
                user_id=search_query.user_id,
                use_ensemble=True
            )
            
            # Convert AI response to search result
            result = SearchResult(
                source_name=source_config.name,
                source_type=source_config.type,
                content=ai_response.content,
                url=None,
                title=f"AI Provider Response",
                confidence_score=ai_response.confidence_score,
                relevance_score=0.9,  # AI responses are typically highly relevant
                processing_time=ai_response.processing_time_ms / 1000,
                metadata={
                    "provider": ai_response.provider,
                    "model": ai_response.model,
                    "response_type": "ai_generated"
                },
                verification_status="ai_generated"
            )
            
            return [result]
            
        except Exception as e:
            logger.error(f"AI provider search failed: {str(e)}")
            return []
    
    async def _verify_results(self, results: List[SearchResult]) -> List[SearchResult]:
        """Verify search results for authenticity"""
        try:
            verification_tasks = []
            
            for result in results:
                if result.verification_status != "verified":
                    task = self._verify_single_result(result)
                    verification_tasks.append((result, task))
                else:
                    verification_tasks.append((result, None))
            
            # Execute verification tasks
            for result, task in verification_tasks:
                if task is not None:
                    try:
                        verification_result = await task
                        result.verification_status = "verified" if verification_result.is_authentic else "failed"
                        result.confidence_score = verification_result.confidence_score
                    except Exception as e:
                        logger.error(f"Verification failed for {result.source_name}: {str(e)}")
                        result.verification_status = "verification_failed"
            
            # Filter out failed verifications
            verified_results = [r for r in results if r.verification_status != "failed"]
            
            return verified_results
            
        except Exception as e:
            logger.error(f"Result verification failed: {str(e)}")
            return results
    
    async def _verify_single_result(self, result: SearchResult):
        """Verify a single search result"""
        try:
            verification_result = await self.verification_service.verify_content_authenticity(
                content=result.content,
                source_url=result.url or "unknown",
                content_type="text"
            )
            return verification_result
        except Exception as e:
            logger.error(f"Single result verification failed: {str(e)}")
            raise
    
    async def _rerank_results(self, query: str, results: List[SearchResult]) -> List[SearchResult]:
        """Rerank search results based on relevance and quality"""
        try:
            # Calculate combined scores
            for result in results:
                # Combine relevance, confidence, and source weight
                source_weight = self.search_sources[result.source_name].weight
                combined_score = (
                    result.relevance_score * 0.4 +
                    result.confidence_score * 0.4 +
                    source_weight * 0.2
                )
                result.relevance_score = combined_score
            
            # Sort by combined score
            results.sort(key=lambda x: x.relevance_score, reverse=True)
            
            return results
            
        except Exception as e:
            logger.error(f"Result reranking failed: {str(e)}")
            return results
    
    def _get_sources_to_search(self, requested_sources: List[str] = None) -> List[str]:
        """Get list of sources to search"""
        if requested_sources:
            # Return only requested sources that are enabled
            return [s for s in requested_sources if s in self.search_sources and self.search_sources[s].enabled]
        else:
            # Return all enabled sources, sorted by priority
            enabled_sources = [s for s in self.search_sources if self.search_sources[s].enabled]
            return sorted(enabled_sources, key=lambda s: self.search_sources[s].priority, reverse=True)
    
    def _update_statistics(self, processing_time: float, sources_searched: List[str], sources_failed: List[str]):
        """Update search statistics"""
        self.stats["total_searches"] += 1
        self.stats["successful_searches"] += len(sources_searched)
        self.stats["failed_searches"] += len(sources_failed)
        
        # Update average processing time
        current_avg = self.stats["average_processing_time"]
        total_searches = self.stats["total_searches"]
        
        if total_searches == 1:
            self.stats["average_processing_time"] = processing_time
        else:
            self.stats["average_processing_time"] = (
                (current_avg * (total_searches - 1) + processing_time) / total_searches
            )
        
        # Update source performance
        for source in sources_searched:
            if source not in self.stats["source_performance"]:
                self.stats["source_performance"][source] = {"success": 0, "failed": 0, "avg_time": 0}
            self.stats["source_performance"][source]["success"] += 1
    
    def _get_verification_stats(self, results: List[SearchResult]) -> Dict[str, Any]:
        """Get verification statistics"""
        verification_statuses = [r.verification_status for r in results]
        
        return {
            "total_results": len(results),
            "verified": verification_statuses.count("verified"),
            "failed": verification_statuses.count("failed"),
            "pending": verification_statuses.count("pending"),
            "verification_failed": verification_statuses.count("verification_failed"),
            "ai_generated": verification_statuses.count("ai_generated")
        }
    
    def _get_ranking_stats(self, results: List[SearchResult]) -> Dict[str, Any]:
        """Get ranking statistics"""
        if not results:
            return {}
        
        relevance_scores = [r.relevance_score for r in results]
        confidence_scores = [r.confidence_score for r in results]
        
        return {
            "total_results": len(results),
            "avg_relevance_score": sum(relevance_scores) / len(relevance_scores),
            "avg_confidence_score": sum(confidence_scores) / len(confidence_scores),
            "max_relevance_score": max(relevance_scores),
            "min_relevance_score": min(relevance_scores),
            "source_distribution": self._get_source_distribution(results)
        }
    
    def _get_source_distribution(self, results: List[SearchResult]) -> Dict[str, int]:
        """Get distribution of results by source"""
        distribution = {}
        for result in results:
            source = result.source_name
            distribution[source] = distribution.get(source, 0) + 1
        return distribution
    
    async def get_search_statistics(self) -> Dict[str, Any]:
        """Get comprehensive search statistics"""
        return {
            **self.stats,
            "enabled_sources": [s for s in self.search_sources if self.search_sources[s].enabled],
            "source_configs": {name: {
                "type": config.type,
                "priority": config.priority,
                "weight": config.weight,
                "timeout": config.timeout
            } for name, config in self.search_sources.items()}
        }
    
    async def update_source_config(self, source_name: str, config_updates: Dict[str, Any]):
        """Update configuration for a search source"""
        if source_name in self.search_sources:
            source_config = self.search_sources[source_name]
            
            for key, value in config_updates.items():
                if hasattr(source_config, key):
                    setattr(source_config, key, value)
            
            logger.info(f"Updated configuration for {source_name}: {config_updates}")
    
    async def enable_source(self, source_name: str, enabled: bool = True):
        """Enable or disable a search source"""
        if source_name in self.search_sources:
            self.search_sources[source_name].enabled = enabled
            logger.info(f"{'Enabled' if enabled else 'Disabled'} search source: {source_name}")
    
    async def close(self):
        """Clean up resources"""
        self.executor.shutdown(wait=True)
        self.process_executor.shutdown(wait=True)

# Convenience functions
async def unified_search(query: str, sources: List[str] = None, max_results: int = 50) -> UnifiedSearchResponse:
    """Convenience function for unified search"""
    service = UnifiedSearchService()
    try:
        search_query = UnifiedSearchQuery(
            query=query,
            sources=sources,
            total_max_results=max_results
        )
        result = await service.search(search_query)
        return result
    finally:
        await service.close()

async def search_multiple_queries(queries: List[str], sources: List[str] = None) -> List[UnifiedSearchResponse]:
    """Search multiple queries concurrently"""
    service = UnifiedSearchService()
    try:
        search_tasks = []
        for query in queries:
            search_query = UnifiedSearchQuery(query=query, sources=sources)
            task = service.search(search_query)
            search_tasks.append(task)
        
        results = await asyncio.gather(*search_tasks, return_exceptions=True)
        
        # Handle exceptions
        valid_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Search failed for query {i}: {str(result)}")
            else:
                valid_results.append(result)
        
        return valid_results
    finally:
        await service.close() 