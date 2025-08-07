"""
Medical Models
Pydantic models for medical data handling
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel

class MedicalQuery(BaseModel):
    """Medical query model"""
    query: str
    user_id: str
    language: str = "en"
    timestamp: datetime = datetime.utcnow()

class MedicalAnalysis(BaseModel):
    """Medical analysis model"""
    analysis_id: str
    user_id: str
    image_type: str
    analysis_result: Dict[str, Any]
    ai_explanation: str
    confidence_score: float
    severity_level: str
    created_at: datetime = datetime.utcnow()

class SymptomAnalysis(BaseModel):
    """Symptom analysis model"""
    symptoms: str
    analysis_result: Dict[str, Any]
    ai_explanation: str
    confidence_score: float
    severity_level: str
    possible_conditions: List[str]
    recommendations: List[str]
    language: str
    timestamp: datetime = datetime.utcnow()
    user_id: str

class NutritionSuggestion(BaseModel):
    """Nutrition suggestion model"""
    user_profile: Dict[str, Any]
    nutrition_analysis: Dict[str, Any]
    nutrition_plan: Dict[str, Any]
    recommendations: List[str]
    meal_suggestions: List[str]
    language: str
    timestamp: datetime = datetime.utcnow()
    user_id: str 

class MedicalQueryCreate(BaseModel):
    """Medical query creation model"""
    user_id: str
    query_text: str
    language: str = "en"

class MedicalQueryResponse(BaseModel):
    """Medical query response model"""
    id: str
    user_id: str
    query_text: str
    language: str = "en"
    timestamp: datetime = datetime.utcnow()

class MedicalAnalysisCreate(BaseModel):
    """Medical analysis creation model"""
    query_id: str
    analysis_type: str
    input_data: Dict[str, Any]

class MedicalAnalysisResponse(BaseModel):
    """Medical analysis response model"""
    id: str
    query_id: str
    analysis_type: str
    result: Dict[str, Any]
    confidence_score: float
    created_at: datetime = datetime.utcnow() 