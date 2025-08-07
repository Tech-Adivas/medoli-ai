"""
Main API router for Pasaar marketplace
"""

from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    users,
    products,
    ai,
    voice,
    search,
    communities,
    orders,
    payments,
    notifications,
    analytics,
    kyc,
    live_streams,
    escrow,
    agents,
    families,
    offline_sync,
    websocket
)

# Create main API router
api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"]
)

api_router.include_router(
    products.router,
    prefix="/products",
    tags=["Products"]
)

api_router.include_router(
    ai.router,
    prefix="/ai",
    tags=["AI Services"]
)

api_router.include_router(
    voice.router,
    prefix="/voice",
    tags=["Voice AI"]
)

api_router.include_router(
    search.router,
    prefix="/search",
    tags=["Search"]
)

api_router.include_router(
    communities.router,
    prefix="/communities",
    tags=["Communities"]
)

api_router.include_router(
    orders.router,
    prefix="/orders",
    tags=["Orders"]
)

api_router.include_router(
    payments.router,
    prefix="/payments",
    tags=["Payments"]
)

api_router.include_router(
    notifications.router,
    prefix="/notifications",
    tags=["Notifications"]
)

api_router.include_router(
    analytics.router,
    prefix="/analytics",
    tags=["Analytics"]
)

api_router.include_router(
    kyc.router,
    prefix="/kyc",
    tags=["KYC"]
)

api_router.include_router(
    live_streams.router,
    prefix="/live-streams",
    tags=["Live Streaming"]
)

api_router.include_router(
    escrow.router,
    prefix="/escrow",
    tags=["Escrow"]
)

api_router.include_router(
    agents.router,
    prefix="/agents",
    tags=["Agents"]
)

api_router.include_router(
    families.router,
    prefix="/families",
    tags=["Families"]
)

api_router.include_router(
    offline_sync.router,
    prefix="/offline-sync",
    tags=["Offline Sync"]
)

api_router.include_router(
    websocket.router,
    tags=["WebSocket"]
)