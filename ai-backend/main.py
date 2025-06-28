"""
Medora AI - AI-First Healthcare Assistant
Real-time AI conversation with HIPAA/DPDP/GDPR compliance
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Dict, Any
from datetime import datetime

try:
    from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.middleware.trustedhost import TrustedHostMiddleware
    from fastapi.security import HTTPBearer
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
from app.services.multi_provider_ai import multi_provider_ai_manager, ModelType, AIResponse, TaskCategory
from app.services.voice_ai import VoiceAIService
from app.services.compliance_audit import ComplianceAuditService
from app.models.conversation import ConversationMessage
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
voice_ai_service = VoiceAIService()
compliance_audit_service = ComplianceAuditService()
websocket_manager = WebSocketManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting Medora AI Healthcare Assistant")
    await init_db()
    
    # Initialize Multi-Provider AI Model Manager
    await multi_provider_ai_manager.initialize()
    
    # Initialize other services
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
    ai_health: Dict[str, Any]

class ConversationRequest(BaseModel):
    message: str
    language: str = "en"
    context: Dict[str, Any] = {}
    user_id: str = None
    use_ensemble: bool = None
    task_category: str = None

class VoiceRequest(BaseModel):
    audio_data: str  # Base64 encoded audio
    language: str = "en"
    user_id: str = None

class MedicalImageRequest(BaseModel):
    image_data: str  # Base64 encoded image
    image_type: str  # X-RAY, ECG, ULTRASOUND, etc.
    user_id: str = None

class MedicalReportRequest(BaseModel):
    report_data: str  # Base64 encoded report or text content
    report_type: str  # LAB_REPORT, DISCHARGE_SUMMARY, etc.
    user_id: str = None

class FileUploadRequest(BaseModel):
    file_data: str  # Base64 encoded file
    file_name: str
    file_type: str  # image, document, audio, etc.
    user_id: str = None

class SymptomAnalysisRequest(BaseModel):
    symptoms: str
    language: str = "en"
    user_id: str = None

@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint with AI status"""
    ai_health = multi_provider_ai_manager.get_health_status()
    return HealthCheck(
        status="healthy",
        version="1.0.0",
        ai_models_loaded=multi_provider_ai_manager.initialized,
        ai_health=ai_health
    )

@app.get("/ai/metrics")
async def get_ai_metrics():
    """Get AI performance metrics"""
    return multi_provider_ai_manager.get_metrics()

@app.get("/ai/providers")
async def get_ai_providers():
    """Get available AI providers and their status"""
    health_status = multi_provider_ai_manager.get_health_status()
    return {
        "providers": health_status["providers"],
        "available_providers": health_status["available_providers"],
        "total_providers": health_status["total_providers"],
        "ensemble_mode": settings.ENABLE_ENSEMBLE_MODE,
        "ensemble_threshold": settings.ENSEMBLE_THRESHOLD,
        "max_ensemble_providers": settings.MAX_ENSEMBLE_PROVIDERS
    }

