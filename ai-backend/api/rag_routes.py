"""
RAG API Routes - Medical Knowledge Retrieval Endpoints
Provides REST API endpoints for RAG-powered medical queries
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional, Dict, Any
import structlog
from pydantic import BaseModel

from app.services.medical_rag_service import MedicalRAGService, RAGQuery, RAGResponse, MedicalDocumentType
from app.core.auth import get_current_user
from app.models.user import User

logger = structlog.get_logger()
router = APIRouter(prefix="/api/rag", tags=["Medical RAG"])

# Pydantic models for API
class RAGQueryRequest(BaseModel):
    query: str
    specialty: Optional[str] = None
    document_types: Optional[List[str]] = None
    max_results: int = 5
    similarity_threshold: float = 0.7
    include_metadata: bool = True

class RAGQueryResponse(BaseModel):
    query: str
    response: str
    confidence_score: float
    sources_used: List[str]
    processing_time_ms: float
    retrieved_documents_count: int
    metadata: Dict[str, Any]

class DocumentAddRequest(BaseModel):
    title: str
    content: str
    document_type: str
    specialty: Optional[str] = None
    source: str = "user_upload"
    confidence_score: float = 1.0
    metadata: Optional[Dict[str, Any]] = None

class DocumentUpdateRequest(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    document_type: Optional[str] = None
    specialty: Optional[str] = None
    source: Optional[str] = None
    confidence_score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None

# Dependency injection
async def get_rag_service() -> MedicalRAGService:
    """Get RAG service instance"""
    from app.main import rag_service
    return rag_service

@router.post("/query", response_model=RAGQueryResponse)
async def query_medical_knowledge(
    request: RAGQueryRequest,
    current_user: User = Depends(get_current_user),
    rag_service: MedicalRAGService = Depends(get_rag_service)
):
    """Query medical knowledge using RAG"""
    try:
        # Convert document types
        document_types = None
        if request.document_types:
            document_types = [MedicalDocumentType(dt) for dt in request.document_types]
        
        # Create RAG query
        rag_query = RAGQuery(
            query=request.query,
            specialty=request.specialty,
            document_types=document_types,
            max_results=request.max_results,
            similarity_threshold=request.similarity_threshold,
            include_metadata=request.include_metadata
        )
        
        # Execute RAG query
        rag_response = await rag_service.query_medical_knowledge(rag_query)
        
        # Log query for analytics
        logger.info("Medical RAG query executed", 
                   user_id=current_user.id,
                   query=request.query,
                   processing_time_ms=rag_response.processing_time_ms,
                   confidence_score=rag_response.confidence_score)
        
        return RAGQueryResponse(
            query=rag_response.query,
            response=rag_response.generated_response,
            confidence_score=rag_response.confidence_score,
            sources_used=rag_response.sources_used,
            processing_time_ms=rag_response.processing_time_ms,
            retrieved_documents_count=len(rag_response.retrieved_documents),
            metadata=rag_response.metadata or {}
        )
        
    except Exception as e:
        logger.error("RAG query failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail=f"Medical knowledge query failed: {str(e)}")

@router.get("/specialties")
async def get_available_specialties(
    rag_service: MedicalRAGService = Depends(get_rag_service)
):
    """Get available medical specialties"""
    try:
        specialties = list(rag_service.specialty_mappings.keys())
        return {"specialties": specialties}
        
    except Exception as e:
        logger.error("Failed to get specialties", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve specialties")

@router.get("/document-types")
async def get_available_document_types():
    """Get available document types"""
    try:
        document_types = [dt.value for dt in MedicalDocumentType]
        return {"document_types": document_types}
        
    except Exception as e:
        logger.error("Failed to get document types", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve document types")

@router.get("/health")
async def get_rag_health(
    rag_service: MedicalRAGService = Depends(get_rag_service)
):
    """Get RAG service health status"""
    try:
        health_status = rag_service.get_health_status()
        return health_status
        
    except Exception as e:
        logger.error("Failed to get RAG health status", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get health status")

@router.get("/stats")
async def get_rag_statistics(
    rag_service: MedicalRAGService = Depends(get_rag_service)
):
    """Get RAG service statistics"""
    try:
        health_status = rag_service.get_health_status()
        
        stats = {
            "total_documents": health_status.get("document_count", 0),
            "collections": health_status.get("collections", []),
            "services_available": {
                "vector_store": health_status.get("vector_store_available", False),
                "embedding_model": health_status.get("embedding_model_available", False)
            }
        }
        
        return stats
        
    except Exception as e:
        logger.error("Failed to get RAG statistics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get statistics") 