"""
WebSocket connection management for real-time AI conversations
"""

from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List, Optional, Any
import json
import asyncio
import logging
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_connections: Dict[str, List[str]] = {}
        self.connection_metadata: Dict[str, Dict[str, Any]] = {}

    async def connect(self, websocket: WebSocket, user_id: str, session_id: Optional[str] = None) -> str:
        await websocket.accept()
        
        connection_id = str(uuid.uuid4())
        if not session_id:
            session_id = str(uuid.uuid4())
        
        self.active_connections[connection_id] = websocket
        
        if user_id not in self.user_connections:
            self.user_connections[user_id] = []
        self.user_connections[user_id].append(connection_id)
        
        self.connection_metadata[connection_id] = {
            "user_id": user_id,
            "session_id": session_id,
            "connected_at": datetime.utcnow(),
            "last_activity": datetime.utcnow()
        }
        
        logger.info(f"WebSocket connected: user_id={user_id}, connection_id={connection_id}")
        return connection_id

    def disconnect(self, connection_id: str):
        if connection_id in self.active_connections:
            metadata = self.connection_metadata.get(connection_id, {})
            user_id = metadata.get("user_id")
            
            del self.active_connections[connection_id]
            del self.connection_metadata[connection_id]
            
            if user_id and user_id in self.user_connections:
                self.user_connections[user_id] = [
                    conn_id for conn_id in self.user_connections[user_id] 
                    if conn_id != connection_id
                ]
                if not self.user_connections[user_id]:
                    del self.user_connections[user_id]
            
            logger.info(f"WebSocket disconnected: connection_id={connection_id}")

    async def send_personal_message(self, message: Dict[str, Any], connection_id: str):
        if connection_id in self.active_connections:
            websocket = self.active_connections[connection_id]
            try:
                await websocket.send_text(json.dumps(message))
                self.connection_metadata[connection_id]["last_activity"] = datetime.utcnow()
            except Exception as e:
                logger.error(f"Error sending message to {connection_id}: {e}")
                self.disconnect(connection_id)

    async def send_to_user(self, message: Dict[str, Any], user_id: str):
        if user_id in self.user_connections:
            disconnected_connections = []
            for connection_id in self.user_connections[user_id]:
                try:
                    await self.send_personal_message(message, connection_id)
                except:
                    disconnected_connections.append(connection_id)
            
            for conn_id in disconnected_connections:
                self.disconnect(conn_id)

    async def broadcast_to_all(self, message: Dict[str, Any]):
        disconnected_connections = []
        for connection_id in list(self.active_connections.keys()):
            try:
                await self.send_personal_message(message, connection_id)
            except:
                disconnected_connections.append(connection_id)
        
        for conn_id in disconnected_connections:
            self.disconnect(conn_id)

    def get_user_connections(self, user_id: str) -> List[str]:
        return self.user_connections.get(user_id, [])

    def get_connection_info(self, connection_id: str) -> Optional[Dict[str, Any]]:
        return self.connection_metadata.get(connection_id)

    def get_active_users(self) -> List[str]:
        return list(self.user_connections.keys())

    def get_connection_count(self) -> int:
        return len(self.active_connections)

    async def cleanup_inactive_connections(self, timeout_minutes: int = 30):
        current_time = datetime.utcnow()
        inactive_connections = []
        
        for connection_id, metadata in self.connection_metadata.items():
            last_activity = metadata.get("last_activity", metadata.get("connected_at"))
            if (current_time - last_activity).total_seconds() > (timeout_minutes * 60):
                inactive_connections.append(connection_id)
        
        for conn_id in inactive_connections:
            if conn_id in self.active_connections:
                try:
                    await self.active_connections[conn_id].close()
                except:
                    pass
            self.disconnect(conn_id)
        
        logger.info(f"Cleaned up {len(inactive_connections)} inactive connections")

class MessageQueue:
    def __init__(self):
        self.queues: Dict[str, asyncio.Queue] = {}
        self.processing: Dict[str, bool] = {}

    async def add_message(self, user_id: str, message: Dict[str, Any]):
        if user_id not in self.queues:
            self.queues[user_id] = asyncio.Queue()
        
        await self.queues[user_id].put(message)
        
        if not self.processing.get(user_id, False):
            asyncio.create_task(self.process_queue(user_id))

    async def process_queue(self, user_id: str):
        if user_id not in self.queues:
            return
        
        self.processing[user_id] = True
        
        try:
            while not self.queues[user_id].empty():
                message = await self.queues[user_id].get()
                await manager.send_to_user(message, user_id)
                await asyncio.sleep(0.1)
        except Exception as e:
            logger.error(f"Error processing queue for user {user_id}: {e}")
        finally:
            self.processing[user_id] = False

manager = ConnectionManager()
message_queue = MessageQueue()

WebSocketManager = ConnectionManager

async def handle_websocket_message(websocket: WebSocket, connection_id: str, message: str):
    try:
        data = json.loads(message)
        message_type = data.get("type")
        
        if message_type == "ping":
            await manager.send_personal_message({"type": "pong"}, connection_id)
        elif message_type == "chat_message":
            await process_chat_message(connection_id, data)
        elif message_type == "voice_message":
            await process_voice_message(connection_id, data)
        elif message_type == "image_analysis":
            await process_image_analysis(connection_id, data)
        else:
            logger.warning(f"Unknown message type: {message_type}")
            
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON received from {connection_id}")
    except Exception as e:
        logger.error(f"Error handling message from {connection_id}: {e}")

async def process_chat_message(connection_id: str, data: Dict[str, Any]):
    from .services.ai_conversation import AIConversationService
    
    connection_info = manager.get_connection_info(connection_id)
    if not connection_info:
        return
    
    user_id = connection_info["user_id"]
    session_id = connection_info["session_id"]
    
    ai_service = AIConversationService()
    
    response = await ai_service.process_conversation(
        message=data.get("message", ""),
        language=data.get("language", "en"),
        context=data.get("context", {}),
        user_id=user_id,
        session_id=session_id
    )
    
    await manager.send_personal_message({
        "type": "chat_response",
        "response": response.response,
        "confidence": response.confidence,
        "session_id": session_id
    }, connection_id)

async def process_voice_message(connection_id: str, data: Dict[str, Any]):
    from .services.voice_ai import VoiceAIService
    
    connection_info = manager.get_connection_info(connection_id)
    if not connection_info:
        return
    
    voice_service = VoiceAIService()
    
    audio_data = data.get("audio_data")
    language = data.get("language", "en")
    
    if audio_data:
        transcription = await voice_service.speech_to_text(audio_data, language)
        
        await manager.send_personal_message({
            "type": "voice_transcription",
            "text": transcription,
            "language": language
        }, connection_id)

async def process_image_analysis(connection_id: str, data: Dict[str, Any]):
    from .services.medical_ai import MedicalAIService
    
    connection_info = manager.get_connection_info(connection_id)
    if not connection_info:
        return
    
    medical_service = MedicalAIService()
    user_id = connection_info["user_id"]
    
    image_data = data.get("image_data")
    analysis_type = data.get("analysis_type", "general")
    language = data.get("language", "en")
    
    if image_data:
        analysis = await medical_service.analyze_medical_image_base64(
            image_data, analysis_type, user_id, language
        )
        
        await manager.send_personal_message({
            "type": "image_analysis_result",
            "analysis": analysis,
            "analysis_type": analysis_type
        }, connection_id)
