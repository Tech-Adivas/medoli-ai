"""
User models for Pasaar marketplace
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field, EmailStr
from bson import ObjectId


class UserRole(str, Enum):
    """User roles"""
    INDIVIDUAL = "individual"
    BUSINESS = "business"
    AGENT = "agent"
    ADMIN = "admin"
    MODERATOR = "moderator"


class UserStatus(str, Enum):
    """User status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_KYC = "pending_kyc"
    VERIFIED = "verified"


class KYCStatus(str, Enum):
    """KYC verification status"""
    NOT_STARTED = "not_started"
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"


class TrustLevel(str, Enum):
    """User trust level"""
    NEW = "new"
    TRUSTED = "trusted"
    VERIFIED = "verified"
    PREMIUM = "premium"


class Language(str, Enum):
    """Supported languages"""
    ENGLISH = "en"
    HINDI = "hi"
    BENGALI = "bn"
    TAMIL = "ta"
    TELUGU = "te"
    MARATHI = "mr"
    GUJARATI = "gu"
    KANNADA = "kn"
    MALAYALAM = "ml"
    PUNJABI = "pa"


class UserBase(BaseModel):
    """Base user model"""
    phone: str = Field(..., description="Phone number (primary identifier)")
    email: Optional[EmailStr] = None
    name: str = Field(..., min_length=1, max_length=100)
    role: UserRole = UserRole.INDIVIDUAL
    status: UserStatus = UserStatus.ACTIVE
    language: Language = Language.ENGLISH
    
    # Profile information
    avatar: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[Dict[str, float]] = None  # {lat, lng}
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    
    # Preferences
    notification_preferences: Dict[str, bool] = Field(
        default_factory=lambda: {
            "sms": True,
            "whatsapp": True,
            "push": True,
            "email": False
        }
    )
    
    # Voice preferences
    voice_enabled: bool = True
    voice_language: Language = Language.ENGLISH
    voice_speed: float = Field(default=1.0, ge=0.5, le=2.0)
    
    # Accessibility
    accessibility_mode: bool = False
    large_text: bool = False
    high_contrast: bool = False
    screen_reader: bool = False


class UserCreate(UserBase):
    """User creation model"""
    password: Optional[str] = None  # Optional for phone-based auth
    otp_verified: bool = False
    terms_accepted: bool = False
    privacy_accepted: bool = False


class UserUpdate(BaseModel):
    """User update model"""
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    avatar: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[Dict[str, float]] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    language: Optional[Language] = None
    notification_preferences: Optional[Dict[str, bool]] = None
    voice_enabled: Optional[bool] = None
    voice_language: Optional[Language] = None
    voice_speed: Optional[float] = None
    accessibility_mode: Optional[bool] = None
    large_text: Optional[bool] = None
    high_contrast: Optional[bool] = None
    screen_reader: Optional[bool] = None


class User(UserBase):
    """Complete user model"""
    id: str = Field(default_factory=lambda: str(ObjectId()), alias="_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None
    
    # KYC and verification
    kyc_status: KYCStatus = KYCStatus.NOT_STARTED
    kyc_documents: List[Dict[str, Any]] = []
    trust_level: TrustLevel = TrustLevel.NEW
    trust_score: float = Field(default=0.0, ge=0.0, le=100.0)
    
    # Business specific fields
    business_name: Optional[str] = None
    business_type: Optional[str] = None
    gst_number: Optional[str] = None
    pan_number: Optional[str] = None
    
    # Agent specific fields
    agent_id: Optional[str] = None
    commission_rate: Optional[float] = None
    assigned_areas: List[str] = []
    
    # Statistics
    total_listings: int = 0
    total_sales: int = 0
    total_purchases: int = 0
    rating: float = Field(default=0.0, ge=0.0, le=5.0)
    review_count: int = 0
    
    # Security
    is_verified: bool = False
    is_blocked: bool = False
    failed_login_attempts: int = 0
    last_password_change: Optional[datetime] = None
    
    # Family/Group features
    family_id: Optional[str] = None
    family_role: Optional[str] = None
    parent_user_id: Optional[str] = None
    
    # Offline mode
    offline_data: Dict[str, Any] = Field(default_factory=dict)
    last_sync: Optional[datetime] = None
    
    # AI preferences
    ai_assistant_enabled: bool = True
    ai_price_suggestions: bool = True
    ai_negotiation_help: bool = True
    
    class Config:
        allow_population_by_field_name = True
        schema_extra = {
            "example": {
                "phone": "+919876543210",
                "name": "Rahul Kumar",
                "email": "rahul@example.com",
                "role": "individual",
                "language": "hi",
                "location": {"lat": 28.6139, "lng": 77.2090},
                "city": "New Delhi",
                "state": "Delhi",
                "pincode": "110001"
            }
        }


class UserResponse(BaseModel):
    """User response model (public data)"""
    id: str
    name: str
    avatar: Optional[str] = None
    role: UserRole
    status: UserStatus
    trust_level: TrustLevel
    trust_score: float
    rating: float
    review_count: int
    total_listings: int
    total_sales: int
    is_verified: bool
    created_at: datetime
    location: Optional[Dict[str, float]] = None
    city: Optional[str] = None
    state: Optional[str] = None
    
    # Business specific
    business_name: Optional[str] = None
    business_type: Optional[str] = None
    
    class Config:
        schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "name": "Rahul Kumar",
                "role": "individual",
                "trust_level": "trusted",
                "trust_score": 85.5,
                "rating": 4.2,
                "review_count": 15,
                "total_listings": 25,
                "total_sales": 12,
                "is_verified": True
            }
        }


class UserLogin(BaseModel):
    """User login model"""
    phone: str
    otp: Optional[str] = None
    password: Optional[str] = None
    device_id: Optional[str] = None
    biometric_data: Optional[Dict[str, Any]] = None


class UserOTP(BaseModel):
    """OTP verification model"""
    phone: str
    otp: str
    purpose: str = "login"  # login, register, reset_password


class UserPasswordReset(BaseModel):
    """Password reset model"""
    phone: str
    otp: str
    new_password: str


class UserKYC(BaseModel):
    """KYC submission model"""
    document_type: str  # aadhar, pan, driving_license, passport
    document_number: str
    document_image: str  # base64 encoded image
    selfie_image: str  # base64 encoded image
    address_proof: Optional[str] = None  # base64 encoded image


class UserTrustScore(BaseModel):
    """Trust score calculation model"""
    user_id: str
    score: float
    factors: List[str]  # List of factors affecting the score
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class UserActivity(BaseModel):
    """User activity tracking model"""
    user_id: str
    activity_type: str  # login, listing_created, purchase, sale, etc.
    activity_data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    location: Optional[Dict[str, float]] = None
    device_info: Optional[Dict[str, Any]] = None