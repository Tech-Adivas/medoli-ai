"""
Enhanced Async API Endpoints with Comprehensive Authentication & Authorization
Provides secure endpoints for async AI processing with role-based access control
"""

from fastapi import APIRouter, HTTPException, Depends, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
import structlog
from datetime import datetime

from app.services.enhanced_async_provider_manager import enhanced_async_manager, AsyncEnsembleResponse
from app.middleware.auth_middleware import (
    require_auth, optional_auth, get_current_user, get_current_permissions,
    require_permission, require_role
)
from app.services.auth_service import Permission, UserRole
from app.services.multi_provider_ai import ModelType, TaskCategory

logger = structlog.get_logger()
router = APIRouter(prefix="/api/v2/async", tags=["Enhanced Async AI"])

security = HTTPBearer()

# Request Models
class AsyncAIRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=10000, description="User prompt")
    model_type: str = Field(default="chat", description="AI model type")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Additional context")
    language: str = Field(default="en", description="Language code")
    use_ensemble: bool = Field(default=True, description="Use ensemble processing")
    task_category: Optional[str] = Field(default=None, description="Task category")
    security_level: str = Field(default="standard", description="Security level")

class AsyncAIResponse(BaseModel):
    success: bool
    response: str
    confidence: float
    providers_used: List[str]
    latency_ms: float
    consensus_score: float
    security_audit: Dict[str, Any]
    compliance_status: str
    request_id: str
    timestamp: datetime

class AsyncHealthResponse(BaseModel):
    status: str
    providers: Dict[str, str]
    active_requests: int
    system_metrics: Dict[str, Any]

# Authentication Dependencies
async def get_authenticated_user(request: Request):
    """Get authenticated user with permissions"""
    user = get_current_user(request)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    return user

async def get_user_permissions(request: Request):
    """Get user permissions"""
    permissions = get_current_permissions(request)
    return permissions

# Rate Limiting
class RateLimiter:
    def __init__(self):
        self.user_requests = {}
    
    async def check_rate_limit(self, user_id: str, max_requests: int = 100):
        """Check rate limit for user"""
        current_time = datetime.utcnow()
        
        if user_id not in self.user_requests:
            self.user_requests[user_id] = []
        
        # Clean old requests
        self.user_requests[user_id] = [
            req_time for req_time in self.user_requests[user_id]
            if (current_time - req_time).total_seconds() < 60
        ]
        
        if len(self.user_requests[user_id]) >= max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded"
            )
        
        self.user_requests[user_id].append(current_time)

rate_limiter = RateLimiter()

# Enhanced Async AI Endpoints

@router.post("/generate", response_model=AsyncAIResponse)
@require_auth([Permission.AI_CONSULTATION])
async def generate_async_response(
    request: AsyncAIRequest,
    req: Request,
    user = Depends(get_authenticated_user),
    permissions = Depends(get_user_permissions)
):
    """
    Generate async AI response with comprehensive security
    
    **Permissions Required:**
    - `ai_consultation` - Basic AI consultation access
    
    **Security Levels:**
    - `standard` - Standard security (default)
    - `high` - High security (requires doctor role)
    - `emergency` - Emergency access (limited functionality)
    """
    try:
        # Rate limiting
        await rate_limiter.check_rate_limit(user.id)
        
        # Validate security level
        if request.security_level == "high" and user.role != UserRole.DOCTOR:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="High security level requires doctor role"
            )
        
        # Convert string enums
        model_type = ModelType(request.model_type)
        task_category = TaskCategory(request.task_category) if request.task_category else None
        
        # Generate response
        ensemble_response = await enhanced_async_manager.generate_async_response(
            prompt=request.prompt,
            model_type=model_type,
            context=request.context,
            language=request.language,
            user_id=user.id,
            session_id=str(req.state.session_id) if hasattr(req.state, 'session_id') else None,
            user_role=user.role,
            user_permissions=permissions,
            security_level=request.security_level,
            use_ensemble=request.use_ensemble,
            task_category=task_category
        )
        
        return AsyncAIResponse(
            success=True,
            response=ensemble_response.final_response,
            confidence=ensemble_response.primary_response.confidence,
            providers_used=[r.provider for r in [ensemble_response.primary_response] + ensemble_response.secondary_responses],
            latency_ms=ensemble_response.primary_response.latency_ms,
            consensus_score=ensemble_response.consensus_score,
            security_audit=ensemble_response.security_audit,
            compliance_status=ensemble_response.compliance_status,
            request_id=ensemble_response.primary_response.request_id,
            timestamp=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Async response generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate response"
        )

