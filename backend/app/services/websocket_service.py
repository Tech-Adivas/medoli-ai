import asyncio
import json
import logging
from typing import Dict, Set, Optional
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime

from app.core.database import get_redis
from app.services.voice_service import VoiceAIService

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        self.user_connections: Dict[str, WebSocket] = {}
        self.live_streams: Dict[str, Dict] = {}

    async def connect(self, websocket: WebSocket, user_id: str, stream_id: Optional[str] = None):
        await websocket.accept()
        
        if stream_id:
            # Join live stream
            if stream_id not in self.active_connections:
                self.active_connections[stream_id] = set()
            self.active_connections[stream_id].add(websocket)
            
            # Store user connection
            self.user_connections[user_id] = websocket
            
            # Update viewer count
            await self.update_viewer_count(stream_id, 1)
            
            logger.info(f"User {user_id} joined live stream {stream_id}")
        else:
            # General connection
            self.user_connections[user_id] = websocket
            logger.info(f"User {user_id} connected")

    async def disconnect(self, websocket: WebSocket, user_id: str, stream_id: Optional[str] = None):
        if stream_id and stream_id in self.active_connections:
            self.active_connections[stream_id].discard(websocket)
            await self.update_viewer_count(stream_id, -1)
            logger.info(f"User {user_id} left live stream {stream_id}")
        
        if user_id in self.user_connections:
            del self.user_connections[user_id]
        
        logger.info(f"User {user_id} disconnected")

    async def send_personal_message(self, message: str, user_id: str):
        if user_id in self.user_connections:
            await self.user_connections[user_id].send_text(message)

    async def broadcast_to_stream(self, message: str, stream_id: str):
        if stream_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[stream_id]:
                try:
                    await connection.send_text(message)
                except WebSocketDisconnect:
                    disconnected.add(connection)
                except Exception as e:
                    logger.error(f"Error broadcasting to stream {stream_id}: {e}")
                    disconnected.add(connection)
            
            # Clean up disconnected connections
            self.active_connections[stream_id] -= disconnected

    async def update_viewer_count(self, stream_id: str, change: int):
        """Update viewer count in Redis"""
        try:
            redis_client = get_redis()
            live_key = f"live_stream:{stream_id}"
            current_viewers = await redis_client.hget(live_key, "viewers")
            new_viewers = max(0, int(current_viewers or 0) + change)
            await redis_client.hset(live_key, "viewers", new_viewers)
            
            # Broadcast updated viewer count
            await self.broadcast_to_stream(
                json.dumps({
                    "type": "viewer_update",
                    "viewers": new_viewers,
                    "timestamp": datetime.utcnow().isoformat()
                }),
                stream_id
            )
        except Exception as e:
            logger.error(f"Error updating viewer count: {e}")

manager = ConnectionManager()

