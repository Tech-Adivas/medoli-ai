"""
Enhanced Multimodal AI API Endpoints
Exposes endpoints for multimodal fusion, explainability, clinical decision support, and edge AI
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import numpy as np

from app.ai.multimodal_fusion import MultimodalFusionEngine
from app.ai.explainable_ai import AdvancedMultimodalExplainer
from app.ai.clinical_decision_support import ClinicalDecisionSupport
from app.ai.edge_ai import EdgeAIModule

router = APIRouter(prefix="/api/enhanced-multimodal", tags=["Enhanced Multimodal AI"])

# Pydantic models for request/response
class MultimodalFusionRequest(BaseModel):
    text_data: Optional[str]
    image_data: Optional[list]  # Accepts list for np.ndarray
    structured_data: Optional[Dict[str, Any]]

class ExplainMultimodalRequest(BaseModel):
    fused_result: Dict[str, Any]

class ClinicalDecisionRequest(BaseModel):
    patient_data: Dict[str, Any]

class EdgeAIRequest(BaseModel):
    input_data: Dict[str, Any]

fusion_engine = MultimodalFusionEngine()
explainer = AdvancedMultimodalExplainer()
decision_support = ClinicalDecisionSupport()
edge_ai = EdgeAIModule()

@router.post("/fuse-modalities")
def fuse_modalities(request: MultimodalFusionRequest):
    image_np = np.array(request.image_data) if request.image_data is not None else None
    result = fusion_engine.fuse(request.text_data, image_np, request.structured_data)
    return result

@router.post("/explain-multimodal")
def explain_multimodal(request: ExplainMultimodalRequest):
    explanation = explainer.explain_multimodal(request.fused_result)
    return explanation

@router.post("/clinical-decision-support")
def clinical_decision_support(request: ClinicalDecisionRequest):
    result = decision_support.recommend(request.patient_data)
    return result

@router.post("/edge-infer")
def edge_infer(request: EdgeAIRequest):
    result = edge_ai.infer(request.input_data)
    return result 