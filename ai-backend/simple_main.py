"""
Simple FastAPI Application with PS4-PS5-PS6 Endpoints
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Medoli AI - PS4-PS5-PS6",
    version="1.0.0",
    description="Advanced AI Services Platform"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer(auto_error=False)

# Models
class SearchRequest(BaseModel):
    query: str
    category: str = "all"
    max_results: int = 10
    use_hybrid_search: bool = True
    enable_reranking: bool = True
    similarity_threshold: float = 0.7

class SearchResult(BaseModel):
    id: str
    title: str
    content: str
    source: str
    category: str
    confidence: float
    timestamp: str

class KnowledgeSource(BaseModel):
    id: str
    name: str
    description: str
    category: str
    status: str
    last_updated: str
    document_count: int

# Mock data
MOCK_SEARCH_RESULTS = [
    {
        "id": "1",
        "title": "Advanced RAG System Overview",
        "content": "The Advanced RAG System provides advanced knowledge retrieval capabilities with hybrid search, reranking, and AI provider integration.",
        "source": "System Documentation",
        "category": "technical",
        "confidence": 0.95,
        "timestamp": datetime.now().isoformat(),
    },
    {
        "id": "2",
        "title": "Document Upload and Processing",
        "content": "Upload documents in various formats (PDF, DOC, TXT) for processing and indexing in the knowledge base.",
        "source": "Feature Guide",
        "category": "technical",
        "confidence": 0.88,
        "timestamp": datetime.now().isoformat(),
    },
    {
        "id": "3",
        "title": "Web Search Integration",
        "content": "Search the web for real-time information and integrate results with local knowledge base.",
        "source": "Integration Guide",
        "category": "technical",
        "confidence": 0.82,
        "timestamp": datetime.now().isoformat(),
    },
    {
        "id": "4",
        "title": "Uploaded Document Search",
        "content": "Search through uploaded documents and processed content for relevant information.",
        "source": "Uploaded Files",
        "category": "documents",
        "confidence": 0.78,
        "timestamp": datetime.now().isoformat(),
    },
    {
        "id": "5",
        "title": "Multi-format Document Support",
        "content": "Support for PDF, DOC, DOCX, TXT, RTF and other text-based document formats.",
        "source": "Documentation",
        "category": "technical",
        "confidence": 0.75,
        "timestamp": datetime.now().isoformat(),
    },
]

MOCK_KNOWLEDGE_SOURCES = [
    {
        "id": "1",
        "name": "Advanced RAG Database",
        "description": "Primary knowledge base with advanced search capabilities",
        "category": "technical",
        "status": "active",
        "last_updated": datetime.now().isoformat(),
        "document_count": 1250,
    },
    {
        "id": "2",
        "name": "AI Provider Integration",
        "description": "Direct access to multiple AI providers for enhanced queries",
        "category": "ai",
        "status": "active",
        "last_updated": datetime.now().isoformat(),
        "document_count": 500,
    },
    {
        "id": "3",
        "name": "Document Upload Repository",
        "description": "Storage for uploaded documents and processed content",
        "category": "documents",
        "status": "active",
        "last_updated": datetime.now().isoformat(),
        "document_count": 750,
    },
]

# Authentication function
async def get_current_user(token: str = Depends(security)):
    if token is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    # For now, accept any token
    return {"user_id": "test_user", "token": token.credentials}

# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {"ps4": "active", "ps5": "active", "ps6": "active"}
    }

# PS4 Endpoints
@app.post("/api/v1/ps4-ps5-ps6/ps4/search")
async def ps4_search(request: SearchRequest, current_user: Dict = Depends(get_current_user)):
    """Search the knowledge base"""
    logger.info(f"PS4 search request: {request.query}")
    
    # Filter results based on query
    filtered_results = []
    for result in MOCK_SEARCH_RESULTS:
        if request.query.lower() in result["title"].lower() or request.query.lower() in result["content"].lower():
            filtered_results.append(result)
    
    # If no exact matches, return all results
    if not filtered_results:
        filtered_results = MOCK_SEARCH_RESULTS[:request.max_results]
    
    return {
        "status": "success",
        "service": "PS4 Advanced RAG System",
        "query": request.query,
        "results": filtered_results,
        "total_results": len(filtered_results),
        "timestamp": datetime.now().isoformat(),
        "user_id": current_user["user_id"]
    }

@app.get("/api/v1/ps4-ps5-ps6/ps4/sources")
async def ps4_sources(current_user: Dict = Depends(get_current_user)):
    """Get knowledge sources"""
    logger.info("PS4 sources request")
    
    return {
        "status": "success",
        "service": "PS4 Advanced RAG System",
        "sources": MOCK_KNOWLEDGE_SOURCES,
        "total_sources": len(MOCK_KNOWLEDGE_SOURCES),
        "timestamp": datetime.now().isoformat(),
        "user_id": current_user["user_id"]
    }

@app.get("/api/v1/ps4-ps5-ps6/ps4/health")
async def ps4_health():
    """PS4 health check"""
    return {
        "status": "success",
        "service": "PS4 Advanced RAG System",
        "health": "active",
        "timestamp": datetime.now().isoformat()
    }

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to Medoli AI - PS4-PS5-PS6 Services",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("simple_main:app", host="0.0.0.0", port=8000, reload=True) 