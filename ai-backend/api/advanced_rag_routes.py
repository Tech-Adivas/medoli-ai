"""
Advanced RAG API Routes
High-performance RAG system endpoints
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Optional
import asyncio
import logging

# Import the advanced RAG services
from app.services.advanced_rag_minimal import AdvancedRAGService, add_document, query_knowledge, get_service_stats
from app.services.advanced_rag_simple import AdvancedRAGService as SimpleRAGService
from app.services.advanced_rag_core import AdvancedRAGService as CoreRAGService
from app.services.advanced_rag_service import AdvancedRAGService as FullRAGService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/advanced-rag", tags=["Advanced RAG"])

# Initialize different RAG service instances
minimal_rag = AdvancedRAGService()
simple_rag = SimpleRAGService()
core_rag = CoreRAGService()
full_rag = FullRAGService()

# Pydantic models
class DocumentRequest(BaseModel):
    content: str
    metadata: Optional[Dict] = None

class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    service_type: str = "minimal"  # minimal, simple, core, full
    use_cache: bool = True

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict]
    confidence: float
    processing_time: float
    cache_hit: bool
    service_type: str

class StatsResponse(BaseModel):
    total_queries: int
    cache_hits: int
    avg_response_time: float
    total_documents: int
    cache_size: int
    document_count: int
    embedding_model: str
    service_type: str

@router.post("/add-document", response_model=Dict[str, str])
async def add_document_endpoint(
    request: DocumentRequest,
    service_type: str = "minimal"
):
    """Add a document to the specified RAG service"""
    try:
        if service_type == "minimal":
            doc_id = await minimal_rag.add_document(request.content, request.metadata)
        elif service_type == "simple":
            doc_id = await simple_rag.add_document(request.content, request.metadata)
        elif service_type == "core":
            doc_id = await core_rag.add_document(request.content, request.metadata)
        elif service_type == "full":
            doc_id = await full_rag.add_document(request.content, request.metadata)
        else:
            raise HTTPException(status_code=400, detail="Invalid service type")
        
        return {"document_id": doc_id, "service_type": service_type}
        
    except Exception as e:
        logger.error(f"Failed to add document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    """Query the specified RAG service"""
    try:
        if request.service_type == "minimal":
            result = await minimal_rag.query(request.query, request.top_k, request.use_cache)
        elif request.service_type == "simple":
            result = await simple_rag.query(request.query, request.top_k, request.use_cache)
        elif request.service_type == "core":
            result = await core_rag.query(request.query, request.top_k, request.use_cache)
        elif request.service_type == "full":
            result = await full_rag.query(request.query, request.top_k, request.use_cache)
        else:
            raise HTTPException(status_code=400, detail="Invalid service type")
        
        return QueryResponse(
            answer=result.answer,
            sources=result.sources,
            confidence=result.confidence,
            processing_time=result.processing_time,
            cache_hit=result.cache_hit,
            service_type=request.service_type
        )
        
    except Exception as e:
        logger.error(f"Query failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats/{service_type}", response_model=StatsResponse)
async def get_stats_endpoint(service_type: str):
    """Get statistics for the specified RAG service"""
    try:
        if service_type == "minimal":
            stats = minimal_rag.get_stats()
        elif service_type == "simple":
            stats = simple_rag.get_stats()
        elif service_type == "core":
            stats = core_rag.get_stats()
        elif service_type == "full":
            stats = full_rag.get_stats()
        else:
            raise HTTPException(status_code=400, detail="Invalid service type")
        
        return StatsResponse(**stats, service_type=service_type)
        
    except Exception as e:
        logger.error(f"Failed to get stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/clear-cache/{service_type}")
async def clear_cache_endpoint(service_type: str):
    """Clear cache for the specified RAG service"""
    try:
        if service_type == "minimal":
            minimal_rag.clear_cache()
        elif service_type == "simple":
            simple_rag.clear_cache()
        elif service_type == "core":
            core_rag.clear_cache()
        elif service_type == "full":
            full_rag.clear_cache()
        else:
            raise HTTPException(status_code=400, detail="Invalid service type")
        
        return {"message": f"Cache cleared for {service_type} service"}
        
    except Exception as e:
        logger.error(f"Failed to clear cache: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/save-state/{service_type}")
async def save_state_endpoint(service_type: str, background_tasks: BackgroundTasks):
    """Save state for the specified RAG service"""
    try:
        filepath = f"rag_state_{service_type}.pkl"
        
        if service_type == "minimal":
            background_tasks.add_task(minimal_rag.save_state, filepath)
        elif service_type == "simple":
            background_tasks.add_task(simple_rag.save_state, filepath)
        elif service_type == "core":
            background_tasks.add_task(core_rag.save_state, filepath)
        elif service_type == "full":
            background_tasks.add_task(full_rag.save_state, filepath)
        else:
            raise HTTPException(status_code=400, detail="Invalid service type")
        
        return {"message": f"State save initiated for {service_type} service"}
        
    except Exception as e:
        logger.error(f"Failed to save state: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/load-state/{service_type}")
async def load_state_endpoint(service_type: str):
    """Load state for the specified RAG service"""
    try:
        filepath = f"rag_state_{service_type}.pkl"
        
        if service_type == "minimal":
            minimal_rag.load_state(filepath)
        elif service_type == "simple":
            simple_rag.load_state(filepath)
        elif service_type == "core":
            core_rag.load_state(filepath)
        elif service_type == "full":
            full_rag.load_state(filepath)
        else:
            raise HTTPException(status_code=400, detail="Invalid service type")
        
        return {"message": f"State loaded for {service_type} service"}
        
    except Exception as e:
        logger.error(f"Failed to load state: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """Health check for all RAG services"""
    try:
        health_status = {
            "status": "healthy",
            "services": {
                "minimal": {
                    "status": "active",
                    "document_count": minimal_rag.get_stats()["document_count"]
                },
                "simple": {
                    "status": "active", 
                    "document_count": simple_rag.get_stats()["document_count"]
                },
                "core": {
                    "status": "active",
                    "document_count": core_rag.get_stats()["document_count"]
                },
                "full": {
                    "status": "active",
                    "document_count": full_rag.get_stats()["document_count"]
                }
            }
        }
        
        return health_status
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e)) 