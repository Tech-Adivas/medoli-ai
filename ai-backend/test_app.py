from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Dict, Any
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For testing only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/v1/ps4-ps5-ps6/ps4/upload-document")
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form("TEXT")
) -> Dict[str, Any]:
    """
    Upload a document
    """
    logger.info("Endpoint called: /api/v1/ps4-ps5-ps6/ps4/upload-document")
    logger.info(f"Headers: {file.headers}")
    logger.info(f"Document type: {document_type}")
    try:
        logger.info(f"Received upload request for file: {file.filename}")
        
        # Read file content
        content = await file.read()
        content_length = len(content)
        
        logger.info(f"File size: {content_length} bytes")
        
        response = {
            "status": "success",
            "message": "Document uploaded and processing started",
            "filename": file.filename,
            "document_type": document_type,
            "file_size": content_length,
            "timestamp": datetime.now().isoformat(),
            "document_id": "test_123"  # Dummy ID for testing
        }
        
        logger.info(f"Upload successful: {response}")
        return JSONResponse(content=response)
        
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/ps4-ps5-ps6/ps4/document/{document_id}/status")
async def get_document_status(document_id: str) -> Dict[str, Any]:
    """
    Get document processing status
    """
    logger.info(f"Checking status for document: {document_id}")
    
    # For testing, always return completed
    return {
        "status": "completed",
        "document_id": document_id,
        "timestamp": datetime.now().isoformat()
    }