#!/usr/bin/env python3
"""
Simple PS4 Advanced RAG System Server
Standalone server for testing PS4 functionality
"""

import asyncio
import json
import time
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
from dataclasses import dataclass, field
from enum import Enum

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security scheme
security = HTTPBearer()

# Mock user for testing
MOCK_USER = {
    "id": "test_user_123",
    "email": "test@medoli.ai",
    "role": "user",
    "permissions": ["read", "write"]
}

def verify_token(token: str):
    """Verify JWT token"""
    try:
        # For testing, accept any token that starts with "test_token_"
        if token.startswith("test_token_"):
            return {
                "sub": "test@medoli.ai",
                "user_id": "test_user_123",
                "role": "user",
                "exp": datetime.now().timestamp() + 86400,
                "iat": datetime.now().timestamp()
            }
        return None
    except Exception:
        return None

async def get_current_user(credentials = Depends(security)):
    """Get current authenticated user"""
    token = credentials.credentials
    payload = verify_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return MOCK_USER

# Request/Response models
class SearchRequest(BaseModel):
    query: str
    category: str = "all"
    max_results: int = 20

class SearchResult(BaseModel):
    id: str
    title: str
    content: str
    source: str
    category: str
    relevance_score: float
    metadata: Dict[str, Any] = {}

class SearchResponse(BaseModel):
    status: str
    results: List[SearchResult]
    total_count: int
    query: str
    timestamp: str

class KnowledgeSource(BaseModel):
    id: str
    name: str
    description: str
    category: str
    status: str
    last_updated: str

class SourcesResponse(BaseModel):
    status: str
    sources: List[KnowledgeSource]
    total_count: int
    timestamp: str

# PS4 RAG Service
class PS4RAGService:
    """PS4 Advanced RAG System Service"""
    
    def __init__(self):
        self.service_name = "PS4 Advanced RAG System"
        self.status = "active"
        self.search_history = []
        self.knowledge_sources = self._initialize_knowledge_sources()
        self.knowledge_base = self._initialize_knowledge_base()
        
    def _initialize_knowledge_sources(self) -> List[Dict[str, Any]]:
        """Initialize knowledge sources"""
        return [
            {
                "id": "source_1",
                "name": "Technical Documentation",
                "description": "Comprehensive technical documentation and guides",
                "category": "technical_docs",
                "status": "active",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": "source_2", 
                "name": "Research Papers Database",
                "description": "Academic and research papers across various domains",
                "category": "research_papers",
                "status": "active",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": "source_3",
                "name": "User Guides & Manuals",
                "description": "User-friendly guides and instruction manuals",
                "category": "user_guides", 
                "status": "active",
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": "source_4",
                "name": "API Documentation",
                "description": "Comprehensive API references and examples",
                "category": "api_docs",
                "status": "active", 
                "last_updated": datetime.now().isoformat()
            },
            {
                "id": "source_5",
                "name": "Tutorials & Examples",
                "description": "Step-by-step tutorials and code examples",
                "category": "tutorials",
                "status": "active",
                "last_updated": datetime.now().isoformat()
            }
        ]
    
    def _initialize_knowledge_base(self) -> List[Dict[str, Any]]:
        """Initialize sample knowledge base"""
        return [
            {
                "id": "kb_1",
                "title": "Machine Learning Fundamentals",
                "content": "Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. Key concepts include supervised learning, unsupervised learning, and reinforcement learning.",
                "source": "Technical Documentation",
                "category": "technical_docs",
                "relevance_score": 0.95,
                "metadata": {"tags": ["AI", "ML", "fundamentals"], "author": "Tech Team"}
            },
            {
                "id": "kb_2", 
                "title": "API Design Best Practices",
                "content": "RESTful API design principles include using proper HTTP methods, status codes, and resource naming conventions. APIs should be stateless, cacheable, and follow a layered system architecture.",
                "source": "API Documentation",
                "category": "api_docs",
                "relevance_score": 0.92,
                "metadata": {"tags": ["API", "REST", "design"], "author": "API Team"}
            },
            {
                "id": "kb_3",
                "title": "Data Science Workflow",
                "content": "The data science workflow typically involves data collection, cleaning, exploration, modeling, evaluation, and deployment. Each step requires careful consideration and validation.",
                "source": "Research Papers Database", 
                "category": "research_papers",
                "relevance_score": 0.88,
                "metadata": {"tags": ["data science", "workflow"], "author": "Research Team"}
            },
            {
                "id": "kb_4",
                "title": "Web Development Tutorial",
                "content": "Modern web development involves frontend frameworks like React, backend technologies like Node.js, and database systems. Understanding HTML, CSS, and JavaScript is fundamental.",
                "source": "Tutorials & Examples",
                "category": "tutorials", 
                "relevance_score": 0.85,
                "metadata": {"tags": ["web", "development", "tutorial"], "author": "Dev Team"}
            },
            {
                "id": "kb_5",
                "title": "Database Optimization",
                "content": "Database optimization techniques include proper indexing, query optimization, normalization, and caching strategies. Performance monitoring and regular maintenance are essential.",
                "source": "Technical Documentation",
                "category": "technical_docs",
                "relevance_score": 0.90,
                "metadata": {"tags": ["database", "optimization"], "author": "DB Team"}
            }
        ]

    async def search_knowledge_base(
        self,
        query: str,
        category: str = "all",
        max_results: int = 20
    ) -> List[Dict[str, Any]]:
        """Search the knowledge base"""
        logger.info(f"Searching knowledge base for: '{query}' in category: '{category}'")
        
        # Add to search history
        self.search_history.append({
            "query": query,
            "category": category,
            "timestamp": datetime.now().isoformat()
        })
        
        # Simulate search delay
        await asyncio.sleep(0.1)
        
        # Filter by category if specified
        if category.lower() != "all":
            filtered_kb = [item for item in self.knowledge_base if item["category"] == category]
        else:
            filtered_kb = self.knowledge_base
        
        # Simple keyword-based search
        query_lower = query.lower()
        results = []
        
        for item in filtered_kb:
            score = 0
            # Check title
            if query_lower in item["title"].lower():
                score += 0.8
            # Check content
            if query_lower in item["content"].lower():
                score += 0.6
            # Check tags
            for tag in item["metadata"].get("tags", []):
                if query_lower in tag.lower():
                    score += 0.4
            
            if score > 0:
                result = item.copy()
                result["relevance_score"] = min(score, 1.0)
                results.append(result)
        
        # Sort by relevance score
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        # Limit results
        results = results[:max_results]
        
        logger.info(f"Found {len(results)} results for query: '{query}'")
        return results

    async def get_knowledge_sources(self) -> List[Dict[str, Any]]:
        """Get available knowledge sources"""
        return self.knowledge_sources

    async def add_document(self, document: Dict[str, Any]) -> Dict[str, Any]:
        """Add a document to the knowledge base"""
        doc_id = f"kb_{len(self.knowledge_base) + 1}"
        document["id"] = doc_id
        document["relevance_score"] = 1.0
        document["metadata"] = document.get("metadata", {})
        
        self.knowledge_base.append(document)
        
        return {
            "id": doc_id,
            "status": "added",
            "timestamp": datetime.now().isoformat()
        }

