"""
Authentication endpoints for Pasaar marketplace
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel

from app.core.config import settings
from app.core.database import get_users_collection, get_redis
from app.models.user import UserCreate, UserLogin, UserOTP, UserPasswordReset, User
from app.services.auth_service import AuthService
from app.services.sms_service import SMSService
from app.utils.security import create_access_token, verify_token

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()


class TokenResponse(BaseModel):
    """Token response model"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str


class OTPResponse(BaseModel):
    """OTP response model"""
    message: str
    otp_sent: bool
    expires_in: int = 300  # 5 minutes


@router.post("/send-otp", response_model=OTPResponse)
async def send_otp(phone: str):
    """Send OTP to phone number"""
    try:
        # Validate phone number
        if not phone or len(phone) < 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid phone number"
            )
        
        # Generate OTP
        otp = AuthService.generate_otp()
        
        # Store OTP in Redis with expiration
        redis_client = get_redis()
        await redis_client.setex(f"otp:{phone}", 300, otp)  # 5 minutes expiry
        
        # Send OTP via SMS
        sms_service = SMSService()
        sms_sent = await sms_service.send_otp(phone, otp)
        
        if sms_sent:
            logger.info(f"OTP sent to {phone}")
            return OTPResponse(
                message="OTP sent successfully",
                otp_sent=True,
                expires_in=300
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send OTP"
            )
            
    except Exception as e:
        logger.error(f"OTP sending failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send OTP"
        )


@router.post("/verify-otp", response_model=TokenResponse)
async def verify_otp(otp_data: UserOTP):
    """Verify OTP and create user session"""
    try:
        # Get OTP from Redis
        redis_client = get_redis()
        stored_otp = await redis_client.get(f"otp:{otp_data.phone}")
        
        if not stored_otp or stored_otp.decode() != otp_data.otp:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid OTP"
            )
        
        # Get or create user
        users_collection = get_users_collection()
        user = await users_collection.find_one({"phone": otp_data.phone})
        
        if not user:
            # Create new user
            new_user = User(
                phone=otp_data.phone,
                name=f"User_{otp_data.phone[-4:]}",  # Default name
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            result = await users_collection.insert_one(new_user.dict(by_alias=True))
            user_id = str(result.inserted_id)
            
            # Update user with ID
            await users_collection.update_one(
                {"_id": result.inserted_id},
                {"$set": {"id": user_id}}
            )
            
            logger.info(f"New user created: {user_id}")
        else:
            user_id = str(user["_id"])
            
            # Update last login
            await users_collection.update_one(
                {"_id": user["_id"]},
                {"$set": {"last_login": datetime.utcnow()}}
            )
        
        # Generate tokens
        access_token = create_access_token(
            data={"sub": user_id, "phone": otp_data.phone}
        )
        refresh_token = create_access_token(
            data={"sub": user_id, "type": "refresh"},
            expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        )
        
        # Store refresh token in Redis
        await redis_client.setex(
            f"refresh_token:{user_id}",
            settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600,
            refresh_token
        )
        
        # Clear OTP
        await redis_client.delete(f"otp:{otp_data.phone}")
        
        logger.info(f"User logged in: {user_id}")
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"OTP verification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="OTP verification failed"
        )


@router.post("/register", response_model=TokenResponse)
async def register_user(user_data: UserCreate):
    """Register new user"""
    try:
        # Check if user already exists
        users_collection = get_users_collection()
        existing_user = await users_collection.find_one({"phone": user_data.phone})
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already exists"
            )
        
        # Create new user
        new_user = User(
            phone=user_data.phone,
            name=user_data.name,
            email=user_data.email,
            role=user_data.role,
            language=user_data.language,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        result = await users_collection.insert_one(new_user.dict(by_alias=True))
        user_id = str(result.inserted_id)
        
        # Update user with ID
        await users_collection.update_one(
            {"_id": result.inserted_id},
            {"$set": {"id": user_id}}
        )
        
        # Generate tokens
        access_token = create_access_token(
            data={"sub": user_id, "phone": user_data.phone}
        )
        refresh_token = create_access_token(
            data={"sub": user_id, "type": "refresh"},
            expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        )
        
        # Store refresh token
        redis_client = get_redis()
        await redis_client.setex(
            f"refresh_token:{user_id}",
            settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600,
            refresh_token
        )
        
        logger.info(f"New user registered: {user_id}")
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"User registration failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )


@router.post("/login", response_model=TokenResponse)
async def login_user(login_data: UserLogin):
    """Login user with phone/password or biometric"""
    try:
        users_collection = get_users_collection()
        
        # Find user
        user = await users_collection.find_one({"phone": login_data.phone})
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        user_id = str(user["_id"])
        
        # Validate login method
        if login_data.otp:
            # OTP login
            redis_client = get_redis()
            stored_otp = await redis_client.get(f"otp:{login_data.phone}")
            
            if not stored_otp or stored_otp.decode() != login_data.otp:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid OTP"
                )
                
        elif login_data.password:
            # Password login
            if not AuthService.verify_password(login_data.password, user.get("password_hash", "")):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid password"
                )
                
        elif login_data.biometric_data:
            # Biometric login
            if not AuthService.verify_biometric(login_data.biometric_data, user.get("biometric_data", {})):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Biometric verification failed"
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid login method"
            )
        
        # Update last login
        await users_collection.update_one(
            {"_id": user["_id"]},
            {"$set": {"last_login": datetime.utcnow()}}
        )
        
        # Generate tokens
        access_token = create_access_token(
            data={"sub": user_id, "phone": login_data.phone}
        )
        refresh_token = create_access_token(
            data={"sub": user_id, "type": "refresh"},
            expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        )
        
        # Store refresh token
        redis_client = get_redis()
        await redis_client.setex(
            f"refresh_token:{user_id}",
            settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600,
            refresh_token
        )
        
        logger.info(f"User logged in: {user_id}")
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(refresh_token: str):
    """Refresh access token"""
    try:
        # Verify refresh token
        payload = verify_token(refresh_token)
        user_id = payload.get("sub")
        token_type = payload.get("type")
        
        if not user_id or token_type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # Check if refresh token exists in Redis
        redis_client = get_redis()
        stored_refresh_token = await redis_client.get(f"refresh_token:{user_id}")
        
        if not stored_refresh_token or stored_refresh_token.decode() != refresh_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # Get user
        users_collection = get_users_collection()
        user = await users_collection.find_one({"_id": user_id})
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Generate new tokens
        access_token = create_access_token(
            data={"sub": user_id, "phone": user["phone"]}
        )
        new_refresh_token = create_access_token(
            data={"sub": user_id, "type": "refresh"},
            expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        )
        
        # Update refresh token in Redis
        await redis_client.setex(
            f"refresh_token:{user_id}",
            settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600,
            new_refresh_token
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token refresh failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed"
        )


@router.post("/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Logout user"""
    try:
        # Verify token
        payload = verify_token(credentials.credentials)
        user_id = payload.get("sub")
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        # Remove refresh token from Redis
        redis_client = get_redis()
        await redis_client.delete(f"refresh_token:{user_id}")
        
        logger.info(f"User logged out: {user_id}")
        
        return {"message": "Logged out successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Logout failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        )


@router.post("/reset-password")
async def reset_password(reset_data: UserPasswordReset):
    """Reset user password"""
    try:
        # Verify OTP
        redis_client = get_redis()
        stored_otp = await redis_client.get(f"otp:{reset_data.phone}")
        
        if not stored_otp or stored_otp.decode() != reset_data.otp:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid OTP"
            )
        
        # Update password
        users_collection = get_users_collection()
        password_hash = AuthService.hash_password(reset_data.new_password)
        
        await users_collection.update_one(
            {"phone": reset_data.phone},
            {
                "$set": {
                    "password_hash": password_hash,
                    "last_password_change": datetime.utcnow()
                }
            }
        )
        
        # Clear OTP
        await redis_client.delete(f"otp:{reset_data.phone}")
        
        logger.info(f"Password reset for: {reset_data.phone}")
        
        return {"message": "Password reset successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Password reset failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password reset failed"
        )


@router.get("/me")
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user information"""
    try:
        # Verify token
        payload = verify_token(credentials.credentials)
        user_id = payload.get("sub")
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        # Get user
        users_collection = get_users_collection()
        user = await users_collection.find_one({"_id": user_id})
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Remove sensitive fields
        user.pop("password_hash", None)
        user.pop("biometric_data", None)
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get current user failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user information"
        )