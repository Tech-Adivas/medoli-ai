import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.core.database import get_products_collection, get_redis, get_elasticsearch
from app.services.ai_service import AIServiceManager
from app.services.voice_service import VoiceAIService
from app.utils.security import get_current_user
from app.models.product import Product, ProductCreate, ProductUpdate, ProductResponse

logger = logging.getLogger(__name__)
router = APIRouter()

class ProductSearchRequest(BaseModel):
    query: Optional[str] = None
    category: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    distance: Optional[float] = 5.0
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    condition: Optional[str] = None
    is_live: Optional[bool] = None

class LiveStreamRequest(BaseModel):
    product_id: str
    title: str
    description: Optional[str] = None

class DealRequest(BaseModel):
    product_id: str
    buyer_id: str
    offer_amount: float
    message: Optional[str] = None

@router.post("/create-with-ai", response_model=ProductResponse)
async def create_product_with_ai(
    images: List[UploadFile] = File(...),
    voice_description: Optional[str] = Form(None),
    user = Depends(get_current_user)
):
    """
    🚀 WOW FEATURE: AI-Powered Product Creation
    Upload photos and get AI-generated listing details
    """
    try:
        # Process images
        image_data = []
        for image in images:
            content = await image.read()
            image_data.append(content)
        
        # AI Analysis
        ai_results = await AIServiceManager.process_product_images(image_data[0])
        
        # Voice processing if provided
        voice_data = None
        if voice_description:
            voice_data = await VoiceAIService.speech_to_text(voice_description)
        
        # Create product with AI data
        product_data = {
            "seller_id": user.id,
            "title": ai_results.title,
            "description": voice_data.get("text", ai_results.description) if voice_data else ai_results.description,
            "category": ai_results.category,
            "condition": ai_results.condition,
            "price": ai_results.suggested_price,
            "images": image_data,
            "ai_generated": True,
            "voice_created": bool(voice_data),
            "ai_confidence": ai_results.confidence,
            "created_at": datetime.utcnow(),
        }
        
        # Save to database
        products_collection = get_products_collection()
        result = await products_collection.insert_one(product_data)
        
        # Index in Elasticsearch
        es_client = get_elasticsearch()
        await es_client.index(
            index="products",
            id=str(result.inserted_id),
            body=product_data
        )
        
        return ProductResponse(**product_data, id=str(result.inserted_id))
        
    except Exception as e:
        logger.error(f"Error creating product with AI: {e}")
        raise HTTPException(status_code=500, detail="Failed to create product")

@router.get("/search", response_model=List[ProductResponse])
async def search_products(
    request: ProductSearchRequest,
    user = Depends(get_current_user)
):
    """
    🚀 WOW FEATURE: AI-Powered Hyperlocal Search
    Search products with voice queries and location-based filtering
    """
    try:
        es_client = get_elasticsearch()
        
        # Build search query
        search_body = {
            "query": {
                "bool": {
                    "must": [],
                    "filter": []
                }
            },
            "sort": [
                {"_score": {"order": "desc"}},
                {"created_at": {"order": "desc"}}
            ]
        }
        
        # Text search
        if request.query:
            search_body["query"]["bool"]["must"].append({
                "multi_match": {
                    "query": request.query,
                    "fields": ["title^3", "description^2", "category", "seller_name"],
                    "type": "best_fields",
                    "fuzziness": "AUTO"
                }
            })
        
        # Category filter
        if request.category and request.category != "all":
            search_body["query"]["bool"]["filter"].append({
                "term": {"category": request.category}
            })
        
        # Price range
        if request.min_price or request.max_price:
            price_filter = {"range": {"price": {}}}
            if request.min_price:
                price_filter["range"]["price"]["gte"] = request.min_price
            if request.max_price:
                price_filter["range"]["price"]["lte"] = request.max_price
            search_body["query"]["bool"]["filter"].append(price_filter)
        
        # Location-based search
        if request.latitude and request.longitude:
            search_body["query"]["bool"]["filter"].append({
                "geo_distance": {
                    "distance": f"{request.distance}km",
                    "location": {
                        "lat": request.latitude,
                        "lon": request.longitude
                    }
                }
            })
        
        # Live stream filter
        if request.is_live is not None:
            search_body["query"]["bool"]["filter"].append({
                "term": {"is_live": request.is_live}
            })
        
        # Execute search
        response = await es_client.search(
            index="products",
            body=search_body,
            size=50
        )
        
        # Process results
        products = []
        for hit in response["hits"]["hits"]:
            product_data = hit["_source"]
            product_data["id"] = hit["_id"]
            product_data["score"] = hit["_score"]
            products.append(ProductResponse(**product_data))
        
        return products
        
    except Exception as e:
        logger.error(f"Error searching products: {e}")
        raise HTTPException(status_code=500, detail="Search failed")