class WebSocketService:
    def __init__(self):
        self.manager = manager

    async def handle_live_stream_connection(
        self, 
        websocket: WebSocket, 
        user_id: str, 
        stream_id: str,
        user_role: str = "viewer"
    ):
        """Handle live stream WebSocket connection"""
        await self.manager.connect(websocket, user_id, stream_id)
        
        try:
            # Send welcome message
            welcome_message = {
                "type": "welcome",
                "user_id": user_id,
                "stream_id": stream_id,
                "role": user_role,
                "timestamp": datetime.utcnow().isoformat()
            }
            await websocket.send_text(json.dumps(welcome_message))
            
            # Send current stream info
            stream_info = await self.get_stream_info(stream_id)
            await websocket.send_text(json.dumps({
                "type": "stream_info",
                "data": stream_info
            }))
            
            # Handle incoming messages
            while True:
                data = await websocket.receive_text()
                message_data = json.loads(data)
                
                await self.handle_stream_message(stream_id, user_id, message_data)
                
        except WebSocketDisconnect:
            await self.manager.disconnect(websocket, user_id, stream_id)
        except Exception as e:
            logger.error(f"Error in live stream connection: {e}")
            await self.manager.disconnect(websocket, user_id, stream_id)

    async def handle_stream_message(self, stream_id: str, user_id: str, message_data: Dict):
        """Handle incoming stream messages"""
        message_type = message_data.get("type")
        
        if message_type == "chat":
            await self.handle_chat_message(stream_id, user_id, message_data)
        elif message_type == "voice":
            await self.handle_voice_message(stream_id, user_id, message_data)
        elif message_type == "offer":
            await self.handle_offer_message(stream_id, user_id, message_data)
        elif message_type == "deal":
            await self.handle_deal_message(stream_id, user_id, message_data)
        elif message_type == "reaction":
            await self.handle_reaction_message(stream_id, user_id, message_data)

    async def handle_chat_message(self, stream_id: str, user_id: str, message_data: Dict):
        """Handle chat messages in live stream"""
        chat_message = {
            "type": "chat",
            "user_id": user_id,
            "message": message_data.get("message", ""),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Store in Redis
        await self.store_chat_message(stream_id, chat_message)
        
        # Broadcast to all viewers
        await self.manager.broadcast_to_stream(json.dumps(chat_message), stream_id)

    async def handle_voice_message(self, stream_id: str, user_id: str, message_data: Dict):
        """Handle voice messages in live stream"""
        try:
            # Process voice message
            voice_data = message_data.get("voice_data")
            if voice_data:
                # Convert voice to text
                text_result = await VoiceAIService.speech_to_text(voice_data)
                
                # Create voice message
                voice_message = {
                    "type": "voice",
                    "user_id": user_id,
                    "original_text": text_result.get("text", ""),
                    "confidence": text_result.get("confidence", 0),
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                # Store and broadcast
                await self.store_chat_message(stream_id, voice_message)
                await self.manager.broadcast_to_stream(json.dumps(voice_message), stream_id)
                
        except Exception as e:
            logger.error(f"Error processing voice message: {e}")

    async def handle_offer_message(self, stream_id: str, user_id: str, message_data: Dict):
        """Handle offer messages in live stream"""
        offer_message = {
            "type": "offer",
            "user_id": user_id,
            "amount": message_data.get("amount", 0),
            "message": message_data.get("message", ""),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Store offer
        await self.store_offer(stream_id, offer_message)
        
        # Broadcast to seller only
        await self.manager.send_personal_message(json.dumps(offer_message), user_id)

    async def handle_deal_message(self, stream_id: str, user_id: str, message_data: Dict):
        """Handle deal closing in live stream"""
        try:
            deal_data = {
                "type": "deal_closed",
                "buyer_id": user_id,
                "seller_id": message_data.get("seller_id"),
                "amount": message_data.get("amount", 0),
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Process deal
            await self.process_deal(stream_id, deal_data)
            
            # Broadcast deal closure
            await self.manager.broadcast_to_stream(json.dumps(deal_data), stream_id)
            
            # End live stream
            await self.end_live_stream(stream_id)
            
        except Exception as e:
            logger.error(f"Error processing deal: {e}")

    async def handle_reaction_message(self, stream_id: str, user_id: str, message_data: Dict):
        """Handle reactions in live stream"""
        reaction_message = {
            "type": "reaction",
            "user_id": user_id,
            "reaction": message_data.get("reaction", "👍"),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Broadcast reaction
        await self.manager.broadcast_to_stream(json.dumps(reaction_message), stream_id)

    async def store_chat_message(self, stream_id: str, message: Dict):
        """Store chat message in Redis"""
        try:
            redis_client = get_redis()
            live_key = f"live_stream:{stream_id}"
            
            # Get existing messages
            messages = await redis_client.hget(live_key, "messages")
            message_list = json.loads(messages) if messages else []
            
            # Add new message
            message_list.append(message)
            
            # Keep only last 100 messages
            if len(message_list) > 100:
                message_list = message_list[-100:]
            
            # Store updated messages
            await redis_client.hset(live_key, "messages", json.dumps(message_list))
            
        except Exception as e:
            logger.error(f"Error storing chat message: {e}")

    async def store_offer(self, stream_id: str, offer: Dict):
        """Store offer in Redis"""
        try:
            redis_client = get_redis()
            offers_key = f"live_offers:{stream_id}"
            
            # Store offer with expiry
            await redis_client.hset(offers_key, offer["user_id"], json.dumps(offer))
            await redis_client.expire(offers_key, 3600)  # 1 hour expiry
            
        except Exception as e:
            logger.error(f"Error storing offer: {e}")

    async def process_deal(self, stream_id: str, deal_data: Dict):
        """Process deal and create escrow"""
        try:
            # Create deal record in database
            # This would typically involve database operations
            logger.info(f"Processing deal for stream {stream_id}: {deal_data}")
            
            # Create escrow transaction
            escrow_data = {
                "deal_id": f"deal_{stream_id}_{datetime.utcnow().timestamp()}",
                "amount": deal_data["amount"],
                "buyer_id": deal_data["buyer_id"],
                "seller_id": deal_data["seller_id"],
                "status": "pending",
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Store escrow data
            redis_client = get_redis()
            escrow_key = f"escrow:{escrow_data['deal_id']}"
            await redis_client.hset(escrow_key, mapping=escrow_data)
            await redis_client.expire(escrow_key, 86400)  # 24 hours expiry
            
        except Exception as e:
            logger.error(f"Error processing deal: {e}")

    async def end_live_stream(self, stream_id: str):
        """End live stream and cleanup"""
        try:
            # Update product status
            # This would typically involve database operations
            
            # Cleanup Redis data
            redis_client = get_redis()
            await redis_client.delete(f"live_stream:{stream_id}")
            await redis_client.delete(f"live_offers:{stream_id}")
            
            # Notify all viewers
            end_message = {
                "type": "stream_ended",
                "stream_id": stream_id,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            await self.manager.broadcast_to_stream(json.dumps(end_message), stream_id)
            
            # Close all connections
            if stream_id in self.manager.active_connections:
                for connection in self.manager.active_connections[stream_id]:
                    await connection.close()
                del self.manager.active_connections[stream_id]
            
            logger.info(f"Live stream {stream_id} ended")
            
        except Exception as e:
            logger.error(f"Error ending live stream: {e}")

    async def get_stream_info(self, stream_id: str) -> Dict:
        """Get current stream information"""
        try:
            redis_client = get_redis()
            live_key = f"live_stream:{stream_id}"
            
            stream_data = await redis_client.hgetall(live_key)
            if not stream_data:
                return {"error": "Stream not found"}
            
            return {
                "stream_id": stream_id,
                "title": stream_data.get("title", ""),
                "viewers": int(stream_data.get("viewers", 0)),
                "started_at": stream_data.get("started_at", ""),
                "messages": json.loads(stream_data.get("messages", "[]"))
            }
            
        except Exception as e:
            logger.error(f"Error getting stream info: {e}")
            return {"error": "Failed to get stream info"}

    async def send_notification(self, user_id: str, notification: Dict):
        """Send notification to specific user"""
        notification_message = {
            "type": "notification",
            "data": notification,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        await self.manager.send_personal_message(
            json.dumps(notification_message), 
            user_id
        )

# Global WebSocket service instance
websocket_service = WebSocketService() 