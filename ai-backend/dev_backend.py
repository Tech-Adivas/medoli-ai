from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
from datetime import datetime
import uvicorn
import os
import uuid

app = FastAPI(title="Medoli AI Development Backend", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class ChatRequest(BaseModel):
    message: str
    context: str = ""
    userId: str = "demo-user"

class MedicalAnalysisRequest(BaseModel):
    text: str
    analysisType: str = "general"
    userId: str = "demo-user"

class SymptomAnalysisRequest(BaseModel):
    symptoms: List[str]
    patientContext: Dict[str, Any] = {}
    userId: str = "demo-user"

# Mock data
MOCK_KNOWLEDGE_SOURCES = [
    {
        "id": "1",
        "name": "Medical Knowledge Base",
        "description": "Comprehensive medical information database",
        "category": "medical",
        "status": "active",
        "last_updated": datetime.now().isoformat(),
    },
    {
        "id": "2", 
        "name": "AI Provider Integration",
        "description": "Direct access to multiple AI providers",
        "category": "ai",
        "status": "active",
        "last_updated": datetime.now().isoformat(),
    },
]

# Debug middleware to log all requests
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"🔍 Request: {request.method} {request.url}")
    print(f"   Headers: {dict(request.headers)}")
    response = await call_next(request)
    print(f"   Response: {response.status_code}")
    return response

# Endpoints
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {"ps4": "active", "ps5": "active", "ps6": "active"}
    }

@app.get("/debug")
async def debug_info():
    """Debug endpoint to show server info"""
    return {
        "server": "Medoli AI Development Backend",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "/health",
            "/debug", 
            "/api/v1/ps4-ps5-ps6/ps4/chat",
            "/api/v1/ps4-ps5-ps6/ps4/upload",
            "/api/v1/ps4-ps5-ps6/ps4/upload/document",
            "/api/enhanced-rag/upload-document",
            "/upload"
        ]
    }