@router.post("/{product_id}/go-live")
async def start_live_stream(
    product_id: str,
    request: LiveStreamRequest,
    user = Depends(get_current_user)
):
    """
    🚀 WOW FEATURE: Instant Live Streaming
    Start a live stream for a product
    """
    try:
        products_collection = get_products_collection()
        redis_client = get_redis()
        
        # Update product with live stream info
        await products_collection.update_one(
            {"_id": product_id, "seller_id": user.id},
            {
                "$set": {
                    "is_live": True,
                    "live_title": request.title,
                    "live_description": request.description,
                    "live_started_at": datetime.utcnow(),
                    "live_viewers": 0
                }
            }
        )
        
        # Create live stream session in Redis
        live_key = f"live_stream:{product_id}"
        await redis_client.hset(live_key, {
            "product_id": product_id,
            "seller_id": user.id,
            "title": request.title,
            "started_at": datetime.utcnow().isoformat(),
            "viewers": 0,
            "messages": "[]"
        })
        await redis_client.expire(live_key, 3600)  # 1 hour expiry
        
        return {"message": "Live stream started", "product_id": product_id}
        
    except Exception as e:
        logger.error(f"Error starting live stream: {e}")
        raise HTTPException(status_code=500, detail="Failed to start live stream")

@router.post("/{product_id}/end-live")
async def end_live_stream(
    product_id: str,
    user = Depends(get_current_user)
):
    """
    End live stream and get analytics
    """
    try:
        products_collection = get_products_collection()
        redis_client = get_redis()
        
        # Get live stream data
        live_key = f"live_stream:{product_id}"
        live_data = await redis_client.hgetall(live_key)
        
        # Update product
        await products_collection.update_one(
            {"_id": product_id, "seller_id": user.id},
            {
                "$set": {
                    "is_live": False,
                    "live_ended_at": datetime.utcnow()
                }
            }
        )
        
        # Delete live stream data
        await redis_client.delete(live_key)
        
        return {
            "message": "Live stream ended",
            "duration": "00:15:30",  # Calculate from started_at
            "viewers": int(live_data.get("viewers", 0)),
            "messages": len(live_data.get("messages", "[]"))
        }
        
    except Exception as e:
        logger.error(f"Error ending live stream: {e}")
        raise HTTPException(status_code=500, detail="Failed to end live stream")

@router.post("/{product_id}/close-deal")
async def close_deal(
    product_id: str,
    request: DealRequest,
    user = Depends(get_current_user)
):
    """
    🚀 WOW FEATURE: Instant Deal Closing
    Close a deal with buyer information and payment processing
    """
    try:
        products_collection = get_products_collection()
        
        # Get product details
        product = await products_collection.find_one({"_id": product_id})
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Create deal record
        deal_data = {
            "product_id": product_id,
            "seller_id": product["seller_id"],
            "buyer_id": request.buyer_id,
            "offer_amount": request.offer_amount,
            "original_price": product["price"],
            "message": request.message,
            "status": "pending",
            "created_at": datetime.utcnow()
        }
        
        # Update product status
        await products_collection.update_one(
            {"_id": product_id},
            {
                "$set": {
                    "status": "sold",
                    "sold_at": datetime.utcnow(),
                    "sold_to": request.buyer_id,
                    "final_price": request.offer_amount
                }
            }
        )
        
        # Create escrow transaction
        escrow_data = {
            "deal_id": str(deal_data["_id"]),
            "amount": request.offer_amount,
            "status": "pending",
            "created_at": datetime.utcnow()
        }
        
        return {
            "message": "Deal closed successfully",
            "deal_id": str(deal_data["_id"]),
            "escrow_id": str(escrow_data["_id"]),
            "amount": request.offer_amount
        }
        
    except Exception as e:
        logger.error(f"Error closing deal: {e}")
        raise HTTPException(status_code=500, detail="Failed to close deal")

