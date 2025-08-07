import json
import logging
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.responses import JSONResponse

from app.services.websocket_service import websocket_service
from app.utils.security import get_current_user_ws
from app.core.database import get_redis

logger = logging.getLogger(__name__)
router = APIRouter()

@router.websocket("/ws/live-stream/{stream_id}")
async def live_stream_websocket(
    websocket: WebSocket,
    stream_id: str,
    user_id: Optional[str] = None,
    user_role: str = "viewer"
):
    """
    🚀 WOW FEATURE: Real-Time Live Streaming WebSocket
    Handle live stream connections with chat, voice, and deal closing
    """
    try:
        # Validate stream exists
        redis_client = get_redis()
        live_key = f"live_stream:{stream_id}"
        stream_exists = await redis_client.exists(live_key)
        
        if not stream_exists:
            await websocket.close(code=4004, reason="Stream not found")
            return
        
        # Handle the live stream connection
        await websocket_service.handle_live_stream_connection(
            websocket=websocket,
            user_id=user_id or "anonymous",
            stream_id=stream_id,
            user_role=user_role
        )
        
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for stream {stream_id}")
    except Exception as e:
        logger.error(f"Error in live stream WebSocket: {e}")
        await websocket.close(code=1011, reason="Internal server error")

@router.websocket("/ws/notifications/{user_id}")
async def notifications_websocket(
    websocket: WebSocket,
    user_id: str
):
    """
    WebSocket for real-time notifications
    """
    try:
        await websocket_service.manager.connect(websocket, user_id)
        
        # Send welcome message
        welcome_message = {
            "type": "welcome",
            "user_id": user_id,
            "message": "Connected to notifications",
            "timestamp": "2024-01-01T00:00:00Z"
        }
        await websocket.send_text(json.dumps(welcome_message))
        
        # Keep connection alive
        while True:
            try:
                # Wait for any message (ping/pong)
                data = await websocket.receive_text()
                # Echo back for heartbeat
                await websocket.send_text(data)
            except WebSocketDisconnect:
                break
                
    except WebSocketDisconnect:
        await websocket_service.manager.disconnect(websocket, user_id)
    except Exception as e:
        logger.error(f"Error in notifications WebSocket: {e}")
        await websocket.close(code=1011, reason="Internal server error")

@router.post("/live-stream/{stream_id}/chat")
async def send_chat_message(
    stream_id: str,
    message: str,
    user_id: str,
    user_name: str
):
    """
    Send chat message to live stream
    """
    try:
        chat_message = {
            "type": "chat",
            "user_id": user_id,
            "user_name": user_name,
            "message": message,
            "timestamp": "2024-01-01T00:00:00Z"
        }
        
        # Broadcast to stream
        await websocket_service.manager.broadcast_to_stream(
            json.dumps(chat_message),
            stream_id
        )
        
        # Store in Redis
        await websocket_service.store_chat_message(stream_id, chat_message)
        
        return {"message": "Chat message sent", "stream_id": stream_id}
        
    except Exception as e:
        logger.error(f"Error sending chat message: {e}")
        raise HTTPException(status_code=500, detail="Failed to send chat message")

@router.post("/live-stream/{stream_id}/offer")
async def send_offer(
    stream_id: str,
    user_id: str,
    amount: float,
    message: Optional[str] = None
):
    """
    Send offer in live stream
    """
    try:
        offer_message = {
            "type": "offer",
            "user_id": user_id,
            "amount": amount,
            "message": message or "",
            "timestamp": "2024-01-01T00:00:00Z"
        }
        
        # Store offer
        await websocket_service.store_offer(stream_id, offer_message)
        
        # Send to seller only
        await websocket_service.manager.send_personal_message(
            json.dumps(offer_message),
            user_id
        )
        
        return {"message": "Offer sent", "stream_id": stream_id, "amount": amount}
        
    except Exception as e:
        logger.error(f"Error sending offer: {e}")
        raise HTTPException(status_code=500, detail="Failed to send offer")

