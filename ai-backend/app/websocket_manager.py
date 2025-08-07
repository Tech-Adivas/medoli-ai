"""
WebSocket Manager
Manages WebSocket connections for real-time communication
"""

from typing import Dict, List
from fastapi import WebSocket
import structlog

logger = structlog.get_logger()

class WebSocketManager:
    """Manages WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        """Connect a new WebSocket"""
        try:
            await websocket.accept()
            self.active_connections[user_id] = websocket
            logger.info("WebSocket connected", user_id=user_id)
        except Exception as e:
            logger.error("WebSocket connection failed", user_id=user_id, error=str(e))
            raise
    
    async def disconnect(self, user_id: str):
        """Disconnect a WebSocket"""
        try:
            if user_id in self.active_connections:
                await self.active_connections[user_id].close()
                del self.active_connections[user_id]
                logger.info("WebSocket disconnected", user_id=user_id)
        except Exception as e:
            logger.error("WebSocket disconnection failed", user_id=user_id, error=str(e))
    
    async def disconnect_all(self):
        """Disconnect all WebSocket connections"""
        try:
            for user_id in list(self.active_connections.keys()):
                await self.disconnect(user_id)
            logger.info("All WebSocket connections closed")
        except Exception as e:
            logger.error("Failed to disconnect all WebSockets", error=str(e))
    
    async def send_personal_message(self, message: str, user_id: str):
        """Send a personal message to a specific user"""
        try:
            if user_id in self.active_connections:
                await self.active_connections[user_id].send_text(message)
                logger.info("Personal message sent", user_id=user_id)
            else:
                logger.warning("User not connected", user_id=user_id)
        except Exception as e:
            logger.error("Failed to send personal message", user_id=user_id, error=str(e))
    
    async def broadcast(self, message: str):
        """Broadcast a message to all connected users"""
        try:
            for user_id in list(self.active_connections.keys()):
                await self.send_personal_message(message, user_id)
            logger.info("Broadcast message sent")
        except Exception as e:
            logger.error("Failed to broadcast message", error=str(e))
    
    def get_connected_users(self) -> List[str]:
        """Get list of connected user IDs"""
        return list(self.active_connections.keys())
    
    def is_connected(self, user_id: str) -> bool:
        """Check if a user is connected"""
        return user_id in self.active_connections 