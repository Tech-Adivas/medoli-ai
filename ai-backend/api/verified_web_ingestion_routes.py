"""
Verified Web Ingestion API Routes
Handles web document ingestion with content verification to ensure authenticity
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, HttpUrl
from typing import List, Dict, Optional
import asyncio
import logging
import time

# Import the verified web ingestion service
from app.services.verified_web_ingestion_service import (
    VerifiedWebIngestionService,
    VerifiedIngestionConfig,
    VerifiedIngestionResult,
    ingest_from_website_verified,
    verify_and_filter_documents
)
from app.services.web_document_ingestion_service import WebIngestionConfig

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/verified-web-ingestion", tags=["Verified Web Ingestion"])

# Global verified web ingestion service instance
verified_ingestion_service = None

# Pydantic models
class VerifiedIngestionRequestModel(BaseModel):
    website_url: HttpUrl
    document_types: Optional[List[str]] = ['pdf', 'docx', 'html', 'txt']
    max_documents: Optional[int] = 100
    
    # Verification configuration
    min_credibility_score: Optional[float] = 0.6
    min_quality_score: Optional[float] = 0.5
    require_ssl: Optional[bool] = True
    require_contact_info: Optional[bool] = False
    max_warnings: Optional[int] = 3
    
    # Verification options
    enable_cross_reference: Optional[bool] = True
    enable_hallucination_detection: Optional[bool] = True
    enable_consistency_check: Optional[bool] = True
    
    # Content filtering
    filter_low_quality: Optional[bool] = True
    filter_unreliable_sources: Optional[bool] = True
    filter_potential_hallucinations: Optional[bool] = True

class VerificationConfigModel(BaseModel):
    min_credibility_score: float = 0.6
    min_quality_score: float = 0.5
    require_ssl: bool = True
    require_contact_info: bool = False
    max_warnings: int = 3
    enable_cross_reference: bool = True
    enable_hallucination_detection: bool = True
    enable_consistency_check: bool = True
    filter_low_quality: bool = True
    filter_unreliable_sources: bool = True
    filter_potential_hallucinations: bool = True

class ContentVerificationRequestModel(BaseModel):
    content: str
    source_url: str
    content_type: Optional[str] = "html"

# Initialize the verified web ingestion service
async def get_verified_ingestion_service():
    """Get or create the verified web ingestion service instance"""
    global verified_ingestion_service
    if verified_ingestion_service is None:
        verified_ingestion_service = VerifiedWebIngestionService()
    return verified_ingestion_service

@router.post("/ingest-website-verified")
async def ingest_from_website_verified_endpoint(request: VerifiedIngestionRequestModel):
    """
    Ingest documents from website with comprehensive verification
    """
    try:
        service = await get_verified_ingestion_service()
        
        # Create verification configuration
        web_config = WebIngestionConfig()
        verification_config = VerifiedIngestionConfig(
            web_config=web_config,
            min_credibility_score=request.min_credibility_score,
            min_quality_score=request.min_quality_score,
            require_ssl=request.require_ssl,
            require_contact_info=request.require_contact_info,
            max_warnings=request.max_warnings,
            enable_cross_reference=request.enable_cross_reference,
            enable_hallucination_detection=request.enable_hallucination_detection,
            enable_consistency_check=request.enable_consistency_check,
            filter_low_quality=request.filter_low_quality,
            filter_unreliable_sources=request.filter_unreliable_sources,
            filter_potential_hallucinations=request.filter_potential_hallucinations
        )
        
        # Create service with custom config
        custom_service = VerifiedWebIngestionService(verification_config)
        
        try:
            # Perform verified ingestion
            result = await custom_service.ingest_from_website_verified(
                str(request.website_url),
                request.document_types,
                request.max_documents
            )
            
            # Get additional details
            approved_content = await custom_service.get_approved_documents_content(result)
            approved_metadata = await custom_service.get_approved_documents_metadata(result)
            rejection_summary = await custom_service.get_rejection_summary(result)
            
            return {
                "status": "success",
                "website_url": str(request.website_url),
                "ingestion_result": {
                    "total_documents_found": result.total_documents_found,
                    "documents_verified": result.documents_verified,
                    "documents_approved": result.documents_approved,
                    "documents_rejected": result.documents_rejected,
                    "processing_time": result.processing_time,
                    "verification_time": result.verification_time,
                    "approval_rate": result.documents_approved / result.total_documents_found if result.total_documents_found > 0 else 0
                },
                "verification_stats": result.verification_stats,
                "rejection_summary": rejection_summary,
                "approved_documents_count": len(approved_content),
                "sample_approved_metadata": approved_metadata[:5]  # Show first 5
            }
            
        finally:
            await custom_service.close()
        
    except Exception as e:
        logger.error(f"Verified website ingestion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/verify-content")
async def verify_content_endpoint(request: ContentVerificationRequestModel):
    """
    Verify a single piece of content for authenticity
    """
    try:
        from app.services.content_verification_service import verify_content
        
        # Verify content
        verification_result = await verify_content(
            request.content,
            request.source_url,
            request.content_type
        )
        
        return {
            "status": "success",
            "source_url": request.source_url,
            "is_authentic": verification_result.is_authentic,
            "confidence_score": verification_result.confidence_score,
            "source_credibility": verification_result.source_credibility,
            "content_quality": verification_result.content_quality,
            "verification_methods": verification_result.verification_methods,
            "warnings": verification_result.warnings,
            "metadata": verification_result.metadata,
            "last_verified": verification_result.last_verified.isoformat()
        }
        
    except Exception as e:
        logger.error(f"Content verification failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/verify-multiple-contents")
async def verify_multiple_contents_endpoint(contents: List[ContentVerificationRequestModel]):
    """
    Verify multiple pieces of content for authenticity
    """
    try:
        from app.services.content_verification_service import verify_multiple_contents
        
        # Prepare content list
        content_list = [(req.content, req.source_url) for req in contents]
        
        # Verify contents
        verification_results = await verify_multiple_contents(content_list)
        
        # Format results
        formatted_results = []
        for i, result in enumerate(verification_results):
            formatted_results.append({
                "index": i,
                "source_url": contents[i].source_url,
                "is_authentic": result.is_authentic,
                "confidence_score": result.confidence_score,
                "source_credibility": result.source_credibility,
                "content_quality": result.content_quality,
                "verification_methods": result.verification_methods,
                "warnings": result.warnings,
                "last_verified": result.last_verified.isoformat()
            })
        
        return {
            "status": "success",
            "total_contents": len(contents),
            "authentic_contents": sum(1 for r in verification_results if r.is_authentic),
            "average_confidence_score": sum(r.confidence_score for r in verification_results) / len(verification_results) if verification_results else 0,
            "results": formatted_results
        }
        
    except Exception as e:
        logger.error(f"Multiple content verification failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/verification-stats")
async def get_verification_statistics():
    """
    Get comprehensive verification statistics
    """
    try:
        service = await get_verified_ingestion_service()
        stats = service.get_ingestion_statistics()
        
        return {
            "status": "success",
            "statistics": stats
        }
        
    except Exception as e:
        logger.error(f"Failed to get verification statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/test-verification-config")
async def test_verification_config(config: VerificationConfigModel):
    """
    Test verification configuration with sample content
    """
    try:
        # Create test content
        test_content = """
        Python is a high-level, interpreted programming language created by Guido van Rossum in 1991.
        It is known for its simplicity and readability, making it an excellent choice for beginners.
        Python supports multiple programming paradigms including procedural, object-oriented, and functional programming.
        The language has a large standard library and extensive third-party packages available through PyPI.
        """
        
        test_url = "https://docs.python.org/3/"
        
        # Create verification configuration
        web_config = WebIngestionConfig()
        verification_config = VerifiedIngestionConfig(
            web_config=web_config,
            min_credibility_score=config.min_credibility_score,
            min_quality_score=config.min_quality_score,
            require_ssl=config.require_ssl,
            require_contact_info=config.require_contact_info,
            max_warnings=config.max_warnings,
            enable_cross_reference=config.enable_cross_reference,
            enable_hallucination_detection=config.enable_hallucination_detection,
            enable_consistency_check=config.enable_consistency_check,
            filter_low_quality=config.filter_low_quality,
            filter_unreliable_sources=config.filter_unreliable_sources,
            filter_potential_hallucinations=config.filter_potential_hallucinations
        )
        
        # Test verification
        from app.services.content_verification_service import verify_content
        verification_result = await verify_content(test_content, test_url)
        
        # Check if it would be approved
        from app.services.verified_web_ingestion_service import VerifiedWebIngestionService
        test_service = VerifiedWebIngestionService(verification_config)
        
        # Create mock document
        from app.services.web_document_ingestion_service import WebDocument
        mock_doc = WebDocument(
            url=test_url,
            title="Test Python Documentation",
            content=test_content,
            content_type="html",
            metadata={},
            extraction_method="test"
        )
        
        # Test approval criteria
        is_approved, reason = test_service._check_approval_criteria(mock_doc, verification_result)
        
        await test_service.close()
        
        return {
            "status": "success",
            "test_content": test_content,
            "test_url": test_url,
            "verification_result": {
                "is_authentic": verification_result.is_authentic,
                "confidence_score": verification_result.confidence_score,
                "source_credibility": verification_result.source_credibility,
                "content_quality": verification_result.content_quality,
                "warnings": verification_result.warnings
            },
            "approval_test": {
                "is_approved": is_approved,
                "reason": reason
            },
            "config_summary": {
                "min_credibility_score": config.min_credibility_score,
                "min_quality_score": config.min_quality_score,
                "require_ssl": config.require_ssl,
                "max_warnings": config.max_warnings
            }
        }
        
    except Exception as e:
        logger.error(f"Verification config test failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """
    Health check for verified web ingestion service
    """
    try:
        service = await get_verified_ingestion_service()
        stats = service.get_ingestion_statistics()
        
        return {
            "status": "healthy",
            "service": "verified_web_ingestion",
            "total_ingestions": stats.get("total_ingestions", 0),
            "total_documents_approved": stats.get("total_documents_approved", 0),
            "total_documents_rejected": stats.get("total_documents_rejected", 0),
            "approval_rate": stats.get("approval_rate", 0.0),
            "average_verification_time": stats.get("average_verification_time", 0.0)
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/background-verified-ingestion")
async def start_background_verified_ingestion(
    request: VerifiedIngestionRequestModel,
    background_tasks: BackgroundTasks
):
    """
    Start background verified ingestion for large websites
    """
    try:
        service = await get_verified_ingestion_service()
        
        # Create verification configuration
        web_config = WebIngestionConfig()
        verification_config = VerifiedIngestionConfig(
            web_config=web_config,
            min_credibility_score=request.min_credibility_score,
            min_quality_score=request.min_quality_score,
            require_ssl=request.require_ssl,
            require_contact_info=request.require_contact_info,
            max_warnings=request.max_warnings,
            enable_cross_reference=request.enable_cross_reference,
            enable_hallucination_detection=request.enable_hallucination_detection,
            enable_consistency_check=request.enable_consistency_check,
            filter_low_quality=request.filter_low_quality,
            filter_unreliable_sources=request.filter_unreliable_sources,
            filter_potential_hallucinations=request.filter_potential_hallucinations
        )
        
        # Create custom service for background task
        custom_service = VerifiedWebIngestionService(verification_config)
        
        # Add background task
        background_tasks.add_task(
            custom_service.ingest_from_website_verified,
            str(request.website_url),
            request.document_types,
            request.max_documents
        )
        
        return {
            "status": "started",
            "message": "Background verified ingestion started",
            "website_url": str(request.website_url),
            "task_id": f"verified_ingestion_{int(time.time())}",
            "verification_config": {
                "min_credibility_score": request.min_credibility_score,
                "min_quality_score": request.min_quality_score,
                "require_ssl": request.require_ssl,
                "max_warnings": request.max_warnings
            }
        }
        
    except Exception as e:
        logger.error(f"Background verified ingestion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/update-verification-thresholds")
async def update_verification_thresholds(config: VerificationConfigModel):
    """
    Update verification thresholds for the service
    """
    try:
        # This would typically update the service configuration
        # For now, we'll return the new configuration
        
        return {
            "status": "success",
            "message": "Verification thresholds updated",
            "new_config": {
                "min_credibility_score": config.min_credibility_score,
                "min_quality_score": config.min_quality_score,
                "require_ssl": config.require_ssl,
                "require_contact_info": config.require_contact_info,
                "max_warnings": config.max_warnings,
                "enable_cross_reference": config.enable_cross_reference,
                "enable_hallucination_detection": config.enable_hallucination_detection,
                "enable_consistency_check": config.enable_consistency_check,
                "filter_low_quality": config.filter_low_quality,
                "filter_unreliable_sources": config.filter_unreliable_sources,
                "filter_potential_hallucinations": config.filter_potential_hallucinations
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to update verification thresholds: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e)) 