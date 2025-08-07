"""
Users Endpoints
Handles user management operations
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.services.auth_service import AuthService
from app.models.user import UserResponse, UserUpdate

router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def get_current_user(
    current_user = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user information"""
    return current_user

@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_data: UserUpdate,
    current_user = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user information"""
    auth_service = AuthService()
    return await auth_service.update_user(db, current_user.id, user_data)

@router.get("/users", response_model=List[UserResponse])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    current_user = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of users (admin only)"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    auth_service = AuthService()
    return await auth_service.get_users(db, skip=skip, limit=limit) 