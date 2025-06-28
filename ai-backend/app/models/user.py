"""
User Models
Pydantic models for user management
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr

class User(BaseModel):
    """User model"""
    id: str
    email: EmailStr
    name: str
    created_at: datetime = datetime.utcnow()
    is_active: bool = True

class UserCreate(BaseModel):
    """User creation model"""
    email: EmailStr
    name: str
    password: str

class UserLogin(BaseModel):
    """User login model"""
    email: EmailStr
    password: str

class UserBase(BaseModel):
    """Base user model"""
    email: EmailStr
    username: str
    full_name: str
    role: str = "Patient"
    preferred_language: str = "en"

class Token(BaseModel):
    """Token model"""
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    """Token data model"""
    email: Optional[str] = None 