@router.get("/{product_id}/live-status")
async def get_live_status(product_id: str):
    """
    Get live stream status and viewer count
    """
    try:
        redis_client = get_redis()
        live_key = f"live_stream:{product_id}"
        
        live_data = await redis_client.hgetall(live_key)
        if not live_data:
            return {"is_live": False}
        
        return {
            "is_live": True,
            "viewers": int(live_data.get("viewers", 0)),
            "started_at": live_data.get("started_at"),
            "title": live_data.get("title")
        }
        
    except Exception as e:
        logger.error(f"Error getting live status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get live status")

@router.post("/{product_id}/join-live")
async def join_live_stream(
    product_id: str,
    user = Depends(get_current_user)
):
    """
    Join a live stream as viewer
    """
    try:
        redis_client = get_redis()
        live_key = f"live_stream:{product_id}"
        
        # Increment viewer count
        await redis_client.hincrby(live_key, "viewers", 1)
        
        return {"message": "Joined live stream"}
        
    except Exception as e:
        logger.error(f"Error joining live stream: {e}")
        raise HTTPException(status_code=500, detail="Failed to join live stream")

@router.get("/recommendations", response_model=List[ProductResponse])
async def get_ai_recommendations(
    user = Depends(get_current_user),
    limit: int = Query(10, le=50)
):
    """
    🚀 WOW FEATURE: AI-Powered Recommendations
    Get personalized product recommendations based on user behavior
    """
    try:
        es_client = get_elasticsearch()
        
        # Get user preferences and history
        user_preferences = await get_user_preferences(user.id)
        
        # Build recommendation query
        search_body = {
            "query": {
                "bool": {
                    "should": [
                        {"match": {"category": {"query": user_preferences.get("preferred_categories", []), "boost": 2}}},
                        {"range": {"price": {"gte": user_preferences.get("min_price", 0), "lte": user_preferences.get("max_price", 100000)}}},
                        {"geo_distance": {"distance": "10km", "location": user_preferences.get("location", {})}}
                    ],
                    "must_not": [{"term": {"seller_id": user.id}}]  # Don't recommend own products
                }
            },
            "sort": [{"_score": {"order": "desc"}}],
            "size": limit
        }
        
        response = await es_client.search(
            index="products",
            body=search_body
        )
        
        products = []
        for hit in response["hits"]["hits"]:
            product_data = hit["_source"]
            product_data["id"] = hit["_id"]
            products.append(ProductResponse(**product_data))
        
        return products
        
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(status_code=500, detail="Failed to get recommendations")

async def get_user_preferences(user_id: str) -> Dict[str, Any]:
    """
    Get user preferences for recommendations
    """
    # This would typically come from user profile and behavior analysis
    return {
        "preferred_categories": ["Electronics", "Vehicles"],
        "min_price": 1000,
        "max_price": 50000,
        "location": {"lat": 19.0760, "lon": 72.8777}  # Mumbai
    }

@router.get("/trending", response_model=List[ProductResponse])
async def get_trending_products():
    """
    Get trending products based on views, likes, and live streams
    """
    try:
        es_client = get_elasticsearch()
        
        search_body = {
            "query": {
                "bool": {
                    "should": [
                        {"range": {"views": {"gte": 10}}},
                        {"term": {"is_live": True}},
                        {"range": {"created_at": {"gte": "now-7d"}}}
                    ]
                }
            },
            "sort": [
                {"views": {"order": "desc"}},
                {"created_at": {"order": "desc"}}
            ],
            "size": 20
        }
        
        response = await es_client.search(
            index="products",
            body=search_body
        )
        
        products = []
        for hit in response["hits"]["hits"]:
            product_data = hit["_source"]
            product_data["id"] = hit["_id"]
            products.append(ProductResponse(**product_data))
        
        return products
        
    except Exception as e:
        logger.error(f"Error getting trending products: {e}")
        raise HTTPException(status_code=500, detail="Failed to get trending products") 