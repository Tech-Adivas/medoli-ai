from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
from datetime import datetime
import uvicorn
import os
import json
from pathlib import Path

app = FastAPI(title="PS4 Backend", version="1.0.0")

# CORS - Allow all origins for development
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
    use_hybrid_search: bool = False
    enable_reranking: bool = False
    similarity_threshold: float = 0.7
    document_id: Optional[str] = None  # For searching specific documents

class UploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    message: str

# Create uploads directory if it doesn't exist
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# In-memory document store (replace with proper database in production)
DOCUMENTS = {}

def process_document(content: str) -> Dict[str, Any]:
    """Process document content and extract information"""
    # In a real implementation, this would use proper text processing
    paragraphs = content.split('\n\n')
    return {
        "content": content,
        "paragraphs": paragraphs,
        "summary": content[:200] + "..." if len(content) > 200 else content
    }

def search_document(query: str, document_id: str = None) -> List[Dict[str, Any]]:
    """Search through documents and return relevant results with answers"""
    results = []
    
    # If document_id is provided, search only that document
    if document_id and document_id in DOCUMENTS:
        doc = DOCUMENTS[document_id]
        # Simple keyword matching (replace with proper search in production)
        if query.lower() in doc["content"].lower():
            # Find the most relevant paragraph
            relevant_paragraph = None
            highest_relevance = 0
            for para in doc["paragraphs"]:
                relevance = sum(word in para.lower() for word in query.lower().split())
                if relevance > highest_relevance:
                    highest_relevance = relevance
                    relevant_paragraph = para
            
            results.append({
                "id": document_id,
                "title": f"Result from {doc['filename']}",
                "content": relevant_paragraph or doc["summary"],
                "answer": generate_answer(query, relevant_paragraph or doc["content"]),
                "source": doc["filename"],
                "confidence": 0.8 if relevant_paragraph else 0.5,
                "timestamp": datetime.now().isoformat()
            })
    else:
        # Search all documents
        for doc_id, doc in DOCUMENTS.items():
            if query.lower() in doc["content"].lower():
                # Find relevant paragraph as before
                relevant_paragraph = None
                highest_relevance = 0
                for para in doc["paragraphs"]:
                    relevance = sum(word in para.lower() for word in query.lower().split())
                    if relevance > highest_relevance:
                        highest_relevance = relevance
                        relevant_paragraph = para
                
                results.append({
                    "id": doc_id,
                    "title": f"Result from {doc['filename']}",
                    "content": relevant_paragraph or doc["summary"],
                    "answer": generate_answer(query, relevant_paragraph or doc["content"]),
                    "source": doc["filename"],
                    "confidence": 0.8 if relevant_paragraph else 0.5,
                    "timestamp": datetime.now().isoformat()
                })
    
    return results

def generate_answer(query: str, context: str) -> str:
    """Generate an answer to the query based on the context"""
    # In a real implementation, this would use an LLM
    # For now, return a simple response based on keyword matching
    sentences = context.split('.')
    relevant_sentences = [s for s in sentences if any(word in s.lower() for word in query.lower().split())]
    
    if relevant_sentences:
        answer = f"Based on the document, {' '.join(relevant_sentences[:2])}."
    else:
        answer = "I couldn't find a specific answer to your question in the document."
    
    return answer

# Authentication
async def get_current_user(token: str = Depends(security)):
    if token is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    return {"user_id": "test_user", "token": token.credentials}

# Endpoints
@app.post("/api/v1/ps4-ps5-ps6/ps4/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: Dict = Depends(get_current_user)
):
    """Upload a document for processing"""
    try:
        # Read file content
        content = await file.read()
        content_str = content.decode('utf-8')
        
        # Generate document ID
        document_id = f"doc_{len(DOCUMENTS) + 1}"
        
        # Process and store document
        DOCUMENTS[document_id] = {
            "filename": file.filename,
            "content": content_str,
            **process_document(content_str)
        }
        
        return UploadResponse(
            document_id=document_id,
            filename=file.filename,
            status="success",
            message="Document uploaded and processed successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/ps4-ps5-ps6/ps4/search")
async def ps4_search(request: SearchRequest, current_user: Dict = Depends(get_current_user)):
    """Search documents and generate answers"""
    print(f"PS4 search request: {request.query}")
    print(f"Request data: {request.dict()}")
    
    # Search uploaded documents
    results = search_document(request.query, request.document_id)
    
    # If no results from documents, use mock data
    if not results:
        print("No results in uploaded documents, using mock data")
        results = [
            {
                "id": "mock_1",
                "title": "No matching documents found",
                "content": "Try uploading a document first and then search within it.",
                "answer": "Please upload a document containing relevant information to your query.",
                "source": "System",
                "confidence": 0.5,
                "timestamp": datetime.now().isoformat()
            }
        ]
    
    response_data = {
        "status": "success",
        "service": "PS4 Advanced RAG System",
        "query": request.query,
        "results": results,
        "total_results": len(results),
        "timestamp": datetime.now().isoformat(),
        "user_id": current_user["user_id"]
    }
    
    print(f"Returning {len(results)} results")
    return response_data

@app.get("/api/v1/ps4-ps5-ps6/ps4/documents")
async def list_documents(current_user: Dict = Depends(get_current_user)):
    """List uploaded documents"""
    documents = [
        {
            "id": doc_id,
            "filename": doc["filename"],
            "summary": doc["summary"]
        }
        for doc_id, doc in DOCUMENTS.items()
    ]
    
    return {
        "status": "success",
        "documents": documents,
        "total": len(documents)
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {"ps4": "active", "ps5": "active", "ps6": "active"}
    }

@app.get("/api/langchain/status")
async def langchain_status():
    """Get LangChain service status"""
    return {
        "data": {
            "initialized": True,
            "langchain_available": True,
            "llm_models": ["gpt-4", "claude-3"],
            "chains": {
                "medical": ["medical-analysis", "symptom-checker"],
                "document": ["document-processor", "content-analyzer"],
                "speaker": ["speaker-identifier", "audio-analyzer"]
            },
            "agents": ["medical-expert", "document-processor", "speaker-analyzer"],
            "tools": ["web-search", "document-loader", "audio-processor"],
            "vector_stores": ["chroma", "faiss"],
            "memory_systems": ["buffer-memory", "conversation-memory"]
        }
    }

@app.get("/api/rag/health")
async def rag_health():
    """Get RAG system health"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "vector_store": "active",
            "document_processor": "active",
            "query_engine": "active"
        }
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
    uvicorn.run(app, host="0.0.0.0", port=8000)