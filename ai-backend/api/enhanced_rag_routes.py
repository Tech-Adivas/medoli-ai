#!/usr/bin/env python3
"""
Enhanced RAG API Routes
Provides REST API endpoints for the Enhanced RAG system
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
import asyncio
import json
import time
from pathlib import Path
import os
import sys

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent))

from app.services.enhanced_document_loader import (
    EnhancedDocumentLoader, 
    DocumentSource, 
    AIProviderQuery, 
    WebSearchQuery
)
from app.services.advanced_rag_simple import AdvancedRAGService, AdvancedRAGQuery
from app.core.auth import get_current_user

router = APIRouter(prefix="/api/enhanced-rag", tags=["Enhanced RAG"])

# Initialize services
rag_service = None
document_loader = None

async def get_rag_service():
    """Get or initialize RAG service"""
    global rag_service
    if rag_service is None:
        rag_service = AdvancedRAGService()
        success = await rag_service.initialize()
        if not success:
            raise HTTPException(status_code=500, detail="Failed to initialize RAG service")
    return rag_service

async def get_document_loader():
    """Get or initialize document loader"""
    global document_loader
    if document_loader is None:
        rag_service = await get_rag_service()
        document_loader = EnhancedDocumentLoader(rag_service)
    return document_loader

@router.post("/query")
async def query_enhanced_rag(
    request: Dict[str, Any],
    current_user: Dict = Depends(get_current_user)
):
    """Query the Enhanced RAG system"""
    try:
        rag_service = await get_rag_service()
        
        # Create RAG query
        rag_query = AdvancedRAGQuery(
            query=request.get("query", ""),
            max_results=request.get("max_results", 10),
            similarity_threshold=request.get("similarity_threshold", 0.5),
            use_hybrid_search=request.get("use_hybrid_search", True),
            enable_reranking=request.get("enable_reranking", True),
            document_types=request.get("document_types", []),
            include_metadata=request.get("include_metadata", True)
        )
        
        # Process query
        start_time = time.time()
        response = await rag_service.query(rag_query)
        processing_time = (time.time() - start_time) * 1000
        
        # Format response
        result = {
            "query": request.get("query", ""),
            "response": response.response,
            "retrieved_chunks": [
                {
                    "id": chunk.id,
                    "content": chunk.content,
                    "metadata": chunk.metadata,
                    "chunk_index": chunk.chunk_index,
                    "parent_document_id": chunk.parent_document_id,
                    "source_path": chunk.source_path
                }
                for chunk in response.retrieved_chunks
            ],
            "confidence_score": response.confidence_score,
            "sources_used": response.sources_used or [],
            "processing_time_ms": processing_time,
            "metadata": {
                "search_strategy": "hybrid" if request.get("use_hybrid_search", True) else "vector",
                "total_documents_searched": len(rag_service.document_index),
                "cache_hit": response.cache_hit,
                "reranking_applied": request.get("enable_reranking", True)
            }
        }
        
        return JSONResponse(content=result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")

@router.post("/load-documents")
async def load_documents_from_sources(
    request: Dict[str, Any],
    current_user: Dict = Depends(get_current_user)
):
    """Load documents from multiple sources concurrently"""
    try:
        document_loader = await get_document_loader()
        
        # Parse sources from request
        sources_data = request.get("sources", [])
        sources = []
        
        for source_data in sources_data:
            source = DocumentSource(
                name=source_data.get("name", ""),
                source_type=source_data.get("source_type", "local"),
                path=source_data.get("path", ""),
                metadata=source_data.get("metadata", {}),
                priority=source_data.get("priority", 1),
                ai_provider=source_data.get("ai_provider"),
                batch_size=source_data.get("batch_size", 100),
                retry_attempts=source_data.get("retry_attempts", 3)
            )
            sources.append(source)
        
        # Load documents
        results = await document_loader.load_all_documents_concurrent(sources)
        
        # Format results
        formatted_results = []
        for result in results:
            formatted_result = {
                "source_name": result.source_name,
                "source_type": result.source_type,
                "documents_added": result.documents_added,
                "chunks_created": result.chunks_created,
                "processing_time_ms": result.processing_time_ms,
                "success": result.success,
                "error_message": result.error_message or "",
                "document_ids": result.document_ids or [],
                "ai_provider_responses": result.ai_provider_responses or [],
                "metadata_extracted": result.metadata_extracted or {}
            }
            formatted_results.append(formatted_result)
        
        return JSONResponse(content={"results": formatted_results})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document loading failed: {str(e)}")

@router.post("/ai-provider")
async def query_ai_provider(
    request: Dict[str, Any],
    current_user: Dict = Depends(get_current_user)
):
    """Query AI provider directly"""
    try:
        document_loader = await get_document_loader()
        
        # Create AI provider query
        ai_query = AIProviderQuery(
            provider=request.get("provider", "openai"),
            query=request.get("query", ""),
            model=request.get("model"),
            max_tokens=request.get("max_tokens", 1000),
            temperature=request.get("temperature", 0.7),
            context=request.get("context", {})
        )
        
        # Query AI provider
        start_time = time.time()
        response = await document_loader.query_ai_provider(ai_query)
        latency = (time.time() - start_time) * 1000
        
        # Format response
        result = {
            "content": response.get("content", ""),
            "provider": response.get("provider", ai_query.provider),
            "model": response.get("model", ai_query.model),
            "tokens_used": response.get("tokens_used"),
            "confidence": response.get("confidence", 0.8),
            "latency_ms": latency,
            "error": response.get("error")
        }
        
        return JSONResponse(content=result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI provider query failed: {str(e)}")

@router.post("/web-search")
async def perform_web_search(
    request: Dict[str, Any],
    current_user: Dict = Depends(get_current_user)
):
    """Perform web search"""
    try:
        document_loader = await get_document_loader()
        
        # Create web search query
        web_query = WebSearchQuery(
            query=request.get("query", ""),
            search_engine=request.get("search_engine", "google"),
            max_results=request.get("max_results", 10),
            language=request.get("language", "en"),
            region=request.get("region", "us")
        )
        
        # Perform search
        results = await document_loader.query_web_search(web_query)
        
        # Format results
        formatted_results = []
        for result in results:
            formatted_result = {
                "title": result.get("title", ""),
                "snippet": result.get("snippet", ""),
                "link": result.get("link", ""),
                "source": result.get("source", "unknown")
            }
            formatted_results.append(formatted_result)
        
        return JSONResponse(content={"results": formatted_results})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Web search failed: {str(e)}")

@router.get("/health")
async def get_health_status(
    current_user: Dict = Depends(get_current_user)
):
    """Get health status of the Enhanced RAG system"""
    try:
        rag_service = await get_rag_service()
        
        # Get health status
        health = await rag_service.get_health_status()
        
        # Format response
        result = {
            "initialized": health.get("initialized", False),
            "total_documents": health.get("total_documents", 0),
            "total_chunks": health.get("total_chunks", 0),
            "queries_processed": health.get("queries_processed", 0),
            "avg_query_time_ms": health.get("avg_query_time_ms", 0),
            "cache_hits": health.get("cache_hits", 0),
            "cache_misses": health.get("cache_misses", 0),
            "cache_hit_rate": health.get("cache_hit_rate", 0.0)
        }
        
        return JSONResponse(content=result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@router.post("/upload-document")
async def upload_document(
    file: UploadFile = File(...),
    metadata: Optional[str] = Form(None),
    current_user: Dict = Depends(get_current_user)
):
    """Upload document to the RAG system"""
    try:
        rag_service = await get_rag_service()
        document_loader = await get_document_loader()
        
        # Parse metadata
        parsed_metadata = {}
        if metadata:
            try:
                parsed_metadata = json.loads(metadata)
            except json.JSONDecodeError:
                pass
        
        # Save uploaded file temporarily
        upload_dir = Path("uploads")
        upload_dir.mkdir(exist_ok=True)
        
        file_path = upload_dir / f"{time.time()}_{file.filename}"
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        try:
            # Detect document type
            doc_type = document_loader.detect_document_type(file_path)
            
            # Extract text from document
            text_content = await document_loader.extract_text_from_document(file_path, doc_type)
            
            # Add document to RAG system
            document_id = await rag_service.add_document(
                content=text_content,
                document_type=doc_type,
                metadata={
                    **parsed_metadata,
                    "original_filename": file.filename,
                    "file_size": len(content),
                    "uploaded_by": current_user.get("username", "unknown"),
                    "upload_timestamp": time.time()
                },
                source_path=str(file_path)
            )
            
            # Get chunk count
            chunk_count = 0
            if document_id in rag_service.document_index:
                chunk_count = rag_service.document_index[document_id]["chunk_count"]
            
            result = {
                "document_id": document_id,
                "chunks_created": chunk_count,
                "filename": file.filename,
                "file_size": len(content),
                "document_type": doc_type.value,
                "success": True
            }
            
            return JSONResponse(content=result)
            
        finally:
            # Clean up temporary file
            if file_path.exists():
                file_path.unlink()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document upload failed: {str(e)}")

@router.get("/document-types")
async def get_available_document_types(
    current_user: Dict = Depends(get_current_user)
):
    """Get available document types"""
    try:
        document_loader = await get_document_loader()
        doc_types = document_loader.getAvailableDocumentTypes()
        
        # Format for frontend
        formatted_types = []
        for doc_type in doc_types:
            formatted_type = {
                "value": doc_type.value,
                "label": doc_type.label,
                "description": doc_type.description,
                "category": doc_type.category
            }
            formatted_types.append(formatted_type)
        
        return JSONResponse(content={"document_types": formatted_types})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get document types: {str(e)}")

@router.get("/ai-providers")
async def get_available_ai_providers(
    current_user: Dict = Depends(get_current_user)
):
    """Get available AI providers"""
    try:
        document_loader = await get_document_loader()
        providers = document_loader.getAvailableAIProviders()
        
        # Format for frontend
        formatted_providers = []
        for provider in providers:
            formatted_provider = {
                "value": provider.value,
                "label": provider.label,
                "description": provider.description
            }
            formatted_providers.append(formatted_provider)
        
        return JSONResponse(content={"ai_providers": formatted_providers})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get AI providers: {str(e)}")

@router.get("/search-engines")
async def get_available_search_engines(
    current_user: Dict = Depends(get_current_user)
):
    """Get available search engines"""
    try:
        document_loader = await get_document_loader()
        engines = document_loader.getAvailableSearchEngines()
        
        # Format for frontend
        formatted_engines = []
        for engine in engines:
            formatted_engine = {
                "value": engine.value,
                "label": engine.label,
                "description": engine.description
            }
            formatted_engines.append(formatted_engine)
        
        return JSONResponse(content={"search_engines": formatted_engines})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get search engines: {str(e)}")

@router.get("/cloud-providers")
async def get_available_cloud_providers(
    current_user: Dict = Depends(get_current_user)
):
    """Get available cloud storage providers"""
    try:
        document_loader = await get_document_loader()
        providers = document_loader.getAvailableCloudProviders()
        
        # Format for frontend
        formatted_providers = []
        for provider in providers:
            formatted_provider = {
                "value": provider.value,
                "label": provider.label,
                "description": provider.description
            }
            formatted_providers.append(formatted_provider)
        
        return JSONResponse(content={"cloud_providers": formatted_providers})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get cloud providers: {str(e)}")

@router.post("/test-connection")
async def test_connection(
    request: Dict[str, Any],
    current_user: Dict = Depends(get_current_user)
):
    """Test connection to various services"""
    try:
        document_loader = await get_document_loader()
        rag_service = await get_rag_service()
        
        service_type = request.get("service_type", "rag")
        results = {}
        
        if service_type == "rag":
            # Test RAG service
            health = await rag_service.get_health_status()
            results["rag_service"] = {
                "available": health.get("initialized", False),
                "total_documents": health.get("total_documents", 0),
                "total_chunks": health.get("total_chunks", 0)
            }
        
        elif service_type == "ai_provider":
            # Test AI provider
            provider = request.get("provider", "openai")
            test_query = AIProviderQuery(
                provider=provider,
                query="Test connection",
                max_tokens=10
            )
            
            try:
                response = await document_loader.query_ai_provider(test_query)
                results["ai_provider"] = {
                    "available": "error" not in response,
                    "provider": provider,
                    "response_time_ms": response.get("latency_ms", 0)
                }
            except Exception as e:
                results["ai_provider"] = {
                    "available": False,
                    "provider": provider,
                    "error": str(e)
                }
        
        elif service_type == "web_search":
            # Test web search
            search_engine = request.get("search_engine", "google")
            test_query = WebSearchQuery(
                query="test",
                search_engine=search_engine,
                max_results=1
            )
            
            try:
                results_list = await document_loader.query_web_search(test_query)
                results["web_search"] = {
                    "available": len(results_list) > 0,
                    "search_engine": search_engine,
                    "results_count": len(results_list)
                }
            except Exception as e:
                results["web_search"] = {
                    "available": False,
                    "search_engine": search_engine,
                    "error": str(e)
                }
        
        return JSONResponse(content={"results": results})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Connection test failed: {str(e)}")

@router.post("/save-state")
async def save_rag_state(
    current_user: Dict = Depends(get_current_user)
):
    """Save RAG system state"""
    try:
        rag_service = await get_rag_service()
        await rag_service.save_state()
        
        return JSONResponse(content={"message": "State saved successfully"})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save state: {str(e)}")

@router.post("/reset")
async def reset_rag_system(
    current_user: Dict = Depends(get_current_user)
):
    """Reset RAG system (clear all documents)"""
    try:
        rag_service = await get_rag_service()
        
        # Clear all documents
        rag_service.document_index.clear()
        rag_service.vector_store.clear()
        rag_service.query_cache.clear()
        
        # Save empty state
        await rag_service.save_state()
        
        return JSONResponse(content={"message": "RAG system reset successfully"})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reset system: {str(e)}") 