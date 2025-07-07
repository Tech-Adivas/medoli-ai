"""
Medora AI - AI-First Healthcare Assistant
Real-time AI conversation with HIPAA/DPDP/GDPR compliance
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional

try:
    from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.middleware.trustedhost import TrustedHostMiddleware
    from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
    from fastapi.responses import StreamingResponse
    import uvicorn
    from pydantic import BaseModel
except ImportError as e:
    print(f"Missing required dependency: {e}")
    print("Please install required packages: pip install fastapi uvicorn pydantic")
    raise
import structlog

from app.core.config import settings
from app.core.security import verify_token
from app.core.compliance import ComplianceMiddleware
from app.services.ai_conversation import AIConversationService
from app.services.medical_ai import MedicalAIService
from app.services.voice_ai import VoiceAIService
from app.services.compliance_audit import ComplianceAuditService
from app.models.conversation import ConversationMessage, AIResponse
from app.models.medical import MedicalQuery, MedicalAnalysis
from app.models.user import User, UserCreate, UserLogin
from app.database import init_db, get_db
from app.websocket_manager import WebSocketManager

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Global services
ai_conversation_service = AIConversationService()
medical_ai_service = MedicalAIService()
voice_ai_service = VoiceAIService()
compliance_audit_service = ComplianceAuditService()
websocket_manager = WebSocketManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting Medora AI Healthcare Assistant")
    await init_db()
    await ai_conversation_service.initialize()
    await medical_ai_service.initialize()
    await voice_ai_service.initialize()
    logger.info("Medora AI Healthcare Assistant started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Medora AI Healthcare Assistant")
    await websocket_manager.disconnect_all()

# Create FastAPI app
app = FastAPI(
    title="Medora AI Healthcare Assistant",
    description="AI-First Healthcare Assistant with Real-time Conversations",
    version="1.0.0",
    lifespan=lifespan
)

# Security middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Compliance middleware
app.add_middleware(ComplianceMiddleware)

# Security
security = HTTPBearer()

# Pydantic models
class HealthCheck(BaseModel):
    status: str
    version: str
    ai_models_loaded: bool

class ConversationRequest(BaseModel):
    message: str
    language: str = "en"
    context: Dict[str, Any] = {}
    user_id: Optional[str] = None

class VoiceRequest(BaseModel):
    audio_data: str  # Base64 encoded audio
    language: str = "en"
    user_id: Optional[str] = None

class MedicalImageRequest(BaseModel):
    image_data: str  # Base64 encoded image
    image_type: str  # X-RAY, ECG, ULTRASOUND, etc.
    user_id: Optional[str] = None

@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint"""
    return HealthCheck(
        status="healthy",
        version="1.0.0",
        ai_models_loaded=ai_conversation_service.is_initialized()
    )

