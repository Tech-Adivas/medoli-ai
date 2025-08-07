"""
Conversation Models
Pydantic models for conversation handling
"""

from typing import Dict, Any, Optional, List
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

class Conversation(BaseModel):
    """Conversation model"""
    id: str
    user_id: str
    session_id: str
    messages: list[ConversationMessage] = []
    context: Optional[ConversationContext] = None
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

class ConversationCreate(BaseModel):
    """Conversation creation model"""
    user_id: str
    session_id: str
    context: Optional[ConversationContext] = None

class ConversationResponse(BaseModel):
    """Conversation response model"""
    id: str
    user_id: str
    session_id: str
    messages: List[ConversationMessage] = []
    context: Optional[ConversationContext] = None
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

class ConversationUpdate(BaseModel):
    """Conversation update model"""
    id: str
    messages: Optional[List[ConversationMessage]] = None
    context: Optional[ConversationContext] = None
    updated_at: Optional[datetime] = None

class MessageCreate(BaseModel):
    """Message creation model"""
    conversation_id: str
    content: str
    sender_id: str
    timestamp: Optional[datetime] = None

class MessageResponse(BaseModel):
    """Message response model"""
    id: str
    conversation_id: str
    content: str
    sender_id: str
    timestamp: datetime

class ConversationWithMessages(BaseModel):
    """Conversation with messages model"""
    id: str
    user_id: str
    session_id: str
    messages: List[MessageResponse] = []
    context: Optional[ConversationContext] = None
    created_at: datetime
    updated_at: datetime
    message_count: int = 0 