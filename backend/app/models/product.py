"""
Product models for Pasaar marketplace
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field
from bson import ObjectId


class ProductStatus(str, Enum):
    """Product status"""
    ACTIVE = "active"
    SOLD = "sold"
    INACTIVE = "inactive"
    PENDING_APPROVAL = "pending_approval"
    REJECTED = "rejected"
    EXPIRED = "expired"


class ProductCategory(str, Enum):
    """Product categories"""
    ELECTRONICS = "electronics"
    FASHION = "fashion"
    HOME_GARDEN = "home_garden"
    VEHICLES = "vehicles"
    BOOKS_MEDIA = "books_media"
    SPORTS_LEISURE = "sports_leisure"
    BEAUTY_HEALTH = "beauty_health"
    TOYS_GAMES = "toys_games"
    PETS = "pets"
    SERVICES = "services"
    FOOD_BEVERAGES = "food_beverages"
    AGRICULTURE = "agriculture"
    CRAFTS_HANDMADE = "crafts_handmade"
    OTHER = "other"


class Condition(str, Enum):
    """Product condition"""
    NEW = "new"
    LIKE_NEW = "like_new"
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"


class ListingType(str, Enum):
    """Listing type"""
    SALE = "sale"
    RENT = "rent"
    EXCHANGE = "exchange"
    WANTED = "wanted"
    SERVICE = "service"


class ProductBase(BaseModel):
    """Base product model"""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    category: ProductCategory
    subcategory: Optional[str] = None
    condition: Condition = Condition.GOOD
    listing_type: ListingType = ListingType.SALE
    
    # Pricing
    price: float = Field(..., gt=0)
    original_price: Optional[float] = None
    currency: str = "INR"
    negotiable: bool = True
    
    # Location
    location: Dict[str, float] = Field(..., description="{lat, lng}")
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    
    # Images and media
    images: List[str] = Field(default_factory=list)  # URLs or base64
    videos: List[str] = Field(default_factory=list)
    voice_description: Optional[str] = None  # Audio file URL
    
    # AI-generated fields
    ai_title: Optional[str] = None
    ai_description: Optional[str] = None
    ai_category: Optional[str] = None
    ai_price_suggestion: Optional[float] = None
    ai_quality_score: Optional[float] = None
    ai_tags: List[str] = Field(default_factory=list)
    
    # Voice data
    voice_title: Optional[str] = None  # Speech-to-text of title
    voice_description_text: Optional[str] = None  # Speech-to-text of description
    voice_language: Optional[str] = None
    
    # Features and specifications
    features: List[str] = Field(default_factory=list)
    specifications: Dict[str, Any] = Field(default_factory=dict)
    brand: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    
    # Delivery and pickup
    delivery_available: bool = False
    delivery_cost: Optional[float] = None
    pickup_available: bool = True
    pickup_locations: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Live streaming
    live_stream_enabled: bool = False
    live_stream_url: Optional[str] = None
    live_stream_schedule: Optional[datetime] = None


class ProductCreate(ProductBase):
    """Product creation model"""
    seller_id: str
    ai_generated: bool = False
    voice_created: bool = False
    bulk_upload: bool = False


class ProductUpdate(BaseModel):
    """Product update model"""
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[ProductCategory] = None
    subcategory: Optional[str] = None
    condition: Optional[Condition] = None
    price: Optional[float] = None
    original_price: Optional[float] = None
    negotiable: Optional[bool] = None
    location: Optional[Dict[str, float]] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    images: Optional[List[str]] = None
    videos: Optional[List[str]] = None
    voice_description: Optional[str] = None
    features: Optional[List[str]] = None
    specifications: Optional[Dict[str, Any]] = None
    delivery_available: Optional[bool] = None
    delivery_cost: Optional[float] = None
    pickup_available: Optional[bool] = None
    live_stream_enabled: Optional[bool] = None


class Product(ProductBase):
    """Complete product model"""
    id: str = Field(default_factory=lambda: str(ObjectId()), alias="_id")
    seller_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    status: ProductStatus = ProductStatus.ACTIVE
    expires_at: Optional[datetime] = None
    
    # AI and voice processing
    ai_generated: bool = False
    ai_processed_at: Optional[datetime] = None
    voice_created: bool = False
    voice_processed_at: Optional[datetime] = None
    bulk_upload: bool = False
    
    # Statistics
    views: int = 0
    likes: int = 0
    shares: int = 0
    inquiries: int = 0
    offers: int = 0
    
    # Trust and verification
    verified: bool = False
    quality_score: Optional[float] = None
    fraud_score: Optional[float] = None
    
    # Community features
    community_id: Optional[str] = None
    group_id: Optional[str] = None
    
    # Search and discovery
    search_keywords: List[str] = Field(default_factory=list)
    search_score: Optional[float] = None
    
    # Offline sync
    offline_created: bool = False
    last_sync: Optional[datetime] = None
    
    # Live streaming
    live_stream_status: Optional[str] = None
    live_stream_viewers: int = 0
    live_stream_duration: Optional[int] = None
    
    # Escrow
    escrow_enabled: bool = False
    escrow_amount: Optional[float] = None
    
    class Config:
        allow_population_by_field_name = True
        schema_extra = {
            "example": {
                "title": "iPhone 12 Pro Max",
                "description": "Excellent condition iPhone 12 Pro Max",
                "category": "electronics",
                "condition": "excellent",
                "price": 45000,
                "currency": "INR",
                "location": {"lat": 28.6139, "lng": 77.2090},
                "city": "New Delhi"
            }
        }


class ProductResponse(BaseModel):
    """Product response model"""
    id: str
    title: str
    description: Optional[str] = None
    category: ProductCategory
    condition: Condition
    price: float
    currency: str
    negotiable: bool
    location: Dict[str, float]
    city: Optional[str] = None
    state: Optional[str] = None
    images: List[str]
    videos: List[str]
    voice_description: Optional[str] = None
    ai_title: Optional[str] = None
    ai_description: Optional[str] = None
    ai_price_suggestion: Optional[float] = None
    ai_quality_score: Optional[float] = None
    ai_tags: List[str]
    voice_title: Optional[str] = None
    voice_description_text: Optional[str] = None
    features: List[str]
    specifications: Dict[str, Any]
    brand: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    delivery_available: bool
    delivery_cost: Optional[float] = None
    pickup_available: bool
    live_stream_enabled: bool
    live_stream_url: Optional[str] = None
    live_stream_schedule: Optional[datetime] = None
    seller: Dict[str, Any]  # Seller information
    created_at: datetime
    updated_at: datetime
    status: ProductStatus
    views: int
    likes: int
    shares: int
    inquiries: int
    offers: int
    verified: bool
    quality_score: Optional[float] = None
    community_id: Optional[str] = None
    group_id: Optional[str] = None
    escrow_enabled: bool
    escrow_amount: Optional[float] = None
    
    class Config:
        schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "title": "iPhone 12 Pro Max",
                "category": "electronics",
                "condition": "excellent",
                "price": 45000,
                "currency": "INR",
                "location": {"lat": 28.6139, "lng": 77.2090},
                "city": "New Delhi",
                "images": ["https://example.com/image1.jpg"],
                "seller": {
                    "id": "507f1f77bcf86cd799439012",
                    "name": "Rahul Kumar",
                    "rating": 4.5,
                    "trust_level": "trusted"
                }
            }
        }


class ProductSearch(BaseModel):
    """Product search model"""
    query: Optional[str] = None
    category: Optional[ProductCategory] = None
    subcategory: Optional[str] = None
    condition: Optional[Condition] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    location: Optional[Dict[str, float]] = None
    radius: Optional[float] = None  # in kilometers
    negotiable: Optional[bool] = None
    delivery_available: Optional[bool] = None
    pickup_available: Optional[bool] = None
    brand: Optional[str] = None
    features: Optional[List[str]] = None
    voice_search: bool = False
    voice_query: Optional[str] = None
    language: Optional[str] = None
    sort_by: str = "relevance"  # relevance, price_low, price_high, date, distance
    page: int = 1
    limit: int = 20


class ProductFilter(BaseModel):
    """Product filter model"""
    categories: List[ProductCategory] = Field(default_factory=list)
    conditions: List[Condition] = Field(default_factory=list)
    price_range: Optional[Dict[str, float]] = None
    locations: List[str] = Field(default_factory=list)
    brands: List[str] = Field(default_factory=list)
    features: List[str] = Field(default_factory=list)
    delivery_options: List[str] = Field(default_factory=list)
    trust_levels: List[str] = Field(default_factory=list)


class ProductAnalytics(BaseModel):
    """Product analytics model"""
    product_id: str
    views: int
    unique_views: int
    likes: int
    shares: int
    inquiries: int
    offers: int
    conversion_rate: float
    avg_time_on_page: float
    bounce_rate: float
    search_impressions: int
    search_clicks: int
    search_ctr: float
    date: datetime = Field(default_factory=datetime.utcnow)


class ProductVoiceData(BaseModel):
    """Product voice data model"""
    product_id: str
    voice_title: str
    voice_description: str
    voice_language: str
    voice_quality_score: float
    transcription_confidence: float
    processed_at: datetime = Field(default_factory=datetime.utcnow)


class ProductAIData(BaseModel):
    """Product AI processing data"""
    product_id: str
    ai_title: str
    ai_description: str
    ai_category: str
    ai_price_suggestion: float
    ai_quality_score: float
    ai_tags: List[str]
    confidence_scores: Dict[str, float]
    processed_at: datetime = Field(default_factory=datetime.utcnow)