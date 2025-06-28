"""
Simplified FastAPI application for Medora AI
"""

import asyncio
import structlog
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

# Configure logging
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

# Global variables for services
ai_core = None
conversation_service = None
voice_service = None
compliance_service = None
websocket_manager = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global ai_core, conversation_service, voice_service, compliance_service, websocket_manager
    
    logger.info("Starting Medora AI Backend")
    
    try:
        # Initialize services lazily (only when needed)
        logger.info("Services will be initialized on first use")
        
        yield
        
    except Exception as e:
        logger.error("Error during startup", error=str(e))
        raise
    finally:
        logger.info("Shutting down Medora AI Backend")
        if websocket_manager:
            await websocket_manager.disconnect_all()

# Create FastAPI app
app = FastAPI(
    title="Medora AI Backend",
    description="AI-powered healthcare assistant backend",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Medora AI Backend is running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "ai_core": "lazy_initialization",
            "conversation": "lazy_initialization", 
            "voice": "lazy_initialization",
            "compliance": "lazy_initialization"
        }
    }

@app.get("/metrics")
async def get_metrics():
    """Get performance metrics"""
    return {
        "uptime": "running",
        "requests_processed": 0,
        "ai_requests": 0,
        "errors": 0
    }

@app.post("/chat")
async def chat_endpoint():
    """Chat endpoint (placeholder)"""
    return {
        "message": "Chat endpoint ready",
        "note": "AI core will be initialized on first use"
    }

@app.post("/analyze-medical-image")
async def analyze_medical_image():
    """Medical image analysis endpoint (placeholder)"""
    return {
        "message": "Medical image analysis endpoint ready",
        "note": "AI core will be initialized on first use"
    }

@app.post("/analyze-symptoms")
async def analyze_symptoms():
    """Symptom analysis endpoint (placeholder)"""
    return {
        "message": "Symptom analysis endpoint ready", 
        "note": "AI core will be initialized on first use"
    }

@app.post("/nutrition-suggestions")
async def nutrition_suggestions():
    """Nutrition suggestions endpoint (placeholder)"""
    return {
        "message": "Nutrition suggestions endpoint ready",
        "note": "AI core will be initialized on first use"
    }

@app.post("/voice/process")
async def process_voice():
    """Voice processing endpoint (placeholder)"""
    return {
        "message": "Voice processing endpoint ready",
        "note": "Voice service will be initialized on first use"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 