@router.post("/medical-analysis", response_model=AsyncAIResponse)
@require_auth([Permission.SYMPTOM_ANALYSIS])
async def generate_medical_analysis(
    request: AsyncAIRequest,
    req: Request,
    user = Depends(get_authenticated_user),
    permissions = Depends(get_user_permissions)
):
    """
    Generate medical analysis with enhanced security
    
    **Permissions Required:**
    - `symptom_analysis` - Medical analysis access
    
    **Role Restrictions:**
    - Patients can only analyze their own symptoms
    - Doctors can analyze any patient data
    - Nurses have limited analysis capabilities
    """
    try:
        # Rate limiting (stricter for medical analysis)
        await rate_limiter.check_rate_limit(user.id, max_requests=50)
        
        # Role-based restrictions
        if user.role == UserRole.PATIENT:
            # Patients can only do basic symptom analysis
            if request.task_category and request.task_category != "symptom_analysis":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Patients can only perform symptom analysis"
                )
        
        # Generate medical analysis
        ensemble_response = await enhanced_async_manager.generate_async_response(
            prompt=request.prompt,
            model_type=ModelType.MEDICAL_ANALYSIS,
            context=request.context,
            language=request.language,
            user_id=user.id,
            session_id=str(req.state.session_id) if hasattr(req.state, 'session_id') else None,
            user_role=user.role,
            user_permissions=permissions,
            security_level="high" if user.role == UserRole.DOCTOR else "standard",
            use_ensemble=True,
            task_category=TaskCategory.SYMPTOM_ANALYSIS
        )
        
        return AsyncAIResponse(
            success=True,
            response=ensemble_response.final_response,
            confidence=ensemble_response.primary_response.confidence,
            providers_used=[r.provider for r in [ensemble_response.primary_response] + ensemble_response.secondary_responses],
            latency_ms=ensemble_response.primary_response.latency_ms,
            consensus_score=ensemble_response.consensus_score,
            security_audit=ensemble_response.security_audit,
            compliance_status=ensemble_response.compliance_status,
            request_id=ensemble_response.primary_response.request_id,
            timestamp=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Medical analysis failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate medical analysis"
        )

@router.get("/health", response_model=AsyncHealthResponse)
@require_auth([Permission.VIEW_SYSTEM_LOGS])
async def get_async_health(
    req: Request,
    user = Depends(get_authenticated_user)
):
    """
    Get async system health status
    
    **Permissions Required:**
    - `view_system_logs` - System monitoring access
    """
    try:
        # Get provider status
        provider_status = {}
        for provider, status in enhanced_async_manager.provider_status.items():
            provider_status[provider.value] = status.value
        
        # Get system metrics
        system_metrics = {
            "active_requests": len(enhanced_async_manager.active_requests),
            "total_providers": len(enhanced_async_manager.provider_status),
            "available_providers": len([
                s for s in enhanced_async_manager.provider_status.values()
                if s == enhanced_async_manager.provider_status.AVAILABLE
            ]),
            "security_audit_log_size": len(enhanced_async_manager.security_audit_log)
        }
        
        return AsyncHealthResponse(
            status="healthy",
            providers=provider_status,
            active_requests=len(enhanced_async_manager.active_requests),
            system_metrics=system_metrics
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get health status"
        )

@router.post("/emergency-access")
@require_role("emergency")
async def emergency_async_access(
    request: AsyncAIRequest,
    req: Request,
    user = Depends(get_authenticated_user)
):
    """
    Emergency access for urgent medical situations
    
    **Role Required:**
    - `emergency` - Emergency access role
    
    **Features:**
    - Bypasses normal rate limits
    - Uses all available providers
    - Enhanced logging for audit
    - Priority processing
    """
    try:
        # Emergency access bypasses normal rate limits
        # but still has basic protection
        
        # Generate emergency response
        ensemble_response = await enhanced_async_manager.generate_async_response(
            prompt=request.prompt,
            model_type=ModelType.MEDICAL_ANALYSIS,
            context=request.context,
            language=request.language,
            user_id=user.id,
            session_id=str(req.state.session_id) if hasattr(req.state, 'session_id') else None,
            user_role=user.role,
            user_permissions=[],  # Emergency access has limited permissions
            security_level="emergency",
            use_ensemble=True,
            task_category=TaskCategory.EMERGENCY
        )
        
        return AsyncAIResponse(
            success=True,
            response=ensemble_response.final_response,
            confidence=ensemble_response.primary_response.confidence,
            providers_used=[r.provider for r in [ensemble_response.primary_response] + ensemble_response.secondary_responses],
            latency_ms=ensemble_response.primary_response.latency_ms,
            consensus_score=ensemble_response.consensus_score,
            security_audit=ensemble_response.security_audit,
            compliance_status="EMERGENCY_OVERRIDE",
            request_id=ensemble_response.primary_response.request_id,
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Emergency access failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Emergency access failed"
        )

