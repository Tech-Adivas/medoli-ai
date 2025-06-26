"""
Ultra-Simple Medora AI Backend for Development
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Mock data storage
users_db: Dict[str, Dict] = {}
conversations_db: Dict[str, list] = {}

# Pydantic models
class UserLogin(BaseModel):
    email: str
    password: str

class UserCreate(BaseModel):
    email: str
    username: str
    full_name: str
    password: str
    role: str = "Patient"
    preferred_language: str = "en"

class ConversationRequest(BaseModel):
    message: str
    language: str = "en"
    context: Dict[str, Any] = {}

# Create FastAPI app
app = FastAPI(
    title="Medora AI Healthcare Assistant",
    description="AI-First Healthcare Assistant with Real-time Conversations",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple token verification
def get_token_from_header(request: Request) -> str:
    """Extract token from Authorization header"""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    return auth_header.split(" ")[1]

def verify_token(token: str) -> str:
    """Verify a mock JWT token"""
    if token.startswith("mock_token_"):
        parts = token.split("_")
        if len(parts) >= 3:
            return parts[2]  # Return user_id
    raise HTTPException(status_code=401, detail="Invalid token")

def create_mock_token(user_id: str) -> str:
    """Create a mock JWT token"""
    payload = {
        "sub": user_id,
        "exp": datetime.utcnow() + timedelta(hours=24)
    }
    return f"mock_token_{user_id}_{payload['exp'].timestamp()}"

# Mock AI responses
MOCK_AI_RESPONSES = {
    "greeting": "Hello! I'm Medora, your AI healthcare assistant. How can I help you today?",
    "symptoms": "I understand you're experiencing symptoms. Let me help you analyze them. Please describe your symptoms in detail.",
    "general": "I'm here to help with your healthcare questions. What would you like to know?",
    "medical": "I can help you with medical information, symptom analysis, and health advice. What specific question do you have?",
}

def get_ai_response(message: str, language: str) -> Dict[str, Any]:
    """Generate mock AI response"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ["hello", "hi", "hey", "start"]):
        response = MOCK_AI_RESPONSES["greeting"]
        intent = "greeting"
    elif any(word in message_lower for word in ["symptom", "pain", "hurt", "ache"]):
        response = MOCK_AI_RESPONSES["symptoms"]
        intent = "symptom_analysis"
    elif any(word in message_lower for word in ["medical", "health", "doctor", "treatment"]):
        response = MOCK_AI_RESPONSES["medical"]
        intent = "medical_question"
    else:
        response = MOCK_AI_RESPONSES["general"]
        intent = "general_question"
    
    return {
        "response": response,
        "confidence": 0.95,
        "intent": intent,
        "timestamp": datetime.utcnow().isoformat()
    }

# API Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "ai_models_loaded": True,
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/auth/register")
async def register_user(user: UserCreate):
    """Register new user"""
    user_id = str(uuid.uuid4())
    
    # Check if user already exists
    if user.email in [u["email"] for u in users_db.values()]:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # Create user
    user_data = {
        "id": user_id,
        "email": user.email,
        "username": user.username,
        "full_name": user.full_name,
        "role": user.role,
        "preferred_language": user.preferred_language,
        "password": user.password,  # In real app, this would be hashed
        "created_at": datetime.utcnow()
    }
    
    users_db[user_id] = user_data
    conversations_db[user_id] = []
    
    # Create token
    token = create_mock_token(user_id)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role,
            "preferred_language": user.preferred_language,
            "created_at": user_data["created_at"]
        }
    }

@app.post("/auth/login")
async def login_user(user: UserLogin):
    """Authenticate user"""
    # Find user by email
    user_data = None
    user_id = None
    
    for uid, data in users_db.items():
        if data["email"] == user.email and data["password"] == user.password:
            user_data = data
            user_id = uid
            break
    
    if not user_data:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create token
    token = create_mock_token(user_id)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": user_data["email"],
            "username": user_data["username"],
            "full_name": user_data["full_name"],
            "role": user_data["role"],
            "preferred_language": user_data["preferred_language"],
            "created_at": user_data["created_at"]
        }
    }

@app.post("/conversation/chat")
async def chat_conversation(request: ConversationRequest, req: Request):
    """Chat with AI"""
    token = get_token_from_header(req)
    user_id = verify_token(token)
    
    # Generate AI response
    ai_response = get_ai_response(request.message, request.language)
    
    # Store conversation
    conversation_entry = {
        "user_message": request.message,
        "ai_response": ai_response,
        "timestamp": datetime.utcnow().isoformat(),
        "language": request.language
    }
    
    if user_id not in conversations_db:
        conversations_db[user_id] = []
    
    conversations_db[user_id].append(conversation_entry)
    
    return ai_response

@app.get("/user/profile")
async def get_user_profile(req: Request):
    """Get user profile"""
    token = get_token_from_header(req)
    user_id = verify_token(token)
    
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = users_db[user_id]
    
    return {
        "id": user_id,
        "email": user_data["email"],
        "username": user_data["username"],
        "full_name": user_data["full_name"],
        "role": user_data["role"],
        "preferred_language": user_data["preferred_language"],
        "created_at": user_data["created_at"]
    }

@app.post("/medical/analyze-image")
async def analyze_medical_image(request: Request):
    """Analyze medical image (mock)"""
    token = get_token_from_header(request)
    user_id = verify_token(token)
    
    # Parse request body
    body = await request.json()
    
    return {
        "analysis_id": str(uuid.uuid4()),
        "user_id": user_id,
        "image_type": body.get("image_type", "general"),
        "analysis_result": {
            "findings": "No significant abnormalities detected",
            "confidence": 0.85
        },
        "ai_explanation": "The image appears to be normal with no significant medical findings.",
        "confidence_score": 0.85,
        "severity_level": "normal",
        "created_at": datetime.utcnow().isoformat()
    }

@app.post("/medical/symptom-analysis")
async def analyze_symptoms(request: ConversationRequest, req: Request):
    """Analyze symptoms (mock)"""
    token = get_token_from_header(req)
    user_id = verify_token(token)
    
    return {
        "symptoms": request.message.split(),
        "analysis": "Based on the symptoms described, I recommend consulting with a healthcare provider for proper evaluation.",
        "recommendations": [
            "Schedule an appointment with your doctor",
            "Monitor your symptoms",
            "Keep a symptom diary"
        ],
        "severity": "medium",
        "created_at": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 