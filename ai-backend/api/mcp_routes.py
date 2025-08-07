"""
Enhanced FastAPI routes for MCP integration with Role-Based Access Control
Provides REST API endpoints with advanced role-based features for healthcare professionals
"""

from fastapi import APIRouter, HTTPException, Depends, Request, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
from enum import Enum
import logging
import uuid

from mcp_client import get_mcp_client, MedoliMCPClient
from app.middleware.auth_middleware import require_auth, require_role, get_authenticated_user
from app.services.auth_service import UserRole, Permission
from app.services.enhanced_rbac_service import (
    enhanced_rbac_service, AdvancedUserRole, AdvancedPermission, 
    AccessLevel, UserContext
)
from app.services.role_based_mcp_client import (
    get_role_based_mcp_client, RoleBasedMCPClient, RoleBasedRequest,
    AnalysisComplexity, PriorityLevel
)
from app.config.role_based_config import role_based_config

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/mcp", tags=["Enhanced MCP Integration with RBAC"])

# Enhanced Pydantic models for role-based requests
class BaseRoleRequest(BaseModel):
    """Base model for all role-based requests"""
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    priority: str = "normal"
    complexity: str = "standard"
    context: Optional[Dict[str, Any]] = None
    
class TextGenerationRequest(BaseRoleRequest):
    prompt: str
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 1000
    use_ensemble: bool = False
    role_specific_features: Optional[Dict[str, bool]] = None

class MedicalQueryRequest(BaseRoleRequest):
    query: str
    patient_context: Optional[Dict[str, Any]] = None
    analysis_level: Optional[str] = "standard"
    include_evidence: bool = False

class ToolExecutionRequest(BaseRoleRequest):
    tool_name: str
    parameters: Dict[str, Any]
    role_validation: bool = True

class ComplianceCheckRequest(BaseRoleRequest):
    action: str
    context: Dict[str, Any]
    audit_level: str = "standard"

class DiagnosticRequest(BaseRoleRequest):
    symptoms: List[str]
    patient_data: Dict[str, Any]
    include_differential: bool = False
    include_recommendations: bool = False

# Role-specific request models
class DoctorDiagnosisRequest(BaseRoleRequest):
    patient_id: str
    symptoms: List[str]
    patient_history: Dict[str, Any]
    clinical_notes: Optional[str] = None
    specialty: Optional[str] = None
    differential_diagnosis: Optional[List[str]] = None
    request_evidence_based: bool = True

class NursingAssessmentRequest(BaseRoleRequest):
    patient_id: str
    vital_signs: Dict[str, Any]
    symptoms: List[str]
    nursing_notes: str
    assessment_type: str = "routine"
    care_plan_update: bool = True

class PharmacyRequest(BaseRoleRequest):
    patient_id: str
    medications: List[Dict[str, Any]]
    interaction_check: bool = True
    dosage_optimization: bool = False
    cost_analysis: bool = False

class PatientHealthRequest(BaseRoleRequest):
    query: str
    symptoms: Optional[List[str]] = None
    medical_history: Optional[Dict[str, Any]] = None
    personalized_advice: bool = True

class EmergencyRequest(BaseRoleRequest):
    emergency_level: str = "standard"
    patient_data: Dict[str, Any]
    override_restrictions: bool = False

@router.get("/tools")
@require_auth([Permission.AI_CONSULTATION])
async def list_tools(
    user = Depends(get_authenticated_user),
    client: MedoliMCPClient = Depends(get_mcp_client)
):
    """List available MCP tools filtered by user role"""
    try:
        all_tools = await client.list_tools()
        
        # Get role-specific tool access
        user_role_str = user.role.value if hasattr(user, 'role') else 'patient'
        role_config = role_based_config.get_role_config(user_role_str)
        allowed_models = role_config.get('features', {}).get('ai_models_access', []) if role_config else []
        
        # Filter tools based on role permissions
        filtered_tools = []
        for tool in all_tools:
            if (not allowed_models or 
                any(allowed in tool.name.lower() for allowed in allowed_models) or 
                "all_models" in allowed_models):
                
                filtered_tools.append({
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": tool.inputSchema,
                    "role_access": user_role_str,
                    "complexity_levels": role_config.get('features', {}).get('complexity_levels', ['basic']) if role_config else ['basic']
                })
        
        return {
            "user_role": user_role_str,
            "tools": filtered_tools,
            "total_available": len(filtered_tools),
            "role_specific_features": role_config.get('features', {}).get('enabled_features', []) if role_config else []
        }
    except Exception as e:
        logger.error(f"Failed to list tools: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/resources")
