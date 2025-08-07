from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from typing import List, Dict, Any, Optional
import json
import asyncio
from datetime import datetime

from app.services.multimodal_agent_service import MultimodalAgentService, MultimodalInput
from app.services.hallucination_detection_service import HallucinationDetectionService
from app.services.llama_integration_service import LlamaIntegrationService, LlamaModelConfig
from app.services.enterprise_monitoring_service import EnterpriseMonitoringService
from app.core.auth import get_current_user, get_user_permissions
from app.core.permissions import require_auth

# Initialize services
multimodal_service = MultimodalAgentService()
hallucination_service = HallucinationDetectionService()
llama_service = LlamaIntegrationService()
monitoring_service = EnterpriseMonitoringService()

# Create router
enterprise_router = APIRouter(prefix="/api/enterprise", tags=["Enterprise Features"])

# ============================================================================
# MULTIMODAL AGENT ROUTES
# ============================================================================

@enterprise_router.post("/multimodal/process")
@require_auth
async def process_multimodal_content(
    content_type: str = Form(...),
    domain: str = Form(...),
    processing_requirements: str = Form("[]"),  # JSON string
    file: Optional[UploadFile] = File(None),
    text_content: Optional[str] = Form(None),
    metadata: Optional[str] = Form("{}"),  # JSON string
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Process multimodal content (image, audio, video, document, text)
    """
    try:
        # Parse JSON parameters
        processing_reqs = json.loads(processing_requirements)
        metadata_dict = json.loads(metadata)
        
        # Prepare content based on type
        if content_type in ["image", "audio", "video", "document"] and file:
            content = await file.read()
        elif content_type == "text" and text_content:
            content = text_content
        else:
            raise HTTPException(status_code=400, detail="Invalid content type or missing content")
        
        # Create multimodal input
        multimodal_input = MultimodalInput(
            content_type=content_type,
            content=content,
            metadata=metadata_dict,
            domain=domain,
            processing_requirements=processing_reqs
        )
        
        # Process content
        result = await multimodal_service.process_multimodal_input(multimodal_input)
        
        return {
            "success": True,
            "result": {
                "content_type": result.content_type,
                "processed_content": str(result.processed_content),
                "extracted_text": result.extracted_text,
                "visual_elements": result.visual_elements,
                "audio_transcript": result.audio_transcript,
                "document_structure": result.document_structure,
                "confidence_scores": result.confidence_scores,
                "processing_time": result.processing_time
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Multimodal processing error: {str(e)}")

@enterprise_router.get("/multimodal/domains")
@require_auth
async def get_multimodal_domains(
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get available domains for multimodal processing
    """
    try:
        domains = list(multimodal_service.domain_config.domain_configs.keys())
        return {
            "success": True,
            "domains": domains
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving domains: {str(e)}")

@enterprise_router.get("/multimodal/metrics")
@require_auth
async def get_multimodal_metrics(
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get multimodal processing metrics
    """
    try:
        return {
            "success": True,
            "metrics": multimodal_service.processing_metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving metrics: {str(e)}")

# ============================================================================
# HALLUCINATION DETECTION ROUTES
# ============================================================================

@enterprise_router.post("/hallucination/detect")
@require_auth
async def detect_hallucination(
    response: str,
    original_query: str,
    domain: str = "general",
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Detect potential hallucinations in AI responses
    """
    try:
        result = await hallucination_service.detect_hallucination(response, original_query, domain)
        
        return {
            "success": True,
            "result": {
                "is_hallucination": result.is_hallucination,
                "confidence": result.confidence,
                "detection_methods": result.detection_methods,
                "evidence": result.evidence,
                "suggestions": result.suggestions,
                "risk_level": result.risk_level
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hallucination detection error: {str(e)}")

@enterprise_router.post("/hallucination/prevent")
@require_auth
async def prevent_hallucination(
    response: str,
    original_query: str,
    domain: str = "general",
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Apply hallucination prevention techniques to responses
    """
    try:
        improved_response = await hallucination_service.prevent_hallucination(response, original_query, domain)
        
        return {
            "success": True,
            "improved_response": improved_response
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hallucination prevention error: {str(e)}")

@enterprise_router.get("/hallucination/metrics")
@require_auth
async def get_hallucination_metrics(
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get hallucination detection metrics
    """
    try:
        return {
            "success": True,
            "metrics": hallucination_service.metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving metrics: {str(e)}")

# ============================================================================
# LLAMA INTEGRATION ROUTES
# ============================================================================

@enterprise_router.post("/llama/generate")
@require_auth
async def generate_with_llama(
    prompt: str,
    model_name: str = "llama-2-7b",
    max_length: int = 512,
    temperature: float = 0.7,
    domain: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Generate text using Llama models
    """
    try:
        result = await llama_service.generate_text(
            prompt=prompt,
            model_name=model_name,
            max_length=max_length,
            temperature=temperature,
            domain=domain
        )
        
        return {
            "success": True,
            "result": {
                "text": result.text,
                "model_used": result.model_used,
                "generation_time": result.generation_time,
                "tokens_generated": result.tokens_generated,
                "confidence_score": result.confidence_score,
                "model_metadata": result.model_metadata
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Llama generation error: {str(e)}")

@enterprise_router.post("/llama/code")
@require_auth
async def generate_code_with_llama(
    prompt: str,
    language: str = "python",
    model_name: str = "codellama-7b",
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Generate code using CodeLlama models
    """
    try:
        result = await llama_service.generate_code(
            prompt=prompt,
            language=language,
            model_name=model_name
        )
        
        return {
            "success": True,
            "result": {
                "text": result.text,
                "model_used": result.model_used,
                "generation_time": result.generation_time,
                "tokens_generated": result.tokens_generated,
                "confidence_score": result.confidence_score,
                "model_metadata": result.model_metadata
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Code generation error: {str(e)}")

@enterprise_router.post("/llama/chat")
@require_auth
async def chat_with_llama(
    messages: List[Dict[str, str]],
    model_name: str = "llama-2-7b-chat",
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Chat completion using Llama models
    """
    try:
        result = await llama_service.chat_completion(messages, model_name)
        
        return {
            "success": True,
            "result": {
                "text": result.text,
                "model_used": result.model_used,
                "generation_time": result.generation_time,
                "tokens_generated": result.tokens_generated,
                "confidence_score": result.confidence_score,
                "model_metadata": result.model_metadata
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat completion error: {str(e)}")

@enterprise_router.post("/llama/embeddings")
@require_auth
async def get_llama_embeddings(
    text: str,
    model_name: str = "llama-2-7b",
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get embeddings using Llama models
    """
    try:
        embeddings = await llama_service.get_embeddings(text, model_name)
        
        return {
            "success": True,
            "embeddings": embeddings,
            "model_used": model_name,
            "embedding_dimension": len(embeddings)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding generation error: {str(e)}")

@enterprise_router.get("/llama/models")
@require_auth
async def get_available_llama_models(
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get available Llama models
    """
    try:
        models = list(llama_service.model_configs.keys())
        return {
            "success": True,
            "models": models
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving models: {str(e)}")

@enterprise_router.get("/llama/health")
@require_auth
async def get_llama_health(
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get Llama service health status
    """
    try:
        return {
            "success": True,
            "health": llama_service.model_health,
            "metrics": llama_service.metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving health: {str(e)}")

# ============================================================================
# ENTERPRISE MONITORING ROUTES
# ============================================================================

@enterprise_router.post("/monitoring/start")
@require_auth
async def start_monitoring(
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Start enterprise monitoring
    """
    try:
        await monitoring_service.start_monitoring()
        return {
            "success": True,
            "message": "Enterprise monitoring started successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting monitoring: {str(e)}")

@enterprise_router.post("/monitoring/stop")
@require_auth
async def stop_monitoring(
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Stop enterprise monitoring
    """
    try:
        await monitoring_service.stop_monitoring()
        return {
            "success": True,
            "message": "Enterprise monitoring stopped successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error stopping monitoring: {str(e)}")

@enterprise_router.get("/monitoring/metrics")
@require_auth
async def get_monitoring_metrics(
    metric_name: Optional[str] = None,
    hours: int = 24,
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get monitoring metrics
    """
    try:
        if metric_name:
            # Get specific metric
            end_time = datetime.now()
            start_time = datetime.fromtimestamp(end_time.timestamp() - (hours * 3600))
            metrics = monitoring_service.get_metrics(metric_name, start_time, end_time)
            return {
                "success": True,
                "metric_name": metric_name,
                "metrics": [
                    {
                        "timestamp": m.timestamp.isoformat(),
                        "value": m.value,
                        "labels": m.labels,
                        "metric_type": m.metric_type
                    } for m in metrics
                ]
            }
        else:
            # Get performance summary
            summary = monitoring_service.get_performance_summary(hours)
            return {
                "success": True,
                "summary": summary
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving metrics: {str(e)}")

@enterprise_router.get("/monitoring/alerts")
@require_auth
async def get_monitoring_alerts(
    active_only: bool = True,
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get monitoring alerts
    """
    try:
        if active_only:
            alerts = monitoring_service.get_active_alerts()
        else:
            alerts = monitoring_service.alerts
            
        return {
            "success": True,
            "alerts": [
                {
                    "id": alert.id,
                    "severity": alert.severity,
                    "message": alert.message,
                    "timestamp": alert.timestamp.isoformat(),
                    "source": alert.source,
                    "metadata": alert.metadata,
                    "resolved": alert.resolved,
                    "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None
                } for alert in alerts
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving alerts: {str(e)}")

@enterprise_router.post("/monitoring/alerts/{alert_id}/resolve")
@require_auth
async def resolve_alert(
    alert_id: str,
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Resolve a monitoring alert
    """
    try:
        monitoring_service.resolve_alert(alert_id)
        return {
            "success": True,
            "message": f"Alert {alert_id} resolved successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error resolving alert: {str(e)}")

@enterprise_router.get("/monitoring/health")
@require_auth
async def get_service_health(
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get service health status
    """
    try:
        health = monitoring_service.get_service_health()
        return {
            "success": True,
            "health": health
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving health: {str(e)}")

@enterprise_router.get("/monitoring/prometheus")
@require_auth
async def get_prometheus_metrics(
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get Prometheus-formatted metrics
    """
    try:
        metrics = monitoring_service.get_prometheus_metrics()
        return {
            "success": True,
            "metrics": metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving Prometheus metrics: {str(e)}")

# ============================================================================
# UNIFIED ENTERPRISE STATUS
# ============================================================================

@enterprise_router.get("/status")
@require_auth
async def get_enterprise_status(
    current_user: dict = Depends(get_current_user),
    permissions: dict = Depends(get_user_permissions)
):
    """
    Get comprehensive enterprise system status
    """
    try:
        status = {
            "multimodal_agent": {
                "available_domains": list(multimodal_service.domain_config.domain_configs.keys()),
                "metrics": multimodal_service.processing_metrics
            },
            "hallucination_detection": {
                "metrics": hallucination_service.metrics
            },
            "llama_integration": {
                "available_models": list(llama_service.model_configs.keys()),
                "loaded_models": list(llama_service.loaded_models.keys()),
                "health": llama_service.model_health,
                "metrics": llama_service.metrics
            },
            "monitoring": {
                "service_health": monitoring_service.get_service_health(),
                "active_alerts": len(monitoring_service.get_active_alerts()),
                "total_alerts": len(monitoring_service.alerts)
            }
        }
        
        return {
            "success": True,
            "enterprise_status": status,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving enterprise status: {str(e)}") 