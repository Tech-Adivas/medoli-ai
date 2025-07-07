"""
Medical data models
"""

from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from datetime import datetime

class MedicalQuery(BaseModel):
    """Medical query model"""
    query: str
    language: str = "en"
    context: Dict[str, Any] = {}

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
    symptoms: List[str]
    analysis: str
    recommendations: List[str]
    severity: str  # low, medium, high, critical
    created_at: datetime = datetime.utcnow()

class NutritionSuggestion(BaseModel):
    """Nutrition suggestion model"""
    user_id: str
    user_profile: Dict[str, Any]
    nutrition_analysis: Dict[str, Any]
    nutrition_plan: Dict[str, Any]
    recommendations: List[str]
    meal_suggestions: List[Dict[str, Any]]
    language: str = "en"
    timestamp: datetime = datetime.utcnow()   