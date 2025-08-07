"""
Compatibility Layer for Frontend Integration
Provides existing API endpoints while routing to new MCP backend capabilities.
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import logging
import asyncio
from datetime import datetime

# Import MCP services
from mcp_client import get_mcp_client
from features.medical_imaging import MedicalImagingAI
from features.voice_ai import VoiceAI
from features.predictive_analytics import PredictiveAnalytics
from features.blockchain_medical import BlockchainMedicalRecords

logger = logging.getLogger(__name__)

# Pydantic models for compatibility
class SimpleInterfaceRequest(BaseModel):
    command: str
    language: str = "en"
    user_id: str = "demo_user"

class SimpleInterfaceResponse(BaseModel):
    text: str
    next_options: List[str] = []

class SymptomAnalysisRequest(BaseModel):
    symptoms: str
    language: str = "en"
    patient_context: Optional[Dict[str, Any]] = None

class MedicalImageAnalysisRequest(BaseModel):
    image_data: str
    image_type: str
    description: str = ""
    patient_context: Optional[Dict[str, Any]] = None

class AuthLoginRequest(BaseModel):
    email: str
    password: str

class AuthResponse(BaseModel):
    success: bool
    message: str
    user: Optional[Dict[str, Any]] = None
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    services: Dict[str, str]

class CompatibilityLayer:
    """Compatibility layer that bridges old API endpoints to new MCP backend"""
    
    def __init__(self):
        self.mcp_client = None
        self.medical_imaging = MedicalImagingAI()
        self.voice_ai = VoiceAI()
        self.predictive_analytics = PredictiveAnalytics()
        self.blockchain_records = BlockchainMedicalRecords()
        
    async def initialize(self):
        """Initialize MCP client"""
        try:
            self.mcp_client = await get_mcp_client()
            logger.info("Compatibility layer initialized with MCP client")
        except Exception as e:
            logger.error(f"Failed to initialize MCP client: {e}")
            self.mcp_client = None

    async def handle_simple_interface(self, request: SimpleInterfaceRequest) -> SimpleInterfaceResponse:
        """Handle /api/simple-interface endpoint"""
        try:
            if self.mcp_client:
                # Use MCP enhanced medical query
                result = await self.mcp_client.medical_query(
                    query=request.command,
                    patient_context={"language": request.language, "user_id": request.user_id}
                )
                
                response_text = result.get("answer", result.get("text", "I'm here to help with your medical questions."))
                
                # Add medical entities if present
                if "medical_entities" in result:
                    entities = result["medical_entities"]
                    if entities:
                        response_text += f"\n\n🔍 Detected: {', '.join([e['value'] for e in entities])}"
                
                # Add recommendations if present
                if "recommendations" in result:
                    recommendations = result["recommendations"]
                    if recommendations:
                        response_text += f"\n\n💡 Recommendations: {', '.join(recommendations)}"
                
                return SimpleInterfaceResponse(
                    text=response_text,
                    next_options=["symptoms", "medication", "follow_up"]
                )
            else:
                # Fallback response
                return SimpleInterfaceResponse(
                    text="I'm here to help with your medical questions. How can I assist you today?",
                    next_options=["symptoms", "medication", "follow_up"]
                )
                
        except Exception as e:
            logger.error(f"Simple interface error: {e}")
            return SimpleInterfaceResponse(
                text="I'm experiencing some technical difficulties. Please try again.",
                next_options=["retry", "help"]
            )

    async def handle_symptom_analysis(self, request: SymptomAnalysisRequest) -> Dict[str, Any]:
        """Handle /analyze-symptoms endpoint"""
        try:
            if self.mcp_client:
                # Use MCP enhanced medical query for symptom analysis
                result = await self.mcp_client.medical_query(
                    query=f"Analyze these symptoms: {request.symptoms}",
                    patient_context=request.patient_context or {}
                )
                
                # Extract medical entities for symptoms
                medical_entities = result.get("medical_entities", [])
                symptoms = [e["value"] for e in medical_entities if e["type"] == "symptom"]
                
                # Use predictive analytics if available
                if request.patient_context:
                    try:
                        # Prepare patient data for risk assessment
                        patient_data = {
                            "age": request.patient_context.get("age", 30),
                            "gender": request.patient_context.get("gender", "unknown"),
                            "symptoms": symptoms
                        }
                        
                        # Get disease risk prediction
                        risk_analysis = await self.predictive_analytics.predict_disease_risk(
                            patient_data=patient_data,
                            disease_type="general",
                            time_horizon=1
                        )
                        
                        return {
                            "success": True,
                            "analysis": {
                                "raw_response": result.get("answer", result.get("text", "")),
                                "confidence": result.get("confidence", 0.8),
                                "risk_assessment": risk_analysis
                            },
                            "medgemma_metadata": {
                                "follow_up_questions": result.get("recommendations", [])[:3],
                                "related_conditions": [r["disease_type"] for r in [risk_analysis] if "disease_type" in r],
                                "conversation_id": f"conv_{datetime.now().timestamp()}"
                            }
                        }
                    except Exception as pred_error:
                        logger.warning(f"Predictive analysis failed: {pred_error}")
                        # Continue with basic analysis
                
                return {
                    "success": True,
                    "analysis": {
                        "raw_response": result.get("answer", result.get("text", "")),
                        "confidence": result.get("confidence", 0.8)
                    },
                    "medgemma_metadata": {
                        "follow_up_questions": result.get("recommendations", [])[:3],
                        "related_conditions": symptoms,
                        "conversation_id": f"conv_{datetime.now().timestamp()}"
                    }
                }
            else:
                # Fallback response
                return {
                    "success": True,
                    "analysis": {
                        "raw_response": f"I understand you're experiencing: {request.symptoms}. Based on these symptoms, I recommend consulting with a healthcare provider for proper evaluation.",
                        "confidence": 0.6
                    },
                    "medgemma_metadata": {
                        "follow_up_questions": ["How long have you had these symptoms?", "Are there any other symptoms?"],
                        "related_conditions": ["general_illness"],
                        "conversation_id": f"conv_{datetime.now().timestamp()}"
                    }
                }
                
        except Exception as e:
            logger.error(f"Symptom analysis error: {e}")
            return {
                "success": False,
                "error": str(e),
                "message": "Symptom analysis failed"
            }

    async def handle_medical_image_analysis(self, request: MedicalImageAnalysisRequest) -> Dict[str, Any]:
        """Handle /api/analyze-medical-image endpoint"""
        try:
            # Convert base64 to file-like object for MCP analysis
            import base64
            import io
            from PIL import Image
            
            # Decode base64 image
            image_data = base64.b64decode(request.image_data)
            image_file = io.BytesIO(image_data)
            
            # Determine modality from image type
            modality_mapping = {
                "x-ray": "xray",
                "xray": "xray",
                "mri": "mri",
                "ct": "ct",
                "ultrasound": "ultrasound"
            }
            modality = modality_mapping.get(request.image_type.lower(), "xray")
            
            # Use MCP medical imaging analysis
            result = await self.medical_imaging.analyze_medical_image(
                image_path=image_file,
                modality=modality,
                analysis_type="comprehensive",
                patient_context=request.patient_context
            )
            
            # Format response to match expected structure
            analysis_text = ""
            if result.get("pathologies"):
                analysis_text += "Pathology Analysis:\n"
                for pathology in result["pathologies"]:
                    analysis_text += f"• {pathology['type']} detected in {pathology['location']} (confidence: {pathology['confidence']:.2f})\n"
            
            if result.get("anatomical_structures"):
                analysis_text += "\nAnatomical Structures:\n"
                for structure in result["anatomical_structures"]:
                    analysis_text += f"• {structure['structure']} identified\n"
            
            if result.get("measurements"):
                analysis_text += "\nMeasurements:\n"
                for key, value in result["measurements"].items():
                    analysis_text += f"• {key}: {value}\n"
            
            return {
                "success": True,
                "analysis": analysis_text or "Medical image analysis completed.",
                "confidence": result.get("confidence", 0.85),
                "recommendations": result.get("recommendations", []),
                "requires_specialist": {
                    "radiology": True,
                    "pathology": len(result.get("pathologies", [])) > 0
                },
                "pathologies": result.get("pathologies", []),
                "anatomical_structures": result.get("anatomical_structures", []),
                "measurements": result.get("measurements", {}),
                "quality_assessment": result.get("quality_assessment", {})
            }
            
        except Exception as e:
            logger.error(f"Medical image analysis error: {e}")
            return {
                "success": False,
                "error": str(e),
                "message": "Medical image analysis failed"
            }

    async def handle_auth_login(self, request: AuthLoginRequest) -> AuthResponse:
        """Handle /api/auth/login endpoint"""
        try:
            # For demo purposes, accept any login
            # In production, integrate with proper authentication
            
            demo_user = {
                "id": "demo-user-123",
                "email": request.email,
                "fullName": "Demo User",
                "role": "patient",
                "permissions": ["view_own_reports", "chat_with_ai", "upload_images"]
            }
            
            return AuthResponse(
                success=True,
                message="Login successful",
                user=demo_user,
                access_token="demo_access_token",
                refresh_token="demo_refresh_token"
            )
            
        except Exception as e:
            logger.error(f"Auth login error: {e}")
            return AuthResponse(
                success=False,
                message=f"Login failed: {str(e)}"
            )

    async def handle_health_check(self) -> HealthResponse:
        """Handle /api/health endpoint"""
        try:
            services = {
                "api": "healthy",
                "database": "healthy",
                "mcp": "unknown"
            }
            
            # Check MCP health
            if self.mcp_client:
                try:
                    mcp_health = await self.mcp_client.get_health()
                    services["mcp"] = mcp_health.get("status", "unknown")
                except:
                    services["mcp"] = "unhealthy"
            
            return HealthResponse(
                status="healthy",
                timestamp=datetime.now().isoformat(),
                services=services
            )
            
        except Exception as e:
            logger.error(f"Health check error: {e}")
            return HealthResponse(
                status="unhealthy",
                timestamp=datetime.now().isoformat(),
                services={"api": "unhealthy"}
            )

# Create global compatibility layer instance
compatibility_layer = CompatibilityLayer()

# FastAPI routes for compatibility
def setup_compatibility_routes(app: FastAPI):
    """Set up compatibility routes on the FastAPI app"""
    
    @app.post("/api/simple-interface", response_model=SimpleInterfaceResponse)
    async def simple_interface(request: SimpleInterfaceRequest):
        return await compatibility_layer.handle_simple_interface(request)
    
    @app.post("/analyze-symptoms")
    async def analyze_symptoms(request: SymptomAnalysisRequest):
        return await compatibility_layer.handle_symptom_analysis(request)
    
    @app.post("/api/analyze-medical-image")
    async def analyze_medical_image(request: MedicalImageAnalysisRequest):
        return await compatibility_layer.handle_medical_image_analysis(request)
    
    @app.post("/api/auth/login", response_model=AuthResponse)
    async def auth_login(request: AuthLoginRequest):
        return await compatibility_layer.handle_auth_login(request)
    
    @app.get("/api/health", response_model=HealthResponse)
    async def health_check():
        return await compatibility_layer.handle_health_check()
    
    # Additional compatibility endpoints
    @app.get("/api/upload")
    async def upload_endpoint_check():
        return {"status": "available", "message": "Upload endpoint ready"}
    
    @app.post("/api/upload")
    async def upload_file(file: UploadFile = File(...)):
        return {
            "success": True,
            "filename": file.filename,
            "size": file.size,
            "content_type": file.content_type
        }

# Initialize compatibility layer on startup
async def initialize_compatibility_layer():
    """Initialize the compatibility layer"""
    await compatibility_layer.initialize()
    logger.info("Compatibility layer initialized") 