@router.post("/live-stream/{stream_id}/deal")
async def close_deal(
    stream_id: str,
    buyer_id: str,
    seller_id: str,
    amount: float
):
    """
    Close deal in live stream
    """
    try:
        deal_data = {
            "type": "deal_closed",
            "buyer_id": buyer_id,
            "seller_id": seller_id,
            "amount": amount,
            "timestamp": "2024-01-01T00:00:00Z"
        }
        
        # Process deal
        await websocket_service.process_deal(stream_id, deal_data)
        
        # Broadcast to all viewers
        await websocket_service.manager.broadcast_to_stream(
            json.dumps(deal_data),
            stream_id
        )
        
        # End live stream
        await websocket_service.end_live_stream(stream_id)
        
        return {
            "message": "Deal closed successfully",
            "stream_id": stream_id,
            "amount": amount,
            "buyer_id": buyer_id,
            "seller_id": seller_id
        }
        
    except Exception as e:
        logger.error(f"Error closing deal: {e}")
        raise HTTPException(status_code=500, detail="Failed to close deal")

@router.get("/live-stream/{stream_id}/status")
async def get_stream_status(stream_id: str):
    """
    Get live stream status and viewer count
    """
    try:
        stream_info = await websocket_service.get_stream_info(stream_id)
        return stream_info
        
    except Exception as e:
        logger.error(f"Error getting stream status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get stream status")

@router.post("/live-stream/{stream_id}/join")
async def join_stream(stream_id: str, user_id: str):
    """
    Join live stream as viewer
    """
    try:
        # Update viewer count
        await websocket_service.manager.update_viewer_count(stream_id, 1)
        
        return {"message": "Joined stream", "stream_id": stream_id, "user_id": user_id}
        
    except Exception as e:
        logger.error(f"Error joining stream: {e}")
        raise HTTPException(status_code=500, detail="Failed to join stream")

@router.post("/live-stream/{stream_id}/leave")
async def leave_stream(stream_id: str, user_id: str):
    """
    Leave live stream
    """
    try:
        # Update viewer count
        await websocket_service.manager.update_viewer_count(stream_id, -1)
        
        return {"message": "Left stream", "stream_id": stream_id, "user_id": user_id}
        
    except Exception as e:
        logger.error(f"Error leaving stream: {e}")
        raise HTTPException(status_code=500, detail="Failed to leave stream")

@router.get("/live-stream/{stream_id}/chat-history")
async def get_chat_history(stream_id: str, limit: int = 50):
    """
    Get chat history for live stream
    """
    try:
        redis_client = get_redis()
        live_key = f"live_stream:{stream_id}"
        
        messages = await redis_client.hget(live_key, "messages")
        if not messages:
            return {"messages": []}
        
        message_list = json.loads(messages)
        return {"messages": message_list[-limit:]}
        
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        raise HTTPException(status_code=500, detail="Failed to get chat history")

@router.get("/live-stream/{stream_id}/offers")
async def get_stream_offers(stream_id: str):
    """
    Get all offers for live stream
    """
    try:
        redis_client = get_redis()
        offers_key = f"live_offers:{stream_id}"
        
        offers = await redis_client.hgetall(offers_key)
        offer_list = []
        
        for user_id, offer_data in offers.items():
            offer = json.loads(offer_data)
            offer_list.append(offer)
        
        return {"offers": offer_list}
        
    except Exception as e:
        logger.error(f"Error getting stream offers: {e}")
        raise HTTPException(status_code=500, detail="Failed to get stream offers")

@router.post("/notifications/{user_id}")
async def send_notification(user_id: str, notification: dict):
    """
    Send notification to specific user
    """
    try:
        await websocket_service.send_notification(user_id, notification)
        return {"message": "Notification sent", "user_id": user_id}
        
    except Exception as e:
        logger.error(f"Error sending notification: {e}")
        raise HTTPException(status_code=500, detail="Failed to send notification") 