"""
Conversation data models
"""

from pydantic import BaseModel
from typing import Dict, Any, Optional
from datetime import datetime

class ConversationMessage(BaseModel):
    """Conversation message model"""
    message: str
    language: str = "en"
    context: Dict[str, Any] = {}

class AIResponse(BaseModel):
    """AI response model"""
    response: str
    confidence: float
    intent: str
    medical_context: Optional[Dict[str, Any]] = None
    timestamp: datetime = datetime.utcnow()

class ConversationContext(BaseModel):
    """Conversation context model"""
    user_id: str
    language: str = "en"
    medical_history: Dict[str, Any] = {}
    conversation_memory: list = []
    last_interaction: Optional[datetime] = None 