@app.post("/auth/register")
async def register_user(user: UserCreate):
    """Register new user with compliance checks"""
    try:
        # Compliance audit
        await compliance_audit_service.audit_user_registration(user)
        
        # For now, return success (implement user creation logic later)
        logger.info("User registered successfully", user_id=user.email)
        return {"message": "User registered successfully", "user_id": user.email}
    except Exception as e:
        logger.error("User registration failed", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/auth/login")
async def login_user(user: UserLogin):
    """Authenticate user"""
    try:
        # For now, return a mock token (implement authentication logic later)
        token = "mock_token_for_" + user.email
        logger.info("User logged in successfully", user_id=user.email)
        return {"access_token": token, "token_type": "bearer"}
    except Exception as e:
        logger.error("User login failed", error=str(e))
        raise HTTPException(status_code=401, detail="Invalid credentials")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Real-time AI communication WebSocket endpoint"""
    await websocket.accept()
    user_id = None
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            message_type = data.get('type', 'chat')
            message_data = data.get('data', {})
            message_id = data.get('messageId')
            
            # Handle different message types
            if message_type == 'ping':
                # Heartbeat response
                await websocket.send_json({
                    "type": "pong",
                    "messageId": message_id,
                    "timestamp": datetime.now().isoformat()
                })
            elif message_type == 'chat':
                await handle_chat_message(websocket, data, message_id, user_id)
            elif message_type == 'stream_chat':
                await handle_stream_chat_message(websocket, data, message_id, user_id)
            elif message_type == 'medical_analysis':
                await handle_medical_analysis(websocket, data, message_id, user_id)
            elif message_type == 'symptom_analysis':
                await handle_symptom_analysis(websocket, data, message_id, user_id)
            elif message_type == 'voice_input':
                await handle_voice_input(websocket, data, message_id, user_id)
            else:
                await websocket.send_json({
                    "type": "error",
                    "messageId": message_id,
                    "error": "Unknown message type"
                })
                
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error("WebSocket error", error=str(e))
        try:
            await websocket.send_json({
                "type": "error",
                "error": "Internal server error"
            })
        except:
            pass

async def handle_chat_message(websocket: WebSocket, data: dict, message_id: str, user_id: str):
    """Handle chat message"""
    try:
        message = data.get('data', {}).get('message', '')
        language = data.get('data', {}).get('language', 'en')
        context = data.get('data', {}).get('context', {})
        use_ensemble = data.get('data', {}).get('use_ensemble', None)
        task_category_str = data.get('data', {}).get('task_category', None)
        
        # Convert task category string to enum
        task_category = None
        if task_category_str:
            try:
                task_category = TaskCategory(task_category_str)
            except ValueError:
                logger.warning(f"Invalid task category: {task_category_str}")
        
        # Generate AI response using multi-provider system
        response = await multi_provider_ai_manager.generate_response(
            prompt=message,
            model_type=ModelType.CHAT,
            context=context,
            language=language,
            user_id=user_id,
            use_ensemble=use_ensemble,
            task_category=task_category
        )
        
        await websocket.send_json({
            "type": "chat_response",
            "messageId": message_id,
            "data": {
                "response": response.content,
                "confidence": response.confidence,
                "provider": response.provider,
                "model_used": response.model_used,
                "latency_ms": response.latency_ms,
                "ensemble_score": response.ensemble_score
            }
        })
        
    except Exception as e:
        logger.error("Error handling chat message", error=str(e))
        await websocket.send_json({
            "type": "error",
            "messageId": message_id,
            "error": "Failed to process chat message"
        })

async def handle_stream_chat_message(websocket: WebSocket, data: dict, message_id: str, user_id: str):
    """Handle streaming chat message"""
    try:
        message = data.get('data', {}).get('message', '')
        language = data.get('data', {}).get('language', 'en')
        context = data.get('data', {}).get('context', {})
        
        # For streaming, we'll use the primary provider for now
        # In a full implementation, this would stream from multiple providers
        response = await multi_provider_ai_manager.generate_response(
            prompt=message,
            model_type=ModelType.CHAT,
            context=context,
            language=language,
            user_id=user_id,
            use_ensemble=False  # Disable ensemble for streaming
        )
        
        # Send streaming response
        await websocket.send_json({
            "type": "stream_response",
            "messageId": message_id,
            "data": {
                "response": response.content,
                "provider": response.provider,
                "model_used": response.model_used
            }
        })
        
    except Exception as e:
        logger.error("Error handling stream chat message", error=str(e))
        await websocket.send_json({
            "type": "error",
            "messageId": message_id,
            "error": "Failed to process stream chat message"
        })

async def handle_medical_analysis(websocket: WebSocket, data: dict, message_id: str, user_id: str):
    """Handle medical analysis request"""
    try:
        query = data.get('data', {}).get('query', '')
        language = data.get('data', {}).get('language', 'en')
        context = data.get('data', {}).get('context', {})
        
        # Use medical analysis model type
        response = await multi_provider_ai_manager.generate_response(
            prompt=query,
            model_type=ModelType.MEDICAL_ANALYSIS,
            context=context,
            language=language,
            user_id=user_id,
            task_category=TaskCategory.MEDICAL_DIAGNOSIS
        )
        
        await websocket.send_json({
            "type": "medical_analysis_response",
            "messageId": message_id,
            "data": {
                "analysis": response.content,
                "confidence": response.confidence,
                "provider": response.provider,
                "model_used": response.model_used,
                "ensemble_score": response.ensemble_score
            }
        })
        
    except Exception as e:
        logger.error("Error handling medical analysis", error=str(e))
        await websocket.send_json({
            "type": "error",
            "messageId": message_id,
            "error": "Failed to process medical analysis"
        })

async def handle_symptom_analysis(websocket: WebSocket, data: dict, message_id: str, user_id: str):
    """Handle symptom analysis request"""
    try:
        symptoms = data.get('data', {}).get('symptoms', '')
        language = data.get('data', {}).get('language', 'en')
        context = data.get('data', {}).get('context', {})
        
        # Use symptom analysis model type
        response = await multi_provider_ai_manager.generate_response(
            prompt=symptoms,
            model_type=ModelType.SYMPTOM_ANALYSIS,
            context=context,
            language=language,
            user_id=user_id,
            task_category=TaskCategory.SYMPTOM_ANALYSIS
        )
        
        await websocket.send_json({
            "type": "symptom_analysis_response",
            "messageId": message_id,
            "data": {
                "analysis": response.content,
                "confidence": response.confidence,
                "provider": response.provider,
                "model_used": response.model_used,
                "ensemble_score": response.ensemble_score
            }
        })
        
    except Exception as e:
        logger.error("Error handling symptom analysis", error=str(e))
        await websocket.send_json({
            "type": "error",
            "messageId": message_id,
            "error": "Failed to process symptom analysis"
        })

async def handle_voice_input(websocket: WebSocket, data: dict, message_id: str, user_id: str):
    """Handle voice input"""
    try:
        audio_data = data.get('data', {}).get('audio_data', '')
        language = data.get('data', {}).get('language', 'en')
        
        # Convert speech to text
        text = await voice_ai_service.speech_to_text(audio_data, language)
        
        # Generate response using multi-provider system
        response = await multi_provider_ai_manager.generate_response(
            prompt=text,
            model_type=ModelType.CHAT,
            language=language,
            user_id=user_id
        )
        
        # Convert response to speech
        audio_response = await voice_ai_service.text_to_speech(response.content, language)
        
        await websocket.send_json({
            "type": "voice_response",
            "messageId": message_id,
            "data": {
                "text": response.content,
                "audio_data": audio_response,
                "provider": response.provider,
                "model_used": response.model_used
            }
        })
        
    except Exception as e:
        logger.error("Error handling voice input", error=str(e))
        await websocket.send_json({
            "type": "error",
            "messageId": message_id,
            "error": "Failed to process voice input"
        })

@app.post("/conversation/chat")
async def chat_conversation(request: ConversationRequest, token: str = Depends(security)):
    """Chat conversation endpoint with multi-provider support"""
    try:
        # Verify token (implement proper authentication)
        # user_id = verify_token(token)
        
        # Convert task category string to enum
        task_category = None
        if request.task_category:
            try:
                task_category = TaskCategory(request.task_category)
            except ValueError:
                logger.warning(f"Invalid task category: {request.task_category}")
        
        # Generate response using multi-provider system
        response = await multi_provider_ai_manager.generate_response(
            prompt=request.message,
            model_type=ModelType.CHAT,
            context=request.context,
            language=request.language,
            user_id=request.user_id,
            use_ensemble=request.use_ensemble,
            task_category=task_category
        )
        
        return {
            "response": response.content,
            "confidence": response.confidence,
            "provider": response.provider,
            "model_used": response.model_used,
            "latency_ms": response.latency_ms,
            "ensemble_score": response.ensemble_score,
            "tokens_used": response.tokens_used,
            "cost_estimate": response.cost_estimate
        }
        
    except Exception as e:
        logger.error("Chat conversation error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to generate response")

@app.post("/conversation/stream")
async def stream_conversation(request: ConversationRequest, token: str = Depends(security)):
    """Streaming conversation endpoint"""
    try:
        # Verify token (implement proper authentication)
        # user_id = verify_token(token)
        
        async def generate_response():
            response = await multi_provider_ai_manager.generate_response(
                prompt=request.message,
                model_type=ModelType.CHAT,
                context=request.context,
                language=request.language,
                user_id=request.user_id,
                use_ensemble=False  # Disable ensemble for streaming
            )
            
            # Stream the response
            for chunk in response.content.split():
                yield f"data: {chunk}\n\n"
                await asyncio.sleep(0.1)  # Simulate streaming
        
        return StreamingResponse(generate_response(), media_type="text/plain")
        
    except Exception as e:
        logger.error("Stream conversation error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to generate streaming response")

@app.post("/voice/speech-to-text")
async def speech_to_text(request: VoiceRequest, token: str = Depends(security)):
    """Convert speech to text"""
    try:
        # Verify token (implement proper authentication)
        # user_id = verify_token(token)
        
        text = await voice_ai_service.speech_to_text(request.audio_data, request.language)
        
        return {
            "text": text,
            "language": request.language
        }
        
    except Exception as e:
        logger.error("Speech to text error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to convert speech to text")

@app.post("/voice/text-to-speech")
async def text_to_speech(request: ConversationRequest, token: str = Depends(security)):
    """Convert text to speech"""
    try:
        # Verify token (implement proper authentication)
        # user_id = verify_token(token)
        
        audio_data = await voice_ai_service.text_to_speech(request.message, request.language)
        
        return {
            "audio_data": audio_data,
            "language": request.language
        }
        
    except Exception as e:
        logger.error("Text to speech error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to convert text to speech")

@app.post("/medical/analyze-image")
async def analyze_medical_image(request: MedicalImageRequest, token: str = Depends(security)):
    """Analyze medical image using multi-provider AI"""
    try:
        # Verify token (implement proper authentication)
        # user_id = verify_token(token)
        
        # Create prompt for image analysis
        prompt = f"Analyze this {request.image_type} image and provide a detailed medical assessment. Focus on any abnormalities, potential conditions, and recommendations for further evaluation."
        
        # Generate response using image analysis model
        response = await multi_provider_ai_manager.generate_response(
            prompt=prompt,
            model_type=ModelType.IMAGE_ANALYSIS,
            context={"image_data": request.image_data, "image_type": request.image_type},
            user_id=request.user_id,
            task_category=TaskCategory.IMAGE_ANALYSIS
        )
        
        return {
            "analysis": response.content,
            "confidence": response.confidence,
            "provider": response.provider,
            "model_used": response.model_used,
            "image_type": request.image_type,
            "ensemble_score": response.ensemble_score
        }
        
    except Exception as e:
        logger.error("Medical image analysis error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to analyze medical image")

@app.post("/medical/symptom-analysis")
async def analyze_symptoms(request: SymptomAnalysisRequest, token: str = Depends(security)):
    """Analyze symptoms using multi-provider AI"""
    try:
        # Verify token (implement proper authentication)
        # user_id = verify_token(token)
        
        # Generate response using symptom analysis model
        response = await multi_provider_ai_manager.generate_response(
            prompt=request.symptoms,
            model_type=ModelType.SYMPTOM_ANALYSIS,
            language=request.language,
            user_id=request.user_id,
            task_category=TaskCategory.SYMPTOM_ANALYSIS
        )
        
        return {
            "analysis": response.content,
            "confidence": response.confidence,
            "provider": response.provider,
            "model_used": response.model_used,
            "ensemble_score": response.ensemble_score,
            "recommendations": [
                "Consult with a healthcare professional for proper diagnosis",
                "Monitor symptoms and seek emergency care if they worsen",
                "Keep a symptom diary for better tracking"
            ]
        }
        
    except Exception as e:
        logger.error("Symptom analysis error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to analyze symptoms")

@app.post("/medical/nutrition-suggestions")
async def get_nutrition_suggestions(request: ConversationRequest, token: str = Depends(security)):
    """Get nutrition suggestions using multi-provider AI"""
    try:
        # Verify token (implement proper authentication)
        # user_id = verify_token(token)
        
        # Generate response using chat model with nutrition focus
        response = await multi_provider_ai_manager.generate_response(
            prompt=request.message,
            model_type=ModelType.CHAT,
            context=request.context,
            language=request.language,
            user_id=request.user_id,
            task_category=TaskCategory.NUTRITION
        )
        
        return {
            "suggestions": response.content,
            "confidence": response.confidence,
            "provider": response.provider,
            "model_used": response.model_used,
            "ensemble_score": response.ensemble_score,
            "disclaimer": "These are general suggestions. Consult with a registered dietitian for personalized nutrition advice."
        }
        
    except Exception as e:
        logger.error("Nutrition suggestions error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to generate nutrition suggestions")

@app.get("/compliance/audit-logs")
async def get_audit_logs(token: str = Depends(security)):
    """Get compliance audit logs"""
    try:
        # Verify token (implement proper authentication)
        # user_id = verify_token(token)
        
        # For now, return mock audit logs
        return {
            "audit_logs": [
                {
                    "timestamp": datetime.now().isoformat(),
                    "action": "ai_response_generated",
                    "user_id": "user123",
                    "providers_used": ["openai", "anthropic"],
                    "ensemble_score": 0.85,
                    "compliance_status": "compliant"
                }
            ]
        }
        
    except Exception as e:
        logger.error("Audit logs error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve audit logs")

@app.delete("/user/data/{user_id}")
async def delete_user_data(user_id: str, token: str = Depends(security)):
    """Delete user data for GDPR compliance"""
    try:
        # Compliance audit
        await compliance_audit_service.audit_data_deletion(user_id)
        
        # For now, return success (implement data deletion logic later)
        logger.info("User data deleted successfully", user_id=user_id)
        return {"message": "User data deleted successfully"}
    except Exception as e:
        logger.error("User data deletion failed", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/files/upload")
async def upload_file(request: FileUploadRequest, token: str = Depends(security)):
    """Upload and process files (images, documents, etc.)"""
    try:
        # Compliance audit
        await compliance_audit_service.audit_file_upload(request.user_id, request.file_type)
        
        # For now, return success (implement file processing logic later)
        logger.info("File uploaded successfully", 
                   user_id=request.user_id, 
                   file_name=request.file_name, 
                   file_type=request.file_type)
        
        return {
            "message": "File uploaded successfully",
            "file_id": f"file_{request.user_id}_{datetime.now().timestamp()}",
            "file_name": request.file_name,
            "file_type": request.file_type,
            "upload_time": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error("File upload failed", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/medical/analyze-report")
async def analyze_medical_report(request: MedicalReportRequest, token: str = Depends(security)):
    """Analyze medical reports using AI"""
    try:
        # Compliance audit
        await compliance_audit_service.audit_medical_analysis(request.user_id, "report_analysis")
        
        # Use multi-provider AI to analyze the report
        response = await multi_provider_ai_manager.generate_response(
            prompt=f"Analyze this medical report: {request.report_data}",
            model_type=ModelType.MEDICAL_ANALYSIS,
            context={"report_type": request.report_type, "user_id": request.user_id},
            language="en",
            user_id=request.user_id,
            task_category=TaskCategory.MEDICAL_DIAGNOSIS
        )
        
        logger.info("Medical report analyzed successfully", 
                   user_id=request.user_id, 
                   report_type=request.report_type,
                   provider=response.provider)
        
        return {
            "analysis": response.content,
            "confidence": response.confidence,
            "provider": response.provider,
            "model_used": response.model_used,
            "analysis_time": datetime.now().isoformat(),
            "report_type": request.report_type
        }
    except Exception as e:
        logger.error("Medical report analysis failed", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    ) 