@app.post("/api/v1/ps4-ps5-ps6/ps4/chat")
async def chat_endpoint(request: ChatRequest):
    """Chat endpoint for AI conversations"""
    return {
        "response": f"AI Response to: {request.message}",
        "confidence": 0.85,
        "intent": "conversation",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/ps4-ps5-ps6/ps4/analyze")
async def analyze_medical_text(request: MedicalAnalysisRequest):
    """Analyze medical text"""
    return {
        "id": "analysis_123",
        "imageType": "none",
        "analysisResult": {
            "summary": f"Analysis of: {request.text}",
            "keywords": ["medical", "analysis"],
            "confidence": 0.9
        },
        "aiExplanation": f"AI analysis of the provided text: {request.text}",
        "confidenceScore": 0.9,
        "severityLevel": "low",
        "createdAt": datetime.now().isoformat()
    }

@app.post("/api/v1/ps4-ps5-ps6/ps4/symptoms")
async def analyze_symptoms(request: SymptomAnalysisRequest):
    """Analyze symptoms"""
    return {
        "symptoms": request.symptoms,
        "analysis": {
            "possible_conditions": ["Common cold", "Seasonal allergies"],
            "recommendations": ["Rest", "Stay hydrated"],
            "severity": "mild"
        },
        "confidence": 0.8,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/ps4-ps5-ps6/ps4/sources")
async def get_knowledge_sources():
    """Get available knowledge sources"""
    return {
        "status": "success",
        "sources": MOCK_KNOWLEDGE_SOURCES,
        "total_count": len(MOCK_KNOWLEDGE_SOURCES),
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/ps4-ps5-ps6/ps4/search")
async def search_knowledge_base(request: Dict[str, Any]):
    """Search knowledge base"""
    query = request.get("query", "")
    return {
        "status": "success",
        "results": [
            {
                "id": "1",
                "title": f"Search result for: {query}",
                "content": f"Content related to: {query}",
                "source": "Knowledge Base",
                "category": "general",
                "relevance_score": 0.9,
                "metadata": {}
            }
        ],
        "total_count": 1,
        "query": query,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/ps4-ps5-ps6/ps4/upload")
async def upload_file(
    file: UploadFile = File(...),
    type: str = Form(...),
    userId: str = Form(...)
):
    """Upload file endpoint"""
    try:
        print(f"📁 Upload request received: {file.filename}, type: {type}, userId: {userId}")
        
        # Create uploads directory if it doesn't exist
        upload_dir = "uploads"
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1] if file.filename else ""
        filename = f"{file_id}{file_extension}"
        file_path = os.path.join(upload_dir, filename)
        
        # Save the file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        print(f"✅ File saved: {file_path} ({len(content)} bytes)")
        
        # Return success response
        return {
            "success": True,
            "file_id": file_id,
            "filename": file.filename,
            "file_path": file_path,
            "file_size": len(content),
            "file_type": type,
            "uploaded_at": datetime.now().isoformat(),
            "message": f"File {file.filename} uploaded successfully"
        }
        
    except Exception as e:
        print(f"❌ Upload failed: {str(e)}")
        return {
            "success": False,
            "error": f"Failed to upload file: {str(e)}",
            "message": "Upload failed"
        }

@app.post("/api/v1/ps4-ps5-ps6/ps4/upload/document")
async def upload_document(
    file: UploadFile = File(...),
    analysis_type: str = Form("general"),
    userId: str = Form(...)
):
    """Upload document for analysis"""
    try:
        print(f"📄 Document upload request: {file.filename}, analysis_type: {analysis_type}, userId: {userId}")
        
        # Create uploads directory if it doesn't exist
        upload_dir = "uploads"
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1] if file.filename else ""
        filename = f"{file_id}{file_extension}"
        file_path = os.path.join(upload_dir, filename)
        
        # Save the file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        print(f"✅ Document saved: {file_path} ({len(content)} bytes)")
        
        # Return success response with analysis info
        return {
            "success": True,
            "file_id": file_id,
            "filename": file.filename,
            "file_path": file_path,
            "file_size": len(content),
            "analysis_type": analysis_type,
            "uploaded_at": datetime.now().isoformat(),
            "message": f"Document {file.filename} uploaded for {analysis_type} analysis"
        }
        
    except Exception as e:
        print(f"❌ Document upload failed: {str(e)}")
        return {
            "success": False,
            "error": f"Failed to upload document: {str(e)}",
            "message": "Document upload failed"
        }

@app.post("/api/enhanced-rag/upload-document")
async def upload_document_enhanced_rag(
    file: UploadFile = File(...),
    userId: str = Form(...)
):
    """Upload document for enhanced RAG processing"""
    try:
        print(f"🧠 Enhanced RAG upload request: {file.filename}, userId: {userId}")
        
        # Create uploads directory if it doesn't exist
        upload_dir = "uploads"
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1] if file.filename else ""
        filename = f"{file_id}{file_extension}"
        file_path = os.path.join(upload_dir, filename)
        
        # Save the file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        print(f"✅ Enhanced RAG file saved: {file_path} ({len(content)} bytes)")
        
        # Return success response
        return {
            "success": True,
            "file_id": file_id,
            "filename": file.filename,
            "file_path": file_path,
            "file_size": len(content),
            "uploaded_at": datetime.now().isoformat(),
            "message": f"Document {file.filename} uploaded for enhanced RAG processing",
            "processing_status": "queued"
        }
        
    except Exception as e:
        print(f"❌ Enhanced RAG upload failed: {str(e)}")
        return {
            "success": False,
            "error": f"Failed to upload document: {str(e)}",
            "message": "Enhanced RAG upload failed"
        }

@app.post("/upload")
async def simple_upload(
    file: UploadFile = File(...),
    type: str = Form("text"),
    userId: str = Form("demo-user")
):
    """Simple upload endpoint for compatibility"""
    try:
        print(f"📤 Simple upload request: {file.filename}, type: {type}, userId: {userId}")
        
        # Create uploads directory if it doesn't exist
        upload_dir = "uploads"
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1] if file.filename else ""
        filename = f"{file_id}{file_extension}"
        file_path = os.path.join(upload_dir, filename)
        
        # Save the file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        print(f"✅ Simple upload file saved: {file_path} ({len(content)} bytes)")
        
        # Return success response
        return {
            "success": True,
            "file_id": file_id,
            "filename": file.filename,
            "file_path": file_path,
            "file_size": len(content),
            "file_type": type,
            "uploaded_at": datetime.now().isoformat(),
            "message": f"File {file.filename} uploaded successfully"
        }
        
    except Exception as e:
        print(f"❌ Simple upload failed: {str(e)}")
        return {
            "success": False,
            "error": f"Failed to upload file: {str(e)}",
            "message": "Upload failed"
        }

@app.get("/")
async def root():
    return {"message": "Medoli AI Development Backend", "status": "running"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 