# Initialize FastAPI app
app = FastAPI(title="PS4 Advanced RAG System API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize PS4 service
ps4_service = PS4RAGService()

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "PS4 Advanced RAG System",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

# PS4 endpoints
@app.post("/api/v1/ps4-ps5-ps6/ps4/search")
async def ps4_search_knowledge_base(
    query_data: Dict[str, Any],
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """Search the PS4 knowledge base"""
    try:
        logger.info(f"PS4 search request from user {current_user['id']}: {query_data.get('query', '')}")
        
        query = query_data.get('query', '')
        category = query_data.get('category', 'all')
        max_results = query_data.get('max_results', 20)
        
        if not query.strip():
            raise HTTPException(status_code=400, detail="Search query is required")
        
        results = await ps4_service.search_knowledge_base(
            query=query,
            category=category,
            max_results=max_results
        )
        
        return {
            "status": "success",
            "service": "PS4 Advanced RAG System",
            "query": query,
            "category": category,
            "results": results,
            "total_results": len(results),
            "timestamp": datetime.now().isoformat(),
            "user_id": current_user["id"]
        }
        
    except Exception as e:
        logger.error(f"PS4 search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.get("/api/v1/ps4-ps5-ps6/ps4/sources")
async def ps4_get_knowledge_sources(
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get PS4 knowledge sources"""
    try:
        logger.info(f"PS4 knowledge sources request from user {current_user['id']}")
        
        sources = await ps4_service.get_knowledge_sources()
        
        return {
            "status": "success",
            "service": "PS4 Advanced RAG System",
            "sources": sources,
            "total_sources": len(sources),
            "timestamp": datetime.now().isoformat(),
            "user_id": current_user["id"]
        }
        
    except Exception as e:
        logger.error(f"PS4 knowledge sources request failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get knowledge sources: {str(e)}")

@app.get("/api/v1/ps4-ps5-ps6/ps4/health")
async def ps4_health_check() -> Dict[str, Any]:
    """PS4 service health check"""
    return {
        "status": "success",
        "service": "PS4 Advanced RAG System",
        "service_status": ps4_service.status,
        "total_documents": len(ps4_service.knowledge_base),
        "total_sources": len(ps4_service.knowledge_sources),
        "search_history_count": len(ps4_service.search_history),
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/ps4-ps5-ps6/ps4/upload-document")
async def ps4_upload_document(
    file: UploadFile = File(...),
    document_type: str = Form("TEXT")
) -> Dict[str, Any]:
    """Upload a document to the PS4 RAG system"""
    try:
        logger.info(f"PS4 document upload: {file.filename}")
        
        # Read file content
        content = await file.read()
        
        # Process document
        document = {
            "title": file.filename,
            "content": content.decode('utf-8') if isinstance(content, bytes) else content,
            "source": "Uploaded Documents",
            "category": "technical_docs",
            "metadata": {
                "filename": file.filename,
                "upload_date": datetime.now().isoformat()
            }
        }
        
        result = await ps4_service.add_document(document)
        
        return {
            "status": "success",
            "service": "PS4 Advanced RAG System",
            "message": "Document uploaded and processing started",
            "document_id": result["id"],
            "filename": file.filename,
            "document_type": document_type,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"PS4 document upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Document upload failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001) 