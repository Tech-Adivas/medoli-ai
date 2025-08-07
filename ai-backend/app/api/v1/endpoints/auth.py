"""
Authentication Endpoints
Handles user authentication and authorization
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.auth_service import AuthService
from app.models.user import UserCreate, UserResponse, TokenResponse

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@router.post("/register", response_model=UserResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    auth_service = AuthService()
    return await auth_service.register_user(db, user_data)

@router.post("/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login user and return access token"""
    auth_service = AuthService()
    return await auth_service.authenticate_user(db, form_data.username, form_data.password)

@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Refresh access token"""
    auth_service = AuthService()
    return await auth_service.refresh_token(db, token)

@router.post("/logout")
async def logout(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Logout user and invalidate token"""
    auth_service = AuthService()
    await auth_service.logout_user(db, token)
    return {"message": "Successfully logged out"} 