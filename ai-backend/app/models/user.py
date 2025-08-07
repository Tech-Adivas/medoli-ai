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

class UserUpdate(BaseModel):
    """User update model"""
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None

class UserResponse(BaseModel):
    """User response model"""
    id: str
    email: EmailStr
    full_name: str
    role: str
    specialty: Optional[str] = None
    department: Optional[str] = None
    phone_number: Optional[str] = None
    is_active: bool = True
    is_verified: bool = False
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()
    last_login: Optional[datetime] = None

class TokenResponse(BaseModel):
    """Token response model"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: Optional[str] = None
    user: UserResponse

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