@app.post("/auth/register")
async def register_user(user: UserCreate):
    """Register new user with compliance checks"""
    try:
        # Compliance audit
        await compliance_audit_service.audit_user_registration(user)
        
        # Create user with encrypted data
        created_user = await ai_conversation_service.create_user(user)
        
        logger.info("User registered successfully", user_id=created_user.id)
        return {"message": "User registered successfully", "user_id": created_user.id}
    except Exception as e:
        logger.error("User registration failed", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/auth/login")
async def login_user(user: UserLogin):
    """Authenticate user"""
    try:
        token = await ai_conversation_service.authenticate_user(user)
        logger.info("User logged in successfully", user_id=user.email)
        return {"access_token": token, "token_type": "bearer"}
    except Exception as e:
        logger.error("User login failed", error=str(e))
        raise HTTPException(status_code=401, detail="Invalid credentials")

@app.websocket("/ws/conversation/{user_id}")
async def websocket_conversation(websocket: WebSocket, user_id: str):
    """Real-time AI conversation WebSocket endpoint"""
    await websocket_manager.connect(websocket, user_id)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            message = ConversationMessage(**data)
            
            # Compliance audit
            await compliance_audit_service.audit_conversation(user_id, message)
            
            # Process with AI
            ai_response = await ai_conversation_service.process_message(
                user_id=user_id,
                message=message.message,
                language=message.language,
                context=message.context
            )
            
            # Send AI response
            await websocket.send_json(ai_response.dict())
            
            # Log conversation for compliance
            await compliance_audit_service.log_conversation(user_id, message, ai_response)
            
    except WebSocketDisconnect:
        await websocket_manager.disconnect(user_id)
        logger.info("WebSocket disconnected", user_id=user_id)

@app.post("/conversation/chat")
async def chat_conversation(request: ConversationRequest, token: HTTPAuthorizationCredentials = Depends(security)):
    """HTTP endpoint for AI conversation"""
    try:
        # Verify token and get user
        payload = verify_token(token.credentials) if token else None
        user_id = payload.get("sub", "anonymous") if payload else "anonymous"
        
        # Compliance audit
        await compliance_audit_service.audit_conversation(user_id, request)
        
        # Process with AI
        response = await ai_conversation_service.process_message(
            user_id=user_id or "anonymous",
            message=request.message,
            language=request.language,
            context=request.context
        )
        
        # Log for compliance
        await compliance_audit_service.log_conversation(user_id, request, response)
        
        return response
        
    except Exception as e:
        logger.error("Conversation failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/conversation/stream")
async def stream_conversation(request: ConversationRequest, token: HTTPAuthorizationCredentials = Depends(security)):
    """Streaming AI conversation endpoint"""
    try:
        payload = verify_token(token.credentials) if token else None
        user_id = payload.get("sub", "anonymous") if payload else "anonymous"
        
        async def generate_response():
            async for chunk in ai_conversation_service.stream_response(
                user_id=user_id or "anonymous",
                message=request.message,
                language=request.language,
                context=request.context
            ):
                yield f"data: {chunk}\n\n"
        
        return StreamingResponse(
            generate_response(),
            media_type="text/plain",
            headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
        )
        
    except Exception as e:
        logger.error("Streaming conversation failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/voice/speech-to-text")
async def speech_to_text(request: VoiceRequest, token: HTTPAuthorizationCredentials = Depends(security)):
    """Convert speech to text"""
    try:
        payload = verify_token(token.credentials) if token else None
        user_id = payload.get("sub", "anonymous") if payload else "anonymous"
        
        text = await voice_ai_service.speech_to_text(
            audio_data=request.audio_data,
            language=request.language
        )
        
        # Process with AI conversation
        ai_response = await ai_conversation_service.process_message(
            user_id=user_id or "anonymous",
            message=text,
            language=request.language
        )
        
        return {
            "transcribed_text": text,
            "ai_response": ai_response
        }
        
    except Exception as e:
        logger.error("Speech to text failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/voice/text-to-speech")
async def text_to_speech(request: ConversationRequest, token: HTTPAuthorizationCredentials = Depends(security)):
    """Convert text to speech"""
    try:
        payload = verify_token(token.credentials) if token else None
        user_id = payload.get("sub", "anonymous") if payload else "anonymous"
        
        # Get AI response
        ai_response = await ai_conversation_service.process_message(
            user_id=user_id or "anonymous",
            message=request.message,
            language=request.language
        )
        
        # Convert to speech
        audio_data = await voice_ai_service.text_to_speech(
            text=ai_response.response,
            language=request.language
        )
        
        return {
            "audio_data": audio_data,
            "ai_response": ai_response
        }
        
    except Exception as e:
        logger.error("Text to speech failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/medical/analyze-image")
async def analyze_medical_image(request: MedicalImageRequest, token: HTTPAuthorizationCredentials = Depends(security)):
    """Analyze medical images using AI"""
    try:
        payload = verify_token(token.credentials) if token else None
        user_id = payload.get("sub", "anonymous") if payload else "anonymous"
        
        # Compliance audit for medical data
        await compliance_audit_service.audit_medical_data_access(user_id, "image_analysis")
        
        # Analyze medical image
        analysis = await medical_ai_service.analyze_medical_image(
            image_data=request.image_data,
            image_type=request.image_type,
            user_id=user_id or "anonymous"
        )
        
        # Log medical analysis for compliance
        await compliance_audit_service.log_medical_analysis(user_id, analysis)
        
        return analysis
        
    except Exception as e:
        logger.error("Medical image analysis failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/medical/symptom-analysis")
async def analyze_symptoms(request: ConversationRequest, token: HTTPAuthorizationCredentials = Depends(security)):
    """Analyze symptoms using AI"""
    try:
        payload = verify_token(token.credentials) if token else None
        user_id = payload.get("sub", "anonymous") if payload else "anonymous"
        
        # Analyze symptoms
        analysis = await medical_ai_service.analyze_symptoms(
            symptoms=request.message,
            language=request.language,
            user_id=user_id or "anonymous"
        )
        
        # Log for compliance
        await compliance_audit_service.log_medical_analysis(user_id, analysis)
        
        return analysis
        
    except Exception as e:
        logger.error("Symptom analysis failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/medical/nutrition-suggestions")
async def get_nutrition_suggestions(request: ConversationRequest, token: HTTPAuthorizationCredentials = Depends(security)):
    """Get AI-powered nutrition suggestions"""
    try:
        payload = verify_token(token.credentials) if token else None
        user_id = payload.get("sub", "anonymous") if payload else "anonymous"
        
        suggestions = await medical_ai_service.get_nutrition_suggestions(
            user_profile=request.context,
            language=request.language,
            user_id=user_id or "anonymous"
        )
        
        return suggestions
        
    except Exception as e:
        logger.error("Nutrition suggestions failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/compliance/audit-logs")
async def get_audit_logs(token: HTTPAuthorizationCredentials = Depends(security)):
    """Get compliance audit logs (admin only)"""
    try:
        payload = verify_token(token.credentials) if token else None
        user_id = payload.get("sub", "anonymous") if payload else "anonymous"
        
        # Check if user is admin
        if not await ai_conversation_service.is_admin(user_id):
            raise HTTPException(status_code=403, detail="Admin access required")
        
        logs = await compliance_audit_service.get_audit_logs(user_id)
        return logs
        
    except Exception as e:
        logger.error("Audit logs retrieval failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/user/data/{user_id}")
async def delete_user_data(user_id: str, token: HTTPAuthorizationCredentials = Depends(security)):
    """Delete user data for GDPR compliance"""
    try:
        payload = verify_token(token.credentials) if token else None
        requesting_user = payload.get("sub") if payload else None
        
        # Check if user is requesting their own data or is admin
        if requesting_user and requesting_user != user_id and not await ai_conversation_service.is_admin(requesting_user):
            raise HTTPException(status_code=403, detail="Unauthorized")
        
        # Anonymize and delete user data
        await compliance_audit_service.delete_user_data(user_id)
        await ai_conversation_service.delete_user_data(user_id)
        
        return {"message": "User data deleted successfully"}
        
    except Exception as e:
        logger.error("User data deletion failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )                    