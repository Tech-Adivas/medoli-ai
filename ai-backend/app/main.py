from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
import io
import os
import uuid
from PyPDF2 import PdfReader
import json
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Advanced RAG System API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory if it doesn't exist
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# In-memory storage for documents and their metadata
class DocumentStore:
    def __init__(self):
        self.documents: Dict[str, Dict[str, Any]] = {}
        self.processing_status: Dict[str, str] = {}
    
    def add_document(self, doc_id: str, document: Dict[str, Any]) -> None:
        self.documents[doc_id] = document
        self.processing_status[doc_id] = "completed"
    
    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        return self.documents.get(doc_id)
    
    def get_status(self, doc_id: str) -> str:
        return self.processing_status.get(doc_id, "not_found")
    
    def search(self, query: str, doc_ids: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        results = []
        query_lower = query.lower()
        
        # Determine which documents to search
        docs_to_search = {
            doc_id: doc for doc_id, doc in self.documents.items()
            if not doc_ids or doc_id in doc_ids
        }
        
        for doc_id, doc in docs_to_search.items():
            content = doc.get('content', '').lower()
            if query_lower in content:
                # Find the context around the match
                match_idx = content.find(query_lower)
                start_idx = max(0, match_idx - 100)
                end_idx = min(len(content), match_idx + len(query_lower) + 100)
                context = content[start_idx:end_idx]
                
                # Create a simple answer by taking the sentence containing the query
                sentences = content.split('.')
                answer = next((s.strip() + '.' for s in sentences if query_lower in s.lower()), '')
                
                results.append({
                    "id": doc_id,
                    "title": doc.get('filename', 'Untitled'),
                    "content": context,
                    "source": "Uploaded Documents",
                    "category": doc.get('document_type', 'unknown'),
                    "confidence": 0.9,
                    "answer": answer or f"Found match in context: {context}",
                    "timestamp": doc.get('timestamp'),
                    "metadata": {
                        "upload_date": doc.get('timestamp'),
                        "file_size": doc.get('file_size')
                    }
                })
        
        return results

# Initialize document store
document_store = DocumentStore()

def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF content."""
    try:
        pdf_content = io.BytesIO(file_content)
        pdf_reader = PdfReader(pdf_content)
        
        text_content = []
        for i, page in enumerate(pdf_reader.pages):
            page_text = page.extract_text()
            text_content.append(page_text)
            logger.info(f"Page {i+1}: Extracted {len(page_text)} characters")
        
        full_text = "\n".join(text_content)
        logger.info(f"Total extracted text length: {len(full_text)} characters")
        return full_text
    except Exception as e:
        logger.error(f"Failed to extract text from PDF: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail="Failed to extract text from PDF. Make sure it's a valid PDF file."
        )

@app.post("/api/v1/ps4-ps5-ps6/ps4/upload-document")
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form("TEXT")
) -> Dict[str, Any]:
    """Upload and process a document."""
    try:
        logger.info(f"Received upload request for file: {file.filename}")
        logger.info(f"Content type: {file.content_type}")
        
        # Read file content
        content = await file.read()
        content_length = len(content)
        logger.info(f"File size: {content_length} bytes")
        
        # Generate document ID
        document_id = str(uuid.uuid4())
        
        # Save file to disk
        file_path = UPLOAD_DIR / f"{document_id}_{file.filename}"
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Extract text based on file type
        if file.content_type == 'application/pdf':
            text_content = extract_text_from_pdf(content)
        else:
            try:
                text_content = content.decode('utf-8')
            except UnicodeDecodeError:
                raise HTTPException(
                    status_code=400,
                    detail="File must be a PDF or UTF-8 encoded text file"
                )
        
        # Store document
        document = {
            "filename": file.filename,
            "document_type": document_type,
            "content": text_content,
            "file_size": content_length,
            "file_path": str(file_path),
            "content_type": file.content_type,
            "timestamp": datetime.now().isoformat()
        }
        document_store.add_document(document_id, document)
        
        response = {
            "status": "success",
            "message": "Document uploaded and processing started",
            "document_id": document_id,
            "filename": file.filename,
            "document_type": document_type,
            "file_size": content_length,
            "timestamp": document["timestamp"]
        }
        
        logger.info(f"Upload successful: {response}")
        return JSONResponse(content=response)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        logger.error(f"Exception type: {type(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/ps4-ps5-ps6/ps4/document/{document_id}/status")
async def get_document_status(document_id: str) -> Dict[str, Any]:
    """Get document processing status."""
    logger.info(f"Checking status for document: {document_id}")
    
    status = document_store.get_status(document_id)
    if status == "not_found":
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "status": status,
        "document_id": document_id,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/ps4-ps5-ps6/ps4/search")
async def search_knowledge_base(query_data: Dict[str, Any]) -> Dict[str, Any]:
    """Search through documents."""
    try:
        query = query_data.get('query', '')
        category = query_data.get('category', 'all')
        max_results = query_data.get('max_results', 20)
        document_ids = query_data.get('document_ids', [])
        
        logger.info(f"Search request - Query: '{query}', Category: {category}")
        logger.info(f"Document IDs filter: {document_ids}")
        
        if not query.strip():
            raise HTTPException(status_code=400, detail="Search query is required")
        
        # Search documents
        results = document_store.search(query, document_ids)
        
        # Limit results
        results = results[:max_results]
        
        response = {
            "status": "success",
            "service": "PS4 Advanced RAG System",
            "query": query,
            "category": category,
            "results": results,
            "total_results": len(results),
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Search completed. Found {len(results)} results.")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.get("/api/v1/ps4-ps5-ps6/ps4/sources")
async def get_knowledge_sources() -> Dict[str, Any]:
    """Get available knowledge sources."""
    try:
        # Get list of uploaded documents
        sources = []
        for doc_id, doc in document_store.documents.items():
            sources.append({
                "id": doc_id,
                "name": doc.get('filename', 'Untitled'),
                "description": f"Uploaded document ({doc.get('content_type', 'unknown type')})",
                "category": doc.get('document_type', 'unknown'),
                "status": "active",
                "last_updated": doc.get('timestamp')
            })
        
        return {
            "status": "success",
            "service": "PS4 Advanced RAG System",
            "sources": sources,
            "total_sources": len(sources),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get knowledge sources: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get knowledge sources: {str(e)}"
        )

@app.get("/api/v1/ps4-ps5-ps6/ps4/health")
async def health_check() -> Dict[str, Any]:
    """Health check endpoint."""
    try:
        return {
            "status": "success",
            "service": "PS4 Advanced RAG System",
            "health": {
                "status": "active",
                "message": "Service is running",
                "document_count": len(document_store.documents),
                "timestamp": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "error",
            "service": "PS4 Advanced RAG System",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }