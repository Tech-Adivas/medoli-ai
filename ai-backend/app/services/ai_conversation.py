"""
AI Conversation Service
Handles AI-powered conversations and chat functionality
"""

from typing import Dict, Any, Optional
import structlog
from app.models.conversation import ConversationMessage, AIResponse, ConversationContext

logger = structlog.get_logger()

class AIConversationService:
    """AI Conversation Service for chat functionality"""
    
    def __init__(self, ai_core):
        self.ai_core = ai_core
        self.conversation_contexts: Dict[str, ConversationContext] = {}
    
    async def process_message(self, message: ConversationMessage, user_id: str) -> AIResponse:
        """Process a conversation message"""
        try:
            logger.info("Processing conversation message", user_id=user_id)
            
            # Get or create conversation context
            context = self.conversation_contexts.get(user_id)
            if not context:
                context = ConversationContext(
                    user_id=user_id,
                    session_id=f"session_{user_id}_{hash(message.message) % 10000}"
                )
                self.conversation_contexts[user_id] = context
            
            # Process with AI core
            response = await self.ai_core.chat(
                message=message.message,
                language=message.language,
                context=message.context
            )
            
            # Create AI response
            ai_response = AIResponse(
                response=response.get("content", "I'm sorry, I couldn't process your message."),
                confidence=response.get("confidence", 0.5),
                intent=response.get("intent", "general"),
                medical_context=response.get("medical_context"),
                language=message.language
            )
            
            logger.info("Conversation message processed", user_id=user_id)
            return ai_response
            
        except Exception as e:
            logger.error("Failed to process conversation message", user_id=user_id, error=str(e))
            # Return fallback response
            return AIResponse(
                response="I'm experiencing technical difficulties. Please try again later.",
                confidence=0.0,
                intent="error",
                language=message.language
            )
    
    async def get_conversation_history(self, user_id: str) -> list:
        """Get conversation history for a user"""
        try:
            # For now, return empty list
            # In production, this would fetch from database
            return []
        except Exception as e:
            logger.error("Failed to get conversation history", user_id=user_id, error=str(e))
            return []
    
    async def clear_conversation_history(self, user_id: str):
        """Clear conversation history for a user"""
        try:
            if user_id in self.conversation_contexts:
                del self.conversation_contexts[user_id]
            logger.info("Conversation history cleared", user_id=user_id)
        except Exception as e:
            logger.error("Failed to clear conversation history", user_id=user_id, error=str(e)) 