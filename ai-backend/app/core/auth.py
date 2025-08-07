"""
Authentication module for Medoli AI
Provides basic authentication functionality
"""

from typing import Optional
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from datetime import datetime, timedelta
import os

# Security scheme
security = HTTPBearer()

# Mock user for testing
MOCK_USER = {
    "id": "test_user_123",
    "email": "test@medoli.ai",
    "role": "user",
    "permissions": ["read", "write"]
}

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, "secret_key", algorithm="HS256")
    return encoded_jwt

def verify_token(token: str):
    """Verify JWT token"""
    try:
        # First, try to verify as a proper JWT token
        payload = jwt.decode(token, "secret_key", algorithms=["HS256"])
        return payload
    except jwt.PyJWTError:
        # If JWT verification fails, check if it's a test token for development
        if token.startswith("test_token_"):
            # Return a mock payload for test tokens
            return {
                "sub": "test@medoli.ai",
                "user_id": "test_user_123",
                "role": "user",
                "exp": datetime.utcnow().timestamp() + 86400,  # 24 hours from now
                "iat": datetime.utcnow().timestamp()
            }
        return None

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current authenticated user"""
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # For testing, return mock user
    return MOCK_USER

async def get_current_active_user(current_user = Depends(get_current_user)):
    """Get current active user"""
    if not current_user:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

async def get_user_permissions(current_user = Depends(get_current_user)):
    """Return permissions list for current user (mock)."""
    return current_user.get("permissions", [])

def create_test_token():
    """Create a test token for development"""
    return create_access_token(
        data={"sub": MOCK_USER["email"]},
        expires_delta=timedelta(days=7)
    ) 