async def list_resources(client: MedoliMCPClient = Depends(get_mcp_client)):
    """List all available MCP resources"""
    try:
        resources = await client.list_resources()
        return {
            "resources": [
                {
                    "uri": resource.uri,
                    "name": resource.name,
                    "description": resource.description,
                    "mime_type": resource.mimeType
                }
                for resource in resources
            ]
        }
    except Exception as e:
        logger.error(f"Failed to list resources: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate")
async def generate_text(
    request: TextGenerationRequest,
    client: MedoliMCPClient = Depends(get_mcp_client)
):
    """Generate text using MCP server"""
    try:
        result = await client.generate_text(
            prompt=request.prompt,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            use_ensemble=request.use_ensemble
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
            
        return result
    except Exception as e:
        logger.error(f"Text generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/medical/query")
async def medical_query(
    request: MedicalQueryRequest,
    client: MedoliMCPClient = Depends(get_mcp_client)
):
    """Handle medical queries with compliance checks"""
    try:
        result = await client.medical_query(
            query=request.query,
            patient_context=request.patient_context
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
            
        return result
    except Exception as e:
        logger.error(f"Medical query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/tools/execute")
async def execute_tool(
    request: ToolExecutionRequest,
    client: MedoliMCPClient = Depends(get_mcp_client)
):
    """Execute a specific tool"""
    try:
        result = await client.execute_medical_tool(
            tool_name=request.tool_name,
            parameters=request.parameters
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
            
        return result
    except Exception as e:
        logger.error(f"Tool execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/medical/knowledge")
async def get_medical_knowledge(
    query: str,
    client: MedoliMCPClient = Depends(get_mcp_client)
):
    """Get medical knowledge context"""
    try:
        result = await client.get_medical_knowledge(query)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
            
        return result
    except Exception as e:
        logger.error(f"Medical knowledge retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/medical/patient-data")
async def get_patient_data(
    patient_id: str,
    client: MedoliMCPClient = Depends(get_mcp_client)
):
    """Get patient data with compliance checks"""
    try:
        result = await client.get_patient_data(patient_id)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
            
        return result
    except Exception as e:
        logger.error(f"Patient data retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/medical/diagnostic")
async def run_diagnostic(
    request: DiagnosticRequest,
    client: MedoliMCPClient = Depends(get_mcp_client)
):
    """Run diagnostic analysis"""
    try:
        result = await client.run_diagnostic(
            symptoms=request.symptoms,
            patient_data=request.patient_data
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
            
        return result
    except Exception as e:
        logger.error(f"Diagnostic analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/compliance/check")
async def check_compliance(
    request: ComplianceCheckRequest,
    client: MedoliMCPClient = Depends(get_mcp_client)
):
    """Check compliance for an action"""
    try:
        result = await client.check_compliance(
            action=request.action,
            context=request.context
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
            
        return result
    except Exception as e:
        logger.error(f"Compliance check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check(client: MedoliMCPClient = Depends(get_mcp_client)):
    """Health check for MCP integration"""
    try:
        # Try to list tools as a health check
        tools = await client.list_tools()
        return {
            "status": "healthy",
            "mcp_server": "connected",
            "available_tools": len(tools),
            "role_based_features": "enabled",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "mcp_server": "disconnected",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

# ============================================================================
# ROLE-BASED ADVANCED ENDPOINTS
# ============================================================================

@router.post("/doctor/comprehensive-analysis")
@require_auth([Permission.PROVIDE_CONSULTATION, Permission.VIEW_AI_ANALYSIS])
async def doctor_comprehensive_analysis(
    request: DoctorDiagnosisRequest,
    background_tasks: BackgroundTasks,
    user = Depends(get_authenticated_user),
    role_client: RoleBasedMCPClient = Depends(get_role_based_mcp_client)
):
    """
    Comprehensive medical analysis for doctors with advanced AI assistance
    
    Features:
    - Multi-stage diagnostic pipeline
    - Evidence-based recommendations
    - Differential diagnosis generation
    - Clinical decision support
    - Risk stratification
    """
    try:
        # Create role-based request
        role_request = RoleBasedRequest(
            user_id=user.id,
            user_role=AdvancedUserRole.DOCTOR,
            priority=PriorityLevel(request.priority),
            complexity=AnalysisComplexity(request.complexity),
            context=request.context or {}
        )
        
        # Execute comprehensive analysis
        result = await role_client.doctor_comprehensive_analysis(
            request=role_request,
            patient_data={
                "patient_id": request.patient_id,
                "symptoms": request.symptoms,
                "history": request.patient_history,
                "clinical_notes": request.clinical_notes,
                "differential": request.differential_diagnosis
            },
            clinical_context={
                "specialty": request.specialty,
                "evidence_based": request.request_evidence_based,
                "doctor_id": user.id
            }
        )
        
        # Background tasks for documentation and follow-up
        if result.get("success"):
            background_tasks.add_task(
                _log_clinical_analysis,
                user.id, request.patient_id, result
            )
        
        return result
        
    except Exception as e:
        logger.error(f"Doctor comprehensive analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/nurse/care-coordination")
@require_auth([Permission.ASSIST_CONSULTATION])
async def nurse_care_coordination(
    request: NursingAssessmentRequest,
    background_tasks: BackgroundTasks,
    user = Depends(get_authenticated_user),
    role_client: RoleBasedMCPClient = Depends(get_role_based_mcp_client)
):
    """
    Advanced nursing care coordination with AI-assisted care planning
    
    Features:
    - Comprehensive patient assessment
    - Care plan generation and updates
    - Risk assessment and monitoring
    - Family education planning
    - Discharge preparation
    """
    try:
        role_request = RoleBasedRequest(
            user_id=user.id,
            user_role=AdvancedUserRole.NURSE,
            priority=PriorityLevel(request.priority),
            complexity=AnalysisComplexity(request.complexity)
        )
        
        result = await role_client.nurse_care_coordination(
            request=role_request,
            patient_id=request.patient_id,
            care_requirements={
                "vital_signs": request.vital_signs,
                "symptoms": request.symptoms,
                "nursing_notes": request.nursing_notes,
                "assessment_type": request.assessment_type,
                "care_plan_update": request.care_plan_update
            }
        )
        
        if result.get("success"):
            background_tasks.add_task(
                _update_care_documentation,
                user.id, request.patient_id, result
            )
        
        return result
        
    except Exception as e:
        logger.error(f"Nurse care coordination failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pharmacist/medication-optimization")
@require_auth([Permission.PRESCRIBE_MEDICATION])
async def pharmacist_medication_optimization(
    request: PharmacyRequest,
    background_tasks: BackgroundTasks,
    user = Depends(get_authenticated_user),
    role_client: RoleBasedMCPClient = Depends(get_role_based_mcp_client)
):
    """
    Comprehensive medication optimization for pharmacists
    
    Features:
    - Drug interaction analysis
    - Dosage optimization
    - Therapeutic alternatives
    - Cost optimization
    - Adherence prediction
    - Monitoring requirements
    """
    try:
        role_request = RoleBasedRequest(
            user_id=user.id,
            user_role=AdvancedUserRole.PHARMACIST,
            priority=PriorityLevel(request.priority),
            complexity=AnalysisComplexity(request.complexity)
        )
        
        result = await role_client.pharmacist_medication_optimization(
            request=role_request,
            patient_medications=request.medications,
            patient_factors={
                "patient_id": request.patient_id,
                "interaction_check": request.interaction_check,
                "dosage_optimization": request.dosage_optimization,
                "cost_analysis": request.cost_analysis
            }
        )
        
        if result.get("success"):
            background_tasks.add_task(
                _log_medication_review,
                user.id, request.patient_id, result
            )
        
        return result
        
    except Exception as e:
        logger.error(f"Pharmacist medication optimization failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/patient/health-assistant")
@require_auth([Permission.SYMPTOM_ANALYSIS, Permission.AI_CONSULTATION])
async def patient_health_assistant(
    request: PatientHealthRequest,
    user = Depends(get_authenticated_user),
    role_client: RoleBasedMCPClient = Depends(get_role_based_mcp_client)
):
    """
    Personalized health assistant for patients
    
    Features:
    - Symptom assessment with patient-friendly explanations
    - Personalized health education
    - Lifestyle recommendations
    - Preventive care guidance
    - When to seek medical care
    """
    try:
        # Patients can only access their own data
        if user.role == UserRole.PATIENT:
            patient_context = request.medical_history or {}
            patient_context["patient_id"] = user.id
        else:
            raise HTTPException(status_code=403, detail="Patients can only access their own health data")
        
        role_request = RoleBasedRequest(
            user_id=user.id,
            user_role=AdvancedUserRole.PATIENT,
            priority=PriorityLevel(request.priority),
            complexity=AnalysisComplexity.STANDARD  # Limit patient complexity
        )
        
        result = await role_client.patient_personalized_health_assistant(
            request=role_request,
            health_query=request.query,
            patient_context={
                **patient_context,
                "symptoms": request.symptoms or [],
                "personalized_advice": request.personalized_advice,
                "language": getattr(user, 'preferred_language', 'en')
            }
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Patient health assistant failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/emergency/rapid-response")
@require_role("emergency")
async def emergency_rapid_response(
    request: EmergencyRequest,
    user = Depends(get_authenticated_user),
    role_client: RoleBasedMCPClient = Depends(get_role_based_mcp_client)
):
    """
    Emergency rapid response with priority processing
    
    Features:
    - Parallel processing for speed
    - Emergency triage protocols
    - Resource mobilization
    - Real-time decision support
    - Break-glass access when needed
    """
    try:
        role_request = RoleBasedRequest(
            user_id=user.id,
            user_role=AdvancedUserRole.EMERGENCY,
            priority=PriorityLevel.EMERGENCY,
            complexity=AnalysisComplexity.COMPREHENSIVE
        )
        
        # Add emergency override if requested
        emergency_data = request.patient_data.copy()
        if request.override_restrictions:
            emergency_data["override_permissions"] = True
            emergency_data["emergency_responder"] = user.id
        
        result = await role_client.emergency_rapid_assessment(
            request=role_request,
            emergency_data=emergency_data
        )
        
        # Emergency operations are always logged for audit
        logger.warning(
            "Emergency MCP operation executed",
            user_id=user.id,
            emergency_level=request.emergency_level,
            override_used=request.override_restrictions,
            processing_time_ms=result.get("processing_time_ms", 0)
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Emergency rapid response failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/role/capabilities")
@require_auth([Permission.VIEW_OWN_PROFILE])
async def get_user_role_capabilities(
    user = Depends(get_authenticated_user)
):
    """Get comprehensive role capabilities for the current user"""
    try:
        user_role_str = user.role.value if hasattr(user, 'role') else 'patient'
        role_config = role_based_config.get_role_config(user_role_str)
        
        if not role_config:
            raise HTTPException(status_code=404, detail="Role configuration not found")
        
        # Get user's effective access level
        effective_access = enhanced_rbac_service.get_effective_access_level(user.id)
        
        return {
            "user_id": user.id,
            "role": user_role_str,
            "display_name": role_config.get("display_name", user_role_str),
            "description": role_config.get("description", ""),
            "effective_access_level": effective_access.value if effective_access else "basic",
            "limits": role_config.get("limits", {}).__dict__ if role_config.get("limits") else {},
            "features": {
                "enabled_features": list(role_config.get("features", {}).get("enabled_features", [])),
                "ai_models_access": role_config.get("features", {}).get("ai_models_access", []),
                "api_endpoints": role_config.get("features", {}).get("api_endpoints", []),
                "integration_access": role_config.get("features", {}).get("integration_access", [])
            },
            "security": role_config.get("security", {}).__dict__ if role_config.get("security") else {},
            "specialty_configs": role_config.get("specialty_configs", {}),
            "ui_customization": role_config.get("ui_customization", {})
        }
        
    except Exception as e:
        logger.error(f"Failed to get role capabilities: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/admin/role-analytics")
@require_auth([Permission.VIEW_SYSTEM_LOGS])
async def get_role_based_analytics(
    time_period_days: int = 30,
    role_filter: Optional[str] = None,
    user = Depends(get_authenticated_user)
):
    """Get analytics for role-based system usage (Admin only)"""
    try:
        from datetime import timedelta
        
        analytics = enhanced_rbac_service.get_role_analytics(
            time_period=timedelta(days=time_period_days)
        )
        
        # Add additional system-wide analytics
        system_analytics = {
            "total_users": len(enhanced_rbac_service.user_contexts),
            "active_sessions": len(enhanced_rbac_service.active_sessions),
            "system_health": "operational",
            "role_distribution": {},
            "feature_usage": {}
        }
        
        # Calculate role distribution
        for user_context in enhanced_rbac_service.user_contexts.values():
            for role in user_context.roles:
                role_str = role.value
                system_analytics["role_distribution"][role_str] = \
                    system_analytics["role_distribution"].get(role_str, 0) + 1
        
        return {
            "analytics_period_days": time_period_days,
            "role_filter": role_filter,
            "usage_analytics": analytics,
            "system_analytics": system_analytics,
            "generated_at": datetime.utcnow().isoformat(),
            "generated_by": user.id
        }
        
    except Exception as e:
        logger.error(f"Failed to get role analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Background task helpers
async def _log_clinical_analysis(doctor_id: str, patient_id: str, result: Dict[str, Any]):
    """Log clinical analysis for audit trail"""
    logger.info(
        "Clinical analysis completed",
        doctor_id=doctor_id,
        patient_id=patient_id,
        success=result.get("success", False),
        confidence=result.get("confidence_score", 0)
    )

async def _update_care_documentation(nurse_id: str, patient_id: str, result: Dict[str, Any]):
    """Update care documentation system"""
    logger.info(
        "Care plan updated",
        nurse_id=nurse_id,
        patient_id=patient_id,
        care_plan_generated=result.get("success", False)
    )

async def _log_medication_review(pharmacist_id: str, patient_id: str, result: Dict[str, Any]):
    """Log medication review for compliance"""
    logger.info(
        "Medication review completed",
        pharmacist_id=pharmacist_id,
        patient_id=patient_id,
        optimization_applied=result.get("success", False),
        cost_savings=result.get("cost_savings", {})
    ) 