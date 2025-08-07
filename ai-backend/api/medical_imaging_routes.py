"""
Medical Imaging API Routes
Comprehensive endpoints for medical image analysis and processing
"""

from fastapi import APIRouter, File, UploadFile, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from typing import List, Optional, Dict, Any
import asyncio
import logging
import uuid
from datetime import datetime
import io
import base64
from PIL import Image
import numpy as np

from ..features.medical_imaging import advanced_medical_imaging
from ..features.computer_vision import advanced_computer_vision
from ..mcp_client import mcp_client
from ..database.models import MedicalImage, AnalysisResult
from ..auth.dependencies import get_current_user
from ..utils.file_processing import process_medical_image, validate_image_format
from ..utils.encryption import encrypt_medical_data, decrypt_medical_data

router = APIRouter(prefix="/api/medical-imaging", tags=["Medical Imaging"])
logger = logging.getLogger(__name__)

@router.post("/upload")
async def upload_medical_image(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    modality: str = "xray",
    patient_id: Optional[str] = None,
    study_description: Optional[str] = None,
    urgency: str = "routine",
    current_user: dict = Depends(get_current_user)
):
    """
    Upload and process medical images
    
    Supported modalities: xray, ct, mri, ultrasound, mammography, 
                         pathology, dermatology, ophthalmology
    """
    try:
        # Validate file format
        if not validate_image_format(file.filename):
            raise HTTPException(status_code=400, detail="Unsupported image format")
        
        # Generate unique analysis ID
        analysis_id = str(uuid.uuid4())
        
        # Read and process image
        image_data = await file.read()
        processed_image = await process_medical_image(image_data, modality)
        
        # Store image securely
        encrypted_image = encrypt_medical_data(image_data)
        
        # Create database record
        medical_image = MedicalImage(
            id=analysis_id,
            patient_id=patient_id,
            user_id=current_user["id"],
            filename=file.filename,
            modality=modality,
            study_description=study_description,
            urgency=urgency,
            encrypted_data=encrypted_image,
            upload_timestamp=datetime.utcnow(),
            status="processing"
        )
        
        # Start background analysis
        background_tasks.add_task(
            analyze_medical_image_background,
            analysis_id,
            processed_image,
            modality,
            urgency
        )
        
        return JSONResponse({
            "analysis_id": analysis_id,
            "status": "processing",
            "message": "Image uploaded successfully. Analysis in progress.",
            "estimated_completion": "2-5 minutes",
            "modality": modality,
            "urgency": urgency
        })
        
    except Exception as e:
        logger.error(f"Image upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze")
async def analyze_medical_image(
    analysis_request: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """
    Comprehensive medical image analysis
    
    Request format:
    {
        "image_data": "base64_encoded_image",
        "modality": "xray|ct|mri|ultrasound|pathology|dermatology",
        "analysis_type": "comprehensive|focused|screening",
        "clinical_context": "optional clinical information",
        "ai_providers": ["medgemma", "openai", "google"],
        "ensemble_mode": true
    }
    """
    try:
        # Extract request parameters
        image_data = analysis_request.get("image_data")
        modality = analysis_request.get("modality", "xray")
        analysis_type = analysis_request.get("analysis_type", "comprehensive")
        clinical_context = analysis_request.get("clinical_context")
        ai_providers = analysis_request.get("ai_providers", ["medgemma"])
        ensemble_mode = analysis_request.get("ensemble_mode", False)
        
        if not image_data:
            raise HTTPException(status_code=400, detail="Image data required")
        
        # Decode base64 image
        try:
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            image_array = np.array(image)
        except Exception as e:
            raise HTTPException(status_code=400, detail="Invalid image data")
        
        # Comprehensive analysis
        results = {}
        
        # Computer vision analysis
        if analysis_type in ["comprehensive", "focused"]:
            cv_results = await advanced_computer_vision.comprehensive_analysis(
                image_array,
                analysis_type="full",
                modality=modality,
                patient_context={"clinical_context": clinical_context}
            )
            results["computer_vision"] = cv_results
        
        # Medical imaging AI analysis
        imaging_results = await advanced_medical_imaging.analyze_medical_image(
            image_array,
            modality=modality,
            analysis_type=analysis_type,
            clinical_context=clinical_context
        )
        results["medical_analysis"] = imaging_results
        
        # Multi-provider AI analysis if ensemble mode
        if ensemble_mode and len(ai_providers) > 1:
            ensemble_results = await mcp_client.image_analysis(
                image_data,
                modality,
                {"ensembleMode": True, "preferredProviders": ai_providers}
            )
            results["ensemble_analysis"] = ensemble_results
        
        # Generate comprehensive report
        comprehensive_report = await generate_imaging_report(
            results, modality, clinical_context
        )
        
        return JSONResponse({
            "analysis_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "modality": modality,
            "analysis_type": analysis_type,
            "results": results,
            "report": comprehensive_report,
            "confidence": calculate_overall_confidence(results),
            "recommendations": extract_recommendations(results),
            "urgency_assessment": assess_urgency(results),
            "ai_providers_used": ai_providers
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Image analysis failed: {e}")
        raise HTTPException(status_code=500, detail="Analysis failed")

@router.get("/analysis/{analysis_id}")
async def get_analysis_result(
    analysis_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get analysis results by ID"""
    try:
        # Fetch from database
        analysis = await get_analysis_from_db(analysis_id, current_user["id"])
        
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        return JSONResponse(analysis.to_dict())
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve analysis: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve analysis")

@router.post("/batch-analyze")
async def batch_analyze_images(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    modality: str = "xray",
    analysis_type: str = "screening",
    current_user: dict = Depends(get_current_user)
):
    """
    Batch analysis for multiple medical images
    Optimized for screening and population health studies
    """
    try:
        if len(files) > 50:  # Limit batch size
            raise HTTPException(status_code=400, detail="Maximum 50 images per batch")
        
        batch_id = str(uuid.uuid4())
        analysis_ids = []
        
        for file in files:
            if not validate_image_format(file.filename):
                continue  # Skip invalid files
            
            analysis_id = str(uuid.uuid4())
            analysis_ids.append(analysis_id)
            
            image_data = await file.read()
            processed_image = await process_medical_image(image_data, modality)
            
            # Queue for background processing
            background_tasks.add_task(
                analyze_medical_image_background,
                analysis_id,
                processed_image,
                modality,
                "routine"  # Batch processing is typically routine
            )
        
        return JSONResponse({
            "batch_id": batch_id,
            "analysis_ids": analysis_ids,
            "total_images": len(analysis_ids),
            "status": "processing",
            "estimated_completion": f"{len(analysis_ids) * 2} minutes"
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Batch analysis failed: {e}")
        raise HTTPException(status_code=500, detail="Batch analysis failed")

@router.post("/compare")
async def compare_medical_images(
    comparison_request: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """
    Compare multiple medical images for progression analysis
    
    Request format:
    {
        "images": [
            {"data": "base64_image", "timestamp": "2024-01-01", "label": "baseline"},
            {"data": "base64_image", "timestamp": "2024-06-01", "label": "follow_up"}
        ],
        "modality": "xray",
        "comparison_type": "progression|treatment_response|screening"
    }
    """
    try:
        images = comparison_request.get("images", [])
        modality = comparison_request.get("modality", "xray")
        comparison_type = comparison_request.get("comparison_type", "progression")
        
        if len(images) < 2:
            raise HTTPException(status_code=400, detail="At least 2 images required for comparison")
        
        # Process all images
        processed_images = []
        for img_data in images:
            image_bytes = base64.b64decode(img_data["data"])
            image = Image.open(io.BytesIO(image_bytes))
            processed_images.append({
                "array": np.array(image),
                "timestamp": img_data.get("timestamp"),
                "label": img_data.get("label", "unlabeled")
            })
        
        # Perform comparison analysis
        comparison_results = await advanced_medical_imaging.compare_images(
            processed_images,
            modality=modality,
            comparison_type=comparison_type
        )
        
        return JSONResponse({
            "comparison_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "modality": modality,
            "comparison_type": comparison_type,
            "images_compared": len(images),
            "results": comparison_results,
            "progression_analysis": comparison_results.get("progression", {}),
            "recommendations": comparison_results.get("recommendations", [])
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Image comparison failed: {e}")
        raise HTTPException(status_code=500, detail="Comparison failed")

@router.post("/3d-reconstruction")
async def create_3d_reconstruction(
    reconstruction_request: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """
    Create 3D reconstruction from multiple 2D slices (CT/MRI)
    """
    try:
        slices = reconstruction_request.get("slices", [])
        modality = reconstruction_request.get("modality", "ct")
        reconstruction_type = reconstruction_request.get("type", "volume")
        
        if len(slices) < 10:
            raise HTTPException(status_code=400, detail="Minimum 10 slices required for 3D reconstruction")
        
        # Process slices
        slice_arrays = []
        for slice_data in slices:
            image_bytes = base64.b64decode(slice_data["data"])
            image = Image.open(io.BytesIO(image_bytes))
            slice_arrays.append(np.array(image))
        
        # Create 3D volume
        volume = np.stack(slice_arrays, axis=0)
        
        # Perform 3D analysis
        reconstruction_results = await advanced_computer_vision._analyze_3d_volume(
            volume, modality
        )
        
        return JSONResponse({
            "reconstruction_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "modality": modality,
            "reconstruction_type": reconstruction_type,
            "slices_used": len(slices),
            "volume_dimensions": volume.shape,
            "results": reconstruction_results
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"3D reconstruction failed: {e}")
        raise HTTPException(status_code=500, detail="3D reconstruction failed")

@router.get("/download/{analysis_id}/report")
async def download_analysis_report(
    analysis_id: str,
    format: str = "pdf",
    current_user: dict = Depends(get_current_user)
):
    """Download comprehensive analysis report"""
    try:
        analysis = await get_analysis_from_db(analysis_id, current_user["id"])
        
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        # Generate report file
        report_file = await generate_report_file(analysis, format)
        
        return FileResponse(
            path=report_file,
            filename=f"medical_analysis_{analysis_id}.{format}",
            media_type=f"application/{format}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Report download failed: {e}")
        raise HTTPException(status_code=500, detail="Report download failed")

@router.post("/ai-training-feedback")
async def submit_training_feedback(
    feedback_request: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """
    Submit feedback for AI model training
    Used to improve model accuracy over time
    """
    try:
        analysis_id = feedback_request.get("analysis_id")
        feedback_type = feedback_request.get("type")  # "correction", "confirmation", "additional_info"
        feedback_data = feedback_request.get("data")
        expert_validation = feedback_request.get("expert_validation", False)
        
        # Store feedback for model training
        feedback_record = {
            "analysis_id": analysis_id,
            "feedback_type": feedback_type,
            "feedback_data": feedback_data,
            "expert_validation": expert_validation,
            "user_id": current_user["id"],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Queue for ML pipeline
        await queue_feedback_for_training(feedback_record)
        
        return JSONResponse({
            "status": "success",
            "message": "Feedback submitted successfully",
            "feedback_id": str(uuid.uuid4())
        })
        
    except Exception as e:
        logger.error(f"Feedback submission failed: {e}")
        raise HTTPException(status_code=500, detail="Feedback submission failed")

# Background task functions
async def analyze_medical_image_background(
    analysis_id: str,
    image_data: np.ndarray,
    modality: str,
    urgency: str
):
    """Background task for comprehensive image analysis"""
    try:
        logger.info(f"Starting background analysis for {analysis_id}")
        
        # Comprehensive analysis
        results = await advanced_medical_imaging.analyze_medical_image(
            image_data,
            modality=modality,
            analysis_type="comprehensive"
        )
        
        # Computer vision analysis
        cv_results = await advanced_computer_vision.comprehensive_analysis(
            image_data,
            analysis_type="full",
            modality=modality
        )
        
        # Combine results
        combined_results = {
            "medical_analysis": results,
            "computer_vision": cv_results,
            "overall_confidence": calculate_overall_confidence({
                "medical": results,
                "cv": cv_results
            })
        }
        
        # Update database
        await update_analysis_results(analysis_id, combined_results, "completed")
        
        # Send notification if urgent
        if urgency in ["urgent", "emergency"]:
            await send_urgent_notification(analysis_id, combined_results)
        
        logger.info(f"Background analysis completed for {analysis_id}")
        
    except Exception as e:
        logger.error(f"Background analysis failed for {analysis_id}: {e}")
        await update_analysis_results(analysis_id, {"error": str(e)}, "failed")

# Helper functions
async def generate_imaging_report(
    results: Dict[str, Any],
    modality: str,
    clinical_context: Optional[str]
) -> Dict[str, Any]:
    """Generate comprehensive imaging report"""
    return {
        "summary": "Comprehensive analysis completed",
        "key_findings": extract_key_findings(results),
        "recommendations": extract_recommendations(results),
        "follow_up": determine_follow_up(results, modality),
        "clinical_correlation": clinical_context or "No clinical context provided"
    }

def calculate_overall_confidence(results: Dict[str, Any]) -> float:
    """Calculate overall confidence score from multiple analyses"""
    confidences = []
    for analysis in results.values():
        if isinstance(analysis, dict) and "confidence" in analysis:
            confidences.append(analysis["confidence"])
    
    return sum(confidences) / len(confidences) if confidences else 0.5

def extract_recommendations(results: Dict[str, Any]) -> List[str]:
    """Extract actionable recommendations from analysis results"""
    recommendations = []
    for analysis in results.values():
        if isinstance(analysis, dict) and "recommendations" in analysis:
            recommendations.extend(analysis["recommendations"])
    
    return list(set(recommendations))  # Remove duplicates

def assess_urgency(results: Dict[str, Any]) -> str:
    """Assess urgency level based on findings"""
    # Simplified urgency assessment
    for analysis in results.values():
        if isinstance(analysis, dict) and "urgency" in analysis:
            if analysis["urgency"] in ["urgent", "emergency"]:
                return analysis["urgency"]
    
    return "routine"

def extract_key_findings(results: Dict[str, Any]) -> List[str]:
    """Extract key findings from analysis results"""
    findings = []
    for analysis in results.values():
        if isinstance(analysis, dict) and "findings" in analysis:
            findings.extend(analysis["findings"])
    
    return findings

def determine_follow_up(results: Dict[str, Any], modality: str) -> List[str]:
    """Determine appropriate follow-up actions"""
    follow_ups = []
    
    # Add modality-specific follow-ups based on findings
    if modality == "xray":
        follow_ups.append("Consider CT scan if abnormalities detected")
    elif modality == "ct":
        follow_ups.append("Consider MRI for soft tissue evaluation")
    
    return follow_ups

# Database helper functions (to be implemented)
async def get_analysis_from_db(analysis_id: str, user_id: str):
    """Retrieve analysis from database"""
    # Implementation depends on database setup
    pass

async def update_analysis_results(analysis_id: str, results: Dict[str, Any], status: str):
    """Update analysis results in database"""
    # Implementation depends on database setup
    pass

async def queue_feedback_for_training(feedback_record: Dict[str, Any]):
    """Queue feedback for ML model training"""
    # Implementation depends on ML pipeline setup
    pass

async def send_urgent_notification(analysis_id: str, results: Dict[str, Any]):
    """Send notification for urgent findings"""
    # Implementation depends on notification system
    pass

async def generate_report_file(analysis: Any, format: str) -> str:
    """Generate downloadable report file"""
    # Implementation depends on report generation requirements
    pass 