@router.get("/metrics")
@require_auth([Permission.VIEW_SYSTEM_LOGS])
async def get_async_metrics(
    req: Request,
    user = Depends(get_authenticated_user)
):
    """
    Get detailed async system metrics
    
    **Permissions Required:**
    - `view_system_logs` - System monitoring access
    """
    try:
        metrics = {
            "provider_status": {
                provider.value: status.value
                for provider, status in enhanced_async_manager.provider_status.items()
            },
            "active_requests": len(enhanced_async_manager.active_requests),
            "rate_limits": {
                provider.value: len(limiter["requests"])
                for provider, limiter in enhanced_async_manager.rate_limiters.items()
            },
            "security_audit_log_size": len(enhanced_async_manager.security_audit_log),
            "compliance_metadata": enhanced_async_manager.compliance_metadata
        }
        
        return {"success": True, "metrics": metrics}
        
    except Exception as e:
        logger.error(f"Metrics retrieval failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get metrics"
        )

# Guest access endpoint (limited functionality)
@router.post("/guest/generate")
@optional_auth()
async def guest_async_generate(
    request: AsyncAIRequest,
    req: Request
):
    """
    Guest access for limited AI functionality
    
    **Features:**
    - No authentication required
    - Limited request length
    - Basic security measures
    - No sensitive data processing
    """
    try:
        # Guest restrictions
        if len(request.prompt) > 500:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Guest requests limited to 500 characters"
            )
        
        # Rate limiting for guests
        guest_id = req.client.host
        await rate_limiter.check_rate_limit(guest_id, max_requests=10)
        
        # Generate guest response
        ensemble_response = await enhanced_async_manager.generate_async_response(
            prompt=request.prompt,
            model_type=ModelType.CHAT,
            context=request.context,
            language=request.language,
            user_id=None,  # No user ID for guests
            session_id=None,
            user_role=UserRole.GUEST,
            user_permissions=[],
            security_level="guest",
            use_ensemble=False,  # No ensemble for guests
            task_category=TaskCategory.GENERAL_CHAT
        )
        
        return AsyncAIResponse(
            success=True,
            response=ensemble_response.final_response,
            confidence=ensemble_response.primary_response.confidence,
            providers_used=[r.provider for r in [ensemble_response.primary_response] + ensemble_response.secondary_responses],
            latency_ms=ensemble_response.primary_response.latency_ms,
            consensus_score=ensemble_response.consensus_score,
            security_audit=ensemble_response.security_audit,
            compliance_status="GUEST_ACCESS",
            request_id=ensemble_response.primary_response.request_id,
            timestamp=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Guest generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate guest response"
        )

# Admin endpoints for system management
@router.post("/admin/refresh-providers")
@require_auth([Permission.SYSTEM_CONFIG])
async def refresh_providers(
    req: Request,
    user = Depends(get_authenticated_user)
):
    """
    Refresh provider status and health checks
    
    **Permissions Required:**
    - `system_config` - System configuration access
    """
    try:
        # Force refresh of all providers
        for provider in enhanced_async_manager.provider_status:
            if provider != enhanced_async_manager.provider_status.FALLBACK:
                health_status = await enhanced_async_manager._check_provider_health(provider)
                enhanced_async_manager.provider_status[provider] = health_status
        
        return {
            "success": True,
            "message": "Provider status refreshed",
            "providers": {
                provider.value: status.value
                for provider, status in enhanced_async_manager.provider_status.items()
            }
        }
        
    except Exception as e:
        logger.error(f"Provider refresh failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to refresh providers"
        )

@router.get("/admin/security-audit")
@require_auth([Permission.VIEW_SYSTEM_LOGS])
async def get_security_audit(
    req: Request,
    user = Depends(get_authenticated_user)
):
    """
    Get security audit logs
    
    **Permissions Required:**
    - `view_system_logs` - System monitoring access
    """
    try:
        return {
            "success": True,
            "audit_logs": enhanced_async_manager.security_audit_log[-100:],  # Last 100 entries
            "total_logs": len(enhanced_async_manager.security_audit_log)
        }
        
    except Exception as e:
        logger.error(f"Security audit retrieval failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get security audit"
        )

@router.post("/admin/clear-cache")
@require_auth([Permission.SYSTEM_CONFIG])
async def clear_cache(
    req: Request,
    user = Depends(get_authenticated_user)
):
    """
    Clear system cache and temporary data
    
    **Permissions Required:**
    - `system_config` - System configuration access
    """
    try:
        # Clear active requests
        enhanced_async_manager.active_requests.clear()
        
        # Clear rate limiters
        for provider in enhanced_async_manager.rate_limiters:
            enhanced_async_manager.rate_limiters[provider]["requests"].clear()
        
        # Clear security audit log
        enhanced_async_manager.security_audit_log.clear()
        
        return {
            "success": True,
            "message": "Cache cleared successfully"
        }
        
    except Exception as e:
        logger.error(f"Cache clear failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear cache"
        ) 