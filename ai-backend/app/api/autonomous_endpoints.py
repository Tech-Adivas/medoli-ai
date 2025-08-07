"""
Autonomous Agents API Endpoints
API endpoints for autonomous agents integration with Medoli AI
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
import asyncio

from app.services.autonomous_integration_service import AutonomousIntegrationService
from app.services.clinical_documentation_service import (
    DocumentRequest, PatientContext, ClinicalFindings, 
    DocumentType, DocumentTemplate, DocumentPriority
)
from app.services.enhanced_rbac_service import AdvancedUserRole, AdvancedPermission
from app.middleware.auth_middleware import get_current_user

logger = logging.getLogger(__name__)

# Initialize autonomous integration service
autonomous_service = AutonomousIntegrationService()

router = APIRouter(prefix="/api/v2/autonomous", tags=["Autonomous Agents"])

# Dependency for authentication
async def get_authenticated_user():
    """Get authenticated user with autonomous permissions"""
    user = await get_current_user()
    if not user or not user.has_permission(AdvancedPermission.AUTONOMOUS_AGENTS):
        raise HTTPException(status_code=403, detail="Insufficient permissions for autonomous agents")
    return user

# Autonomous Documentation Endpoint
@router.post("/generate-document")
async def generate_autonomous_document(
    request: DocumentRequest,
    provider_id: str,
    enable_autonomous: bool = True,
    user = Depends(get_authenticated_user)
):
    """Generate clinical document using autonomous agents"""
    try:
        logger.info(f"Autonomous document generation requested for patient {request.patient_context.patient_id}")
        
        result = await autonomous_service.integrate_autonomous_documentation(
            request=request,
            provider_id=provider_id,
            provider_role=user.role,
            enable_autonomous=enable_autonomous
        )
        
        return {
            "success": True,
            "result": result,
            "autonomous_used": result.get("autonomous_generated", False),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Autonomous document generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Autonomous Voice Processing Endpoint
@router.post("/process-voice")
async def process_autonomous_voice(
    voice_input: str,
    document_type: DocumentType,
    patient_context: PatientContext,
    provider_id: str,
    user = Depends(get_authenticated_user)
):
    """Process voice input using autonomous voice processing agent"""
    try:
        logger.info(f"Autonomous voice processing requested for provider {provider_id}")
        
        result = await autonomous_service.integrate_autonomous_voice_processing(
            voice_input=voice_input,
            document_type=document_type,
            patient_context=patient_context,
            provider_id=provider_id
        )
        
        return {
            "success": True,
            "result": result,
            "autonomous_processed": result.get("autonomous_processed", False),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Autonomous voice processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Autonomous Quality Assurance Endpoint
@router.post("/quality-assurance")
async def autonomous_quality_assurance(
    document: str,
    document_type: DocumentType,
    specialty: str = "general",
    user = Depends(get_authenticated_user)
):
    """Perform autonomous quality assurance on document"""
    try:
        logger.info(f"Autonomous quality assurance requested for {document_type.value}")
        
        result = await autonomous_service.integrate_autonomous_quality_assurance(
            document=document,
            document_type=document_type,
            specialty=specialty
        )
        
        return {
            "success": True,
            "result": result,
            "autonomous_enhanced": result.get("autonomous_enhanced", False),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Autonomous quality assurance failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Autonomous Workflow Orchestration Endpoint
@router.post("/orchestrate-workflow")
async def orchestrate_autonomous_workflow(
    workflow_type: str,
    patient_id: str,
    provider_id: str,
    triggers: Optional[List[str]] = None,
    user = Depends(get_authenticated_user)
):
    """Orchestrate autonomous workflow"""
    try:
        logger.info(f"Autonomous workflow orchestration requested for patient {patient_id}")
        
        result = await autonomous_service.integrate_autonomous_workflow(
            workflow_type=workflow_type,
            patient_id=patient_id,
            provider_id=provider_id,
            triggers=triggers or []
        )
        
        return {
            "success": True,
            "result": result,
            "autonomous_orchestrated": result.get("autonomous_orchestrated", False),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Autonomous workflow orchestration failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Complete Autonomous Workflow Endpoint
@router.post("/complete-workflow")
async def complete_autonomous_workflow(
    patient_id: str,
    provider_id: str,
    encounter_type: str,
    specialty: str = "general",
    urgency: str = "routine",
    voice_input: Optional[str] = None,
    triggers: Optional[List[str]] = None,
    user = Depends(get_authenticated_user)
):
    """Execute complete autonomous workflow from start to finish"""
    try:
        logger.info(f"Complete autonomous workflow requested for patient {patient_id}")
        
        # Use master orchestrator for complete workflow
        from app.services.autonomous_agents import MasterAgentOrchestrator
        orchestrator = MasterAgentOrchestrator()
        
        result = await orchestrator.orchestrate_autonomous_workflow(
            patient_id=patient_id,
            provider_id=provider_id,
            encounter_type=encounter_type,
            specialty=specialty,
            urgency=urgency,
            voice_input=voice_input,
            triggers=triggers or []
        )
        
        return {
            "success": result.success,
            "result": result.data,
            "autonomous_approved": result.data.get("autonomous_approved", False),
            "workflow_completed": result.data.get("workflow_completed", False),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Complete autonomous workflow failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Autonomous System Status Endpoint
@router.get("/system-status")
async def get_autonomous_system_status(
    user = Depends(get_authenticated_user)
):
    """Get autonomous system status and metrics"""
    try:
        status = await autonomous_service.get_autonomous_system_status()
        
        return {
            "success": True,
            "status": status,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get autonomous system status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Autonomous Mode Toggle Endpoint
@router.post("/toggle-mode")
async def toggle_autonomous_mode(
    enabled: bool,
    user = Depends(get_authenticated_user)
):
    """Toggle autonomous mode on/off"""
    try:
        if not user.has_permission(AdvancedPermission.SYSTEM_ADMIN):
            raise HTTPException(status_code=403, detail="Admin permission required")
        
        result = await autonomous_service.toggle_autonomous_mode(enabled)
        
        return {
            "success": True,
            "result": result,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to toggle autonomous mode: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Autonomous Configuration Endpoint
@router.post("/configure")
async def configure_autonomous_integration(
    config: Dict[str, Any],
    user = Depends(get_authenticated_user)
):
    """Configure autonomous integration settings"""
    try:
        if not user.has_permission(AdvancedPermission.SYSTEM_ADMIN):
            raise HTTPException(status_code=403, detail="Admin permission required")
        
        result = await autonomous_service.configure_autonomous_integration(config)
        
        return {
            "success": True,
            "result": result,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to configure autonomous integration: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Individual Agent Status Endpoint
@router.get("/agents/status")
async def get_individual_agent_status(
    user = Depends(get_authenticated_user)
):
    """Get status of individual autonomous agents"""
    try:
        from app.services.autonomous_agents import MasterAgentOrchestrator
        orchestrator = MasterAgentOrchestrator()
        
        agent_status = await orchestrator.get_agent_status()
        
        return {
            "success": True,
            "agent_status": agent_status,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get agent status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Performance Metrics Endpoint
@router.get("/performance-metrics")
async def get_autonomous_performance_metrics(
    time_window: str = "24h",
    user = Depends(get_authenticated_user)
):
    """Get autonomous agents performance metrics"""
    try:
        from app.services.autonomous_agents import MasterAgentOrchestrator
        orchestrator = MasterAgentOrchestrator()
        
        metrics = await orchestrator.get_performance_metrics()
        
        return {
            "success": True,
            "metrics": metrics,
            "time_window": time_window,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get performance metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Batch Processing Endpoint
@router.post("/batch-process")
async def batch_autonomous_processing(
    requests: List[Dict[str, Any]],
    user = Depends(get_authenticated_user)
):
    """Process multiple requests using autonomous agents"""
    try:
        logger.info(f"Batch autonomous processing requested for {len(requests)} items")
        
        results = []
        
        for request_data in requests:
            try:
                # Convert request data to DocumentRequest
                request = DocumentRequest(**request_data)
                
                result = await autonomous_service.integrate_autonomous_documentation(
                    request=request,
                    provider_id=request_data.get("provider_id", user.id),
                    provider_role=user.role,
                    enable_autonomous=True
                )
                
                results.append({
                    "patient_id": request.patient_context.patient_id,
                    "success": result.get("success", False),
                    "autonomous_used": result.get("autonomous_generated", False),
                    "result": result
                })
                
            except Exception as e:
                results.append({
                    "patient_id": request_data.get("patient_id", "unknown"),
                    "success": False,
                    "error": str(e),
                    "autonomous_used": False
                })
        
        # Calculate summary
        successful = sum(1 for r in results if r["success"])
        autonomous_used = sum(1 for r in results if r.get("autonomous_used", False))
        
        return {
            "success": True,
            "results": results,
            "summary": {
                "total_requests": len(requests),
                "successful": successful,
                "autonomous_used": autonomous_used,
                "success_rate": successful / len(requests) if requests else 0
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Batch autonomous processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Autonomous Agent Health Check Endpoint
@router.get("/health")
async def autonomous_health_check(
    user = Depends(get_authenticated_user)
):
    """Health check for autonomous agents"""
    try:
        # Check orchestrator health
        from app.services.autonomous_agents import MasterAgentOrchestrator
        orchestrator = MasterAgentOrchestrator()
        
        system_status = await orchestrator.get_system_status()
        
        # Check individual agents
        agent_status = await orchestrator.get_agent_status()
        
        # Determine overall health
        all_agents_healthy = all(
            status == "completed" or status == "idle" 
            for status in agent_status["agent_status"].values()
        )
        
        health_status = "healthy" if all_agents_healthy else "degraded"
        
        return {
            "success": True,
            "health": health_status,
            "system_status": system_status,
            "agent_status": agent_status,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Autonomous health check failed: {str(e)}")
        return {
            "success": False,
            "health": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

# Autonomous Agent Testing Endpoint
@router.post("/test-agent")
async def test_autonomous_agent(
    agent_type: str,
    test_data: Dict[str, Any],
    user = Depends(get_authenticated_user)
):
    """Test individual autonomous agent"""
    try:
        logger.info(f"Testing autonomous agent: {agent_type}")
        
        # Import and test specific agent
        if agent_type == "documentation":
            from app.services.autonomous_agents import AutonomousClinicalDocumentationAgent
            agent = AutonomousClinicalDocumentationAgent()
        elif agent_type == "voice":
            from app.services.autonomous_agents import IntelligentVoiceAgent
            agent = IntelligentVoiceAgent()
        elif agent_type == "quality":
            from app.services.autonomous_agents import AutonomousQualityAssuranceAgent
            agent = AutonomousQualityAssuranceAgent()
        elif agent_type == "workflow":
            from app.services.autonomous_agents import IntelligentWorkflowOrchestrationAgent
            agent = IntelligentWorkflowOrchestrationAgent()
        elif agent_type == "context":
            from app.services.autonomous_agents import IntelligentPatientContextAgent
            agent = IntelligentPatientContextAgent()
        elif agent_type == "decision":
            from app.services.autonomous_agents import AutonomousClinicalDecisionSupportAgent
            agent = AutonomousClinicalDecisionSupportAgent()
        elif agent_type == "compliance":
            from app.services.autonomous_agents import AutonomousComplianceAgent
            agent = AutonomousComplianceAgent()
        else:
            raise HTTPException(status_code=400, detail=f"Unknown agent type: {agent_type}")
        
        # Execute test
        result = await agent.execute(test_data)
        
        return {
            "success": True,
            "agent_type": agent_type,
            "test_result": result.data,
            "agent_success": result.success,
            "processing_time": result.processing_time,
            "confidence_score": result.confidence_score,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Agent test failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e)) 