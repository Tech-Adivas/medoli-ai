from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from typing import Dict, List, Any
from datetime import datetime
import uvicorn

app = FastAPI(title="Medoli AI Backend", version="1.0.0")

# CORS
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

# Mock data
MOCK_RESULTS = [
    {
        "id": "1",
        "title": "Advanced RAG System Overview",
        "content": "The Advanced RAG System provides advanced knowledge retrieval capabilities.",
        "source": "System Documentation",
        "category": "technical",
        "confidence": 0.95,
        "timestamp": datetime.now().isoformat(),
    },
    {
        "id": "2",
        "title": "Document Upload and Processing",
        "content": "Upload documents in various formats for processing and indexing.",
        "source": "Feature Guide",
        "category": "technical",
        "confidence": 0.88,
        "timestamp": datetime.now().isoformat(),
    },
    {
        "id": "3",
        "title": "Web Search Integration",
        "content": "Search the web for real-time information and integrate results.",
        "source": "Integration Guide",
        "category": "technical",
        "confidence": 0.82,
        "timestamp": datetime.now().isoformat(),
    },
]

MOCK_SOURCES = [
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
]

# Authentication
async def get_current_user(token: str = Depends(security)):
    if token is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    return {"user_id": "test_user", "token": token.credentials}

# Endpoints
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {"ps4": "active", "ps5": "active", "ps6": "active"}
    }

@app.post("/api/v1/ps4-ps5-ps6/ps4/search")
async def ps4_search(request: SearchRequest, current_user: Dict = Depends(get_current_user)):
    """Search the knowledge base"""
    print(f"PS4 search request: {request.query}")
    
    # Filter results based on query
    filtered_results = []
    for result in MOCK_RESULTS:
        if request.query.lower() in result["title"].lower() or request.query.lower() in result["content"].lower():
            filtered_results.append(result)
    
    # If no exact matches, return all results
    if not filtered_results:
        filtered_results = MOCK_RESULTS[:request.max_results]
    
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
    print("PS4 sources request")
    
    return {
        "status": "success",
        "service": "PS4 Advanced RAG System",
        "sources": MOCK_SOURCES,
        "total_sources": len(MOCK_SOURCES),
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

@app.get("/")
async def root():
    return {
        "message": "Welcome to Medoli AI - PS4-PS5-PS6 Services",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    uvicorn.run("working_backend:app", host="0.0.0.0", port=8000, reload=True) 