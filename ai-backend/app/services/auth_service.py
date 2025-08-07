"""
Authentication Service
Handles user authentication, JWT tokens, and password management
"""

from datetime import datetime, timedelta
from typing import Optional, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import logging

from app.core.config import settings
from app.models.user import User, UserCreate, UserLogin, UserResponse
from app.database import get_db_session, close_db_session

logger = logging.getLogger(__name__)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT token handling
security = HTTPBearer()

# Permission and Role enums
class Permission:
    """Permission enum for backward compatibility"""
    READ_PATIENT_RECORDS = "read_patient_records"
    WRITE_PATIENT_NOTES = "write_patient_notes"
    PRESCRIBE_MEDICATION = "prescribe_medication"

class UserRole:
    """User role enum for backward compatibility"""
    DOCTOR = "doctor"
    NURSE = "nurse"
    ADMIN = "admin"
    PATIENT = "patient"
    GUEST = "guest"

class AuthService:
    """Authentication service for user management"""
    
    def __init__(self):
        self.secret_key = settings.JWT_SECRET_KEY
        self.algorithm = settings.JWT_ALGORITHM
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[dict]:
        """Verify and decode a JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate a user with email and password"""
        try:
            db = get_db_session()
            user = db.query(User).filter(User.email == email).first()
            
            if not user:
                return None
            
            if not self.verify_password(password, user.hashed_password):
                return None
            
            # Update last login
            user.last_login = datetime.utcnow()
            db.commit()
            
            return user
            
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return None
        finally:
            close_db_session(db)
    
    async def create_user(self, user_data: UserCreate) -> Optional[User]:
        """Create a new user"""
        try:
            db = get_db_session()
            
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == user_data.email).first()
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )
            
            # Validate password confirmation
            if user_data.password != user_data.confirm_password:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Passwords do not match"
                )
            
            # Create new user
            hashed_password = self.get_password_hash(user_data.password)
            db_user = User(
                email=user_data.email,
                full_name=user_data.full_name,
                hashed_password=hashed_password,
                role=user_data.role,
                specialty=user_data.specialty,
                department=user_data.department,
                phone_number=user_data.phone_number
            )
            
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            
            return db_user
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"User creation error: {e}")
            db.rollback()
            return None
        finally:
            close_db_session(db)
    
    async def login_user(self, user_credentials: UserLogin) -> Optional[dict]:
        """Login a user and return access token"""
        user = await self.authenticate_user(user_credentials.email, user_credentials.password)
        
        if not user:
            return None
    
        # Create access token
        access_token_expires = timedelta(minutes=self.access_token_expire_minutes)
        access_token = self.create_access_token(
            data={"sub": user.email, "user_id": user.id, "role": user.role},
            expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": UserResponse(
                id=user.id,
                email=user.email,
                full_name=user.full_name,
                role=user.role,
                specialty=user.specialty,
                department=user.department,
                phone_number=user.phone_number,
                is_active=user.is_active,
                is_verified=user.is_verified,
                created_at=user.created_at,
                updated_at=user.updated_at,
                last_login=user.last_login
            )
        }
    
    async def get_current_user(self, token: str) -> Optional[User]:
        """Get current user from token"""
        payload = self.verify_token(token)
        if payload is None:
            return None
    
        email: str = payload.get("sub")
        if email is None:
            return None
        
        try:
            db = get_db_session()
            user = db.query(User).filter(User.email == email).first()
            return user
        except Exception as e:
            logger.error(f"Get current user error: {e}")
            return None
        finally:
            close_db_session(db)
    
    async def refresh_token(self, token: str) -> Optional[str]:
        """Refresh an access token"""
        payload = self.verify_token(token)
        if payload is None:
            return None
        
        # Create new token with same data but new expiration
        access_token_expires = timedelta(minutes=self.access_token_expire_minutes)
        new_token = self.create_access_token(
            data={"sub": payload.get("sub"), "user_id": payload.get("user_id"), "role": payload.get("role")},
            expires_delta=access_token_expires
        )
        
        return new_token

# Global auth service instance
auth_service = AuthService() 