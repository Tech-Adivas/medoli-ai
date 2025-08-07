"""
Clinical Documentation Endpoints
Handles clinical document generation and management
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.database import get_db
from app.services.auth_service import AuthService
from app.services.clinical_documentation_service import ClinicalDocumentationService

router = APIRouter()

@router.post("/generate")
async def generate_clinical_document(
    document_type: str,
    patient_data: Dict[str, Any],
    current_user = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Generate a clinical document"""
    service = ClinicalDocumentationService()
    return await service.generate_document(
        document_type=document_type,
        patient_data=patient_data,
        user_id=current_user.id
    )

@router.post("/voice-to-text")
async def process_voice_input(
    audio_file: UploadFile = File(...),
    current_user = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Convert voice input to text"""
    service = ClinicalDocumentationService()
    return await service.process_voice_input(audio_file, current_user.id)

@router.post("/batch-generate")
async def batch_generate_documents(
    documents: List[Dict[str, Any]],
    current_user = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Generate multiple clinical documents in batch"""
    service = ClinicalDocumentationService()
    return await service.batch_generate_documents(documents, current_user.id)

@router.get("/templates")
async def get_document_templates(
    current_user = Depends(AuthService.get_current_user)
):
    """Get available document templates"""
    service = ClinicalDocumentationService()
    return service.get_available_templates()

@router.post("/validate")
async def validate_document(
    document_content: Dict[str, Any],
    current_user = Depends(AuthService.get_current_user),
    db: Session = Depends(get_db)
):
    """Validate a clinical document"""
    service = ClinicalDocumentationService()
    return await service.validate_document(document_content, current_user.id) 