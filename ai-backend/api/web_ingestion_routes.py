"""
Web Document Ingestion API Routes
Handles web document ingestion and integration with RAG system
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File
from pydantic import BaseModel, HttpUrl
from typing import List, Dict, Optional
import asyncio
import logging
import time

# Import the enhanced RAG service with web ingestion
from app.services.enhanced_rag_with_web_ingestion import (
    EnhancedRAGWithWebIngestion,
    WebIngestionRequest,
    create_enhanced_rag_with_web_ingestion
)
from app.services.web_document_ingestion_service import WebIngestionConfig

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/web-ingestion", tags=["Web Document Ingestion"])

# Global enhanced RAG service instance
enhanced_rag_service = None

# Pydantic models
class WebIngestionRequestModel(BaseModel):
    website_url: HttpUrl
    document_types: Optional[List[str]] = ['pdf', 'docx', 'html', 'txt']
    max_documents: Optional[int] = 100
    follow_links: Optional[bool] = False
    max_depth: Optional[int] = 2
    allowed_domains: Optional[List[str]] = None
    use_selenium: Optional[bool] = True
    rate_limit_delay: Optional[float] = 1.0

class MultiWebsiteIngestionRequest(BaseModel):
    website_urls: List[HttpUrl]
    document_types: Optional[List[str]] = ['pdf', 'docx', 'html', 'txt']
    max_documents_per_site: Optional[int] = 50

class WebQueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5
    include_web_sources: Optional[bool] = True

class WebSearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5

class ExportRequest(BaseModel):
    format: Optional[str] = "json"  # json, csv, txt

# Initialize the enhanced RAG service
async def get_enhanced_rag_service():
    """Get or create the enhanced RAG service instance"""
    global enhanced_rag_service
    if enhanced_rag_service is None:
        enhanced_rag_service = await create_enhanced_rag_with_web_ingestion()
    return enhanced_rag_service

@router.post("/ingest-website")
async def ingest_from_website(request: WebIngestionRequestModel):
    """
    Ingest documents from a single website
    """
    try:
        service = await get_enhanced_rag_service()
        
        # Convert Pydantic model to internal request
        web_request = WebIngestionRequest(
            website_url=str(request.website_url),
            document_types=request.document_types,
            max_documents=request.max_documents,
            follow_links=request.follow_links,
            max_depth=request.max_depth,
            allowed_domains=request.allowed_domains,
            use_selenium=request.use_selenium,
            rate_limit_delay=request.rate_limit_delay
        )
        
        # Perform ingestion
        result = await service.ingest_from_website(web_request)
        
        return {
            "status": "success",
            "website_url": str(request.website_url),
            "total_documents": result.total_documents,
            "successful_ingestions": result.successful_ingestions,
            "failed_ingestions": result.failed_ingestions,
            "processing_time": result.processing_time,
            "documents": result.documents,
            "stats": result.stats
        }
        
    except Exception as e:
        logger.error(f"Website ingestion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ingest-multiple-websites")
async def ingest_from_multiple_websites(request: MultiWebsiteIngestionRequest):
    """
    Ingest documents from multiple websites
    """
    try:
        service = await get_enhanced_rag_service()
        
        # Convert URLs to strings
        website_urls = [str(url) for url in request.website_urls]
        
        # Perform ingestion
        results = await service.ingest_from_multiple_websites(
            website_urls,
            request.document_types,
            request.max_documents_per_site
        )
        
        # Format results
        formatted_results = []
        for i, result in enumerate(results):
            formatted_results.append({
                "website_url": website_urls[i],
                "total_documents": result.total_documents,
                "successful_ingestions": result.successful_ingestions,
                "failed_ingestions": result.failed_ingestions,
                "processing_time": result.processing_time,
                "documents": result.documents,
                "stats": result.stats
            })
        
        return {
            "status": "success",
            "websites_processed": len(website_urls),
            "results": formatted_results
        }
        
    except Exception as e:
        logger.error(f"Multiple website ingestion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/query-with-web-context")
async def query_with_web_context(request: WebQueryRequest):
    """
    Query the RAG system with enhanced web context
    """
    try:
        service = await get_enhanced_rag_service()
        
        # Perform enhanced query
        result = await service.query_with_web_context(
            request.query,
            request.top_k,
            request.include_web_sources
        )
        
        return {
            "status": "success",
            "query": request.query,
            "answer": result["answer"],
            "confidence": result["confidence"],
            "processing_time": result["processing_time"],
            "cache_hit": result["cache_hit"],
            "sources": result["sources"],
            "web_context": result["web_context"]
        }
        
    except Exception as e:
        logger.error(f"Enhanced query failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search-web-documents")
async def search_web_documents(request: WebSearchRequest):
    """
    Search specifically for web documents
    """
    try:
        service = await get_enhanced_rag_service()
        
        # Search web documents
        web_docs = await service.search_web_documents(
            request.query,
            request.top_k
        )
        
        return {
            "status": "success",
            "query": request.query,
            "total_results": len(web_docs),
            "web_documents": web_docs
        }
        
    except Exception as e:
        logger.error(f"Web document search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_enhanced_stats():
    """
    Get enhanced statistics including web ingestion data
    """
    try:
        service = await get_enhanced_rag_service()
        stats = await service.get_enhanced_stats()
        
        return {
            "status": "success",
            "stats": stats
        }
        
    except Exception as e:
        logger.error(f"Failed to get enhanced stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ingestion-history")
async def get_ingestion_history(limit: int = 50):
    """
    Get web ingestion history
    """
    try:
        service = await get_enhanced_rag_service()
        history = await service.get_ingestion_history(limit)
        
        return {
            "status": "success",
            "history": history
        }
        
    except Exception as e:
        logger.error(f"Failed to get ingestion history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/export-web-documents")
async def export_web_documents(request: ExportRequest):
    """
    Export web documents for backup or analysis
    """
    try:
        service = await get_enhanced_rag_service()
        
        # Export documents
        exported_data = await service.export_web_documents(request.format)
        
        return {
            "status": "success",
            "format": request.format,
            "data": exported_data
        }
        
    except Exception as e:
        logger.error(f"Export failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/clear-web-documents")
async def clear_web_documents():
    """
    Clear all web documents from the knowledge base
    """
    try:
        service = await get_enhanced_rag_service()
        
        # Clear web documents
        result = await service.clear_web_documents()
        
        return {
            "status": "success",
            "message": result["message"],
            "documents_cleared": result["documents_cleared"]
        }
        
    except Exception as e:
        logger.error(f"Failed to clear web documents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """
    Health check for web ingestion service
    """
    try:
        service = await get_enhanced_rag_service()
        stats = await service.get_enhanced_stats()
        
        return {
            "status": "healthy",
            "service": "web_ingestion",
            "rag_service_status": "active",
            "total_documents": stats.get("document_count", 0),
            "web_documents": stats.get("web_ingestion", {}).get("total_web_documents", 0),
            "total_ingestions": stats.get("web_ingestion", {}).get("total_ingestions", 0)
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/test-website")
async def test_website_connectivity(website_url: str):
    """
    Test connectivity and document discovery for a website
    """
    try:
        from app.services.web_document_ingestion_service import WebDocumentIngestionService
        
        # Create temporary service for testing
        test_service = WebDocumentIngestionService()
        
        try:
            # Test basic connectivity
            async with test_service.session.get(website_url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    
                    # Discover documents
                    downloadable_docs = await test_service._discover_downloadable_documents(
                        website_url, ['pdf', 'docx', 'html', 'txt']
                    )
                    
                    # Discover content pages
                    online_docs = await test_service._discover_online_content(website_url, 10)
                    
                    return {
                        "status": "success",
                        "website_url": website_url,
                        "connectivity": "successful",
                        "downloadable_documents": len(downloadable_docs),
                        "online_content_pages": len(online_docs),
                        "sample_downloadable": downloadable_docs[:5],
                        "sample_online": online_docs[:5]
                    }
                else:
                    return {
                        "status": "error",
                        "website_url": website_url,
                        "connectivity": "failed",
                        "http_status": response.status,
                        "error": f"HTTP {response.status}"
                    }
                    
        finally:
            await test_service.close()
            
    except Exception as e:
        logger.error(f"Website connectivity test failed: {str(e)}")
        return {
            "status": "error",
            "website_url": website_url,
            "connectivity": "failed",
            "error": str(e)
        }

# Background task for large-scale ingestion
@router.post("/background-ingestion")
async def start_background_ingestion(
    request: WebIngestionRequestModel,
    background_tasks: BackgroundTasks
):
    """
    Start background ingestion for large websites
    """
    try:
        service = await get_enhanced_rag_service()
        
        # Convert to internal request
        web_request = WebIngestionRequest(
            website_url=str(request.website_url),
            document_types=request.document_types,
            max_documents=request.max_documents,
            follow_links=request.follow_links,
            max_depth=request.max_depth,
            allowed_domains=request.allowed_domains,
            use_selenium=request.use_selenium,
            rate_limit_delay=request.rate_limit_delay
        )
        
        # Add background task
        background_tasks.add_task(service.ingest_from_website, web_request)
        
        return {
            "status": "started",
            "message": "Background ingestion started",
            "website_url": str(request.website_url),
            "task_id": f"ingestion_{int(time.time())}"
        }
        
    except Exception as e:
        logger.error(f"Background ingestion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e)) 