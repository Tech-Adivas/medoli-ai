"""
Main API Router
Combines all API endpoints into a single router
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, conversations, medical, clinical_docs, ps4_ps5_ps6_endpoints

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(conversations.router, prefix="/conversations", tags=["conversations"])
api_router.include_router(medical.router, prefix="/medical", tags=["medical"])
api_router.include_router(clinical_docs.router, prefix="/clinical-docs", tags=["clinical-documentation"])
api_router.include_router(ps4_ps5_ps6_endpoints.router, tags=["PS4-PS5-PS6 Advanced Services"]) 