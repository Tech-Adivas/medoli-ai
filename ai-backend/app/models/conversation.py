"""
Conversation Models
Pydantic models for conversation handling
"""

from typing import Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel

class ConversationMessage(BaseModel):
    """Conversation message model"""
    message: str
    language: str = "en"
    context: Dict[str, Any] = {}
    timestamp: Optional[datetime] = None

class AIResponse(BaseModel):
    """AI response model"""
    response: str
    confidence: float
    intent: str
    medical_context: Optional[Dict[str, Any]] = None
    language: str = "en"
    timestamp: datetime = datetime.utcnow()

class ConversationContext(BaseModel):
    """Conversation context model"""
    user_id: str
    session_id: str
    medical_history: Optional[Dict[str, Any]] = None
    preferences: Optional[Dict[str, Any]] = None
    language: str = "en" 