"""
Unified Search API Routes
Handles concurrent searches across multiple data sources
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import asyncio
import logging
import time

# Import the unified search service
from app.services.unified_search_service import (
    UnifiedSearchService,
    UnifiedSearchQuery,
    UnifiedSearchResponse,
    SearchSource,
    unified_search,
    search_multiple_queries
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/unified-search", tags=["Unified Search"])

# Global unified search service instance
unified_search_service = None

# Pydantic models
class SearchQueryModel(BaseModel):
    query: str
    sources: Optional[List[str]] = None  # Specific sources to search
    max_results_per_source: Optional[int] = 10
    total_max_results: Optional[int] = 50
    timeout: Optional[float] = 60.0
    enable_verification: Optional[bool] = True
    enable_reranking: Optional[bool] = True
    language: Optional[str] = "en"
    user_id: Optional[str] = None
    session_id: Optional[str] = None

class MultipleSearchQueryModel(BaseModel):
    queries: List[str]
    sources: Optional[List[str]] = None
    max_results_per_source: Optional[int] = 10
    total_max_results: Optional[int] = 50
    timeout: Optional[float] = 60.0
    enable_verification: Optional[bool] = True
    enable_reranking: Optional[bool] = True
    language: Optional[str] = "en"
    user_id: Optional[str] = None
    session_id: Optional[str] = None

class SourceConfigModel(BaseModel):
    enabled: Optional[bool] = True
    priority: Optional[int] = 1
    timeout: Optional[float] = 30.0
    max_results: Optional[int] = 10
    weight: Optional[float] = 1.0

class SearchResultModel(BaseModel):
    source_name: str
    source_type: str
    content: str
    url: Optional[str] = None
    title: Optional[str] = None
    confidence_score: float
    relevance_score: float
    processing_time: float
    metadata: Optional[Dict[str, Any]] = None
    verification_status: Optional[str] = None

class UnifiedSearchResponseModel(BaseModel):
    query: str
    results: List[SearchResultModel]
    total_results: int
    sources_searched: List[str]
    sources_failed: List[str]
    processing_time: float
    verification_stats: Dict[str, Any]
    ranking_stats: Dict[str, Any]
    timestamp: str

# Initialize the unified search service
async def get_unified_search_service():
    """Get or create the unified search service instance"""
    global unified_search_service
    if unified_search_service is None:
        unified_search_service = UnifiedSearchService()
    return unified_search_service

@router.post("/search", response_model=UnifiedSearchResponseModel)
async def unified_search_endpoint(request: SearchQueryModel):
    """
    Perform unified search across all enabled data sources
    """
    try:
        service = await get_unified_search_service()
        
        # Create search query
        search_query = UnifiedSearchQuery(
            query=request.query,
            sources=request.sources,
            max_results_per_source=request.max_results_per_source,
            total_max_results=request.total_max_results,
            timeout=request.timeout,
            enable_verification=request.enable_verification,
            enable_reranking=request.enable_reranking,
            language=request.language,
            user_id=request.user_id,
            session_id=request.session_id
        )
        
        # Perform search
        response = await service.search(search_query)
        
        # Convert to response model
        return UnifiedSearchResponseModel(
            query=response.query,
            results=[
                SearchResultModel(
                    source_name=result.source_name,
                    source_type=result.source_type,
                    content=result.content,
                    url=result.url,
                    title=result.title,
                    confidence_score=result.confidence_score,
                    relevance_score=result.relevance_score,
                    processing_time=result.processing_time,
                    metadata=result.metadata,
                    verification_status=result.verification_status
                ) for result in response.results
            ],
            total_results=response.total_results,
            sources_searched=response.sources_searched,
            sources_failed=response.sources_failed,
            processing_time=response.processing_time,
            verification_stats=response.verification_stats,
            ranking_stats=response.ranking_stats,
            timestamp=response.timestamp.isoformat()
        )
        
    except Exception as e:
        logger.error(f"Unified search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search-multiple")
async def search_multiple_queries_endpoint(request: MultipleSearchQueryModel):
    """
    Search multiple queries concurrently
    """
    try:
        service = await get_unified_search_service()
        
        # Create search queries
        search_queries = []
        for query in request.queries:
            search_query = UnifiedSearchQuery(
                query=query,
                sources=request.sources,
                max_results_per_source=request.max_results_per_source,
                total_max_results=request.total_max_results,
                timeout=request.timeout,
                enable_verification=request.enable_verification,
                enable_reranking=request.enable_reranking,
                language=request.language,
                user_id=request.user_id,
                session_id=request.session_id
            )
            search_queries.append(search_query)
        
        # Perform concurrent searches
        search_tasks = [service.search(query) for query in search_queries]
        responses = await asyncio.gather(*search_tasks, return_exceptions=True)
        
        # Process results
        results = []
        for i, response in enumerate(responses):
            if isinstance(response, Exception):
                results.append({
                    "query": request.queries[i],
                    "error": str(response),
                    "success": False
                })
            else:
                results.append({
                    "query": response.query,
                    "total_results": response.total_results,
                    "sources_searched": response.sources_searched,
                    "sources_failed": response.sources_failed,
                    "processing_time": response.processing_time,
                    "success": True
                })
        
        return {
            "status": "success",
            "total_queries": len(request.queries),
            "successful_searches": len([r for r in results if r["success"]]),
            "failed_searches": len([r for r in results if not r["success"]]),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Multiple search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sources")
async def get_search_sources():
    """
    Get available search sources and their configurations
    """
    try:
        service = await get_unified_search_service()
        
        sources = {}
        for name, config in service.search_sources.items():
            sources[name] = {
                "type": config.type,
                "enabled": config.enabled,
                "priority": config.priority,
                "timeout": config.timeout,
                "max_results": config.max_results,
                "weight": config.weight
            }
        
        return {
            "status": "success",
            "sources": sources,
            "total_sources": len(sources),
            "enabled_sources": len([s for s in sources.values() if s["enabled"]])
        }
        
    except Exception as e:
        logger.error(f"Failed to get search sources: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sources/{source_name}/config")
async def update_source_config(source_name: str, config: SourceConfigModel):
    """
    Update configuration for a search source
    """
    try:
        service = await get_unified_search_service()
        
        config_updates = {}
        if config.enabled is not None:
            config_updates["enabled"] = config.enabled
        if config.priority is not None:
            config_updates["priority"] = config.priority
        if config.timeout is not None:
            config_updates["timeout"] = config.timeout
        if config.max_results is not None:
            config_updates["max_results"] = config.max_results
        if config.weight is not None:
            config_updates["weight"] = config.weight
        
        await service.update_source_config(source_name, config_updates)
        
        return {
            "status": "success",
            "message": f"Updated configuration for {source_name}",
            "source_name": source_name,
            "updates": config_updates
        }
        
    except Exception as e:
        logger.error(f"Failed to update source config: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sources/{source_name}/enable")
async def enable_source(source_name: str, enabled: bool = True):
    """
    Enable or disable a search source
    """
    try:
        service = await get_unified_search_service()
        await service.enable_source(source_name, enabled)
        
        return {
            "status": "success",
            "message": f"{'Enabled' if enabled else 'Disabled'} search source: {source_name}",
            "source_name": source_name,
            "enabled": enabled
        }
        
    except Exception as e:
        logger.error(f"Failed to enable/disable source: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/statistics")
async def get_search_statistics():
    """
    Get comprehensive search statistics
    """
    try:
        service = await get_unified_search_service()
        stats = await service.get_search_statistics()
        
        return {
            "status": "success",
            "statistics": stats
        }
        
    except Exception as e:
        logger.error(f"Failed to get search statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/background-search")
async def start_background_search(
    request: SearchQueryModel,
    background_tasks: BackgroundTasks
):
    """
    Start background search for long-running queries
    """
    try:
        service = await get_unified_search_service()
        
        # Create search query
        search_query = UnifiedSearchQuery(
            query=request.query,
            sources=request.sources,
            max_results_per_source=request.max_results_per_source,
            total_max_results=request.total_max_results,
            timeout=request.timeout,
            enable_verification=request.enable_verification,
            enable_reranking=request.enable_reranking,
            language=request.language,
            user_id=request.user_id,
            session_id=request.session_id
        )
        
        # Add background task
        background_tasks.add_task(service.search, search_query)
        
        return {
            "status": "started",
            "message": "Background search started",
            "query": request.query,
            "task_id": f"search_{int(time.time())}",
            "sources": request.sources or "all"
        }
        
    except Exception as e:
        logger.error(f"Background search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """
    Health check for unified search service
    """
    try:
        service = await get_unified_search_service()
        stats = await service.get_search_statistics()
        
        return {
            "status": "healthy",
            "service": "unified_search",
            "total_searches": stats.get("total_searches", 0),
            "successful_searches": stats.get("successful_searches", 0),
            "failed_searches": stats.get("failed_searches", 0),
            "average_processing_time": stats.get("average_processing_time", 0.0),
            "enabled_sources": len(stats.get("enabled_sources", []))
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/test-search")
async def test_search_endpoint():
    """
    Test search with sample query
    """
    try:
        service = await get_unified_search_service()
        
        # Create test search query
        test_query = UnifiedSearchQuery(
            query="What is Python programming?",
            total_max_results=10,
            enable_verification=True,
            enable_reranking=True
        )
        
        # Perform test search
        response = await service.search(test_query)
        
        return {
            "status": "success",
            "test_query": "What is Python programming?",
            "total_results": response.total_results,
            "sources_searched": response.sources_searched,
            "sources_failed": response.sources_failed,
            "processing_time": response.processing_time,
            "verification_stats": response.verification_stats,
            "ranking_stats": response.ranking_stats,
            "sample_results": [
                {
                    "source": result.source_name,
                    "content_preview": result.content[:100] + "..." if len(result.content) > 100 else result.content,
                    "confidence_score": result.confidence_score,
                    "relevance_score": result.relevance_score,
                    "verification_status": result.verification_status
                } for result in response.results[:3]  # Show first 3 results
            ]
        }
        
    except Exception as e:
        logger.error(f"Test search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search-with-priority")
async def search_with_priority_endpoint(request: SearchQueryModel):
    """
    Search with custom source priority
    """
    try:
        service = await get_unified_search_service()
        
        # Temporarily adjust source priorities for this search
        original_priorities = {}
        
        # Set local RAG as highest priority
        if "local_rag" in service.search_sources:
            original_priorities["local_rag"] = service.search_sources["local_rag"].priority
            service.search_sources["local_rag"].priority = 10
        
        try:
            # Create search query
            search_query = UnifiedSearchQuery(
                query=request.query,
                sources=request.sources,
                max_results_per_source=request.max_results_per_source,
                total_max_results=request.total_max_results,
                timeout=request.timeout,
                enable_verification=request.enable_verification,
                enable_reranking=request.enable_reranking,
                language=request.language,
                user_id=request.user_id,
                session_id=request.session_id
            )
            
            # Perform search
            response = await service.search(search_query)
            
            return {
                "status": "success",
                "query": response.query,
                "total_results": response.total_results,
                "sources_searched": response.sources_searched,
                "processing_time": response.processing_time,
                "priority_used": "local_rag_first"
            }
            
        finally:
            # Restore original priorities
            for source_name, priority in original_priorities.items():
                service.search_sources[source_name].priority = priority
        
    except Exception as e:
        logger.error(f"Priority search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/performance-metrics")
async def get_performance_metrics():
    """
    Get detailed performance metrics for each search source
    """
    try:
        service = await get_unified_search_service()
        stats = await service.get_search_statistics()
        
        # Calculate performance metrics
        performance_metrics = {}
        for source_name, source_stats in stats.get("source_performance", {}).items():
            success_rate = 0
            if source_stats["success"] + source_stats["failed"] > 0:
                success_rate = source_stats["success"] / (source_stats["success"] + source_stats["failed"])
            
            performance_metrics[source_name] = {
                "success_count": source_stats["success"],
                "failed_count": source_stats["failed"],
                "success_rate": success_rate,
                "average_time": source_stats.get("avg_time", 0.0)
            }
        
        return {
            "status": "success",
            "overall_metrics": {
                "total_searches": stats.get("total_searches", 0),
                "successful_searches": stats.get("successful_searches", 0),
                "failed_searches": stats.get("failed_searches", 0),
                "average_processing_time": stats.get("average_processing_time", 0.0)
            },
            "source_performance": performance_metrics,
            "cache_performance": {
                "cache_hits": stats.get("cache_hits", 0),
                "cache_misses": stats.get("cache_misses", 0),
                "hit_rate": stats.get("cache_hits", 0) / max(1, stats.get("cache_hits", 0) + stats.get("cache_misses", 0))
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get performance metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e)) 