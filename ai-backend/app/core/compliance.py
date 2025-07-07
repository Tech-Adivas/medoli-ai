"""
ComplianceMiddleware for request/response auditing
"""

from fastapi import Request, Response
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, Dict, Any
import time
import json
import logging
from .encryption import encrypt_data
from ..services.compliance_audit import compliance_service, AuditEvent, AuditAction, DataClassification, ComplianceFramework

logger = logging.getLogger(__name__)

class ComplianceMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, audit_sensitive_endpoints: bool = True):
        super().__init__(app)
        self.audit_sensitive_endpoints = audit_sensitive_endpoints
        self.sensitive_endpoints = {
            "/api/medical-ai/analyze-image",
            "/api/medical-ai/detect-symptoms", 
            "/api/medical-ai/nutrition-suggestions",
            "/api/medical-ai/analyze-blood-test",
            "/api/conversation/chat",
            "/api/users/profile",
            "/api/users/medical-history"
        }
        
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        user_id = await self._extract_user_id(request)
        ip_address = self._get_client_ip(request)
        user_agent = request.headers.get("user-agent", "")
        
        should_audit = self._should_audit_request(request)
        
        if should_audit:
            await self._log_request_audit(request, user_id, ip_address, user_agent)
        
        response = await call_next(request)
        
        processing_time = time.time() - start_time
        
        if should_audit:
            await self._log_response_audit(request, response, user_id, processing_time)
        
        response.headers["X-Processing-Time"] = str(processing_time)
        response.headers["X-Compliance-Audited"] = "true" if should_audit else "false"
        
        return response
    
    async def _extract_user_id(self, request: Request) -> str:
        try:
            auth_header = request.headers.get("authorization")
            if auth_header and auth_header.startswith("Bearer "):
                from ..core.security import verify_token
                token = auth_header.split(" ")[1]
                user_id = verify_token(token)
                return user_id if isinstance(user_id, str) else "anonymous"
            return "anonymous"
        except:
            return "anonymous"
    
    def _get_client_ip(self, request: Request) -> str:
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        return request.client.host if request.client else "unknown"
    
    def _should_audit_request(self, request: Request) -> bool:
        if not self.audit_sensitive_endpoints:
            return False
        
        path = request.url.path
        return any(sensitive in path for sensitive in self.sensitive_endpoints)
    
    async def _log_request_audit(self, request: Request, user_id: str, ip_address: str, user_agent: str):
        try:
            path = request.url.path
            method = request.method
            
            data_classification = self._classify_endpoint(path)
            compliance_frameworks = self._get_compliance_frameworks(path)
            
            audit_event = AuditEvent(
                user_id=user_id,
                action=AuditAction.READ if method == "GET" else AuditAction.CREATE,
                resource=f"{method} {path}",
                data_classification=data_classification,
                details={
                    "method": method,
                    "path": path,
                    "query_params": dict(request.query_params),
                    "headers": dict(request.headers),
                    "request_size": request.headers.get("content-length", "0")
                },
                ip_address=ip_address,
                user_agent=user_agent,
                compliance_frameworks=compliance_frameworks
            )
            
            await compliance_service.log_audit_event(audit_event)
            
        except Exception as e:
            logger.error(f"Request audit logging failed: {e}")
    
    async def _log_response_audit(self, request: Request, response: Response, user_id: str, processing_time: float):
        try:
            path = request.url.path
            method = request.method
            
            audit_event = AuditEvent(
                user_id=user_id,
                action=AuditAction.READ,
                resource=f"RESPONSE {method} {path}",
                data_classification=self._classify_endpoint(path),
                details={
                    "status_code": response.status_code,
                    "processing_time": processing_time,
                    "response_size": response.headers.get("content-length", "0"),
                    "success": 200 <= response.status_code < 300
                },
                ip_address="",
                user_agent="",
                compliance_frameworks=self._get_compliance_frameworks(path)
            )
            
            await compliance_service.log_audit_event(audit_event)
            
        except Exception as e:
            logger.error(f"Response audit logging failed: {e}")
    
    def _classify_endpoint(self, path: str) -> DataClassification:
        if any(medical in path for medical in ["/medical-ai/", "/analyze-", "/symptoms"]):
            return DataClassification.PHI
        elif "/users/" in path or "/profile" in path:
            return DataClassification.CONFIDENTIAL
        elif "/conversation/" in path:
            return DataClassification.CONFIDENTIAL
        else:
            return DataClassification.INTERNAL
    
    def _get_compliance_frameworks(self, path: str) -> list[ComplianceFramework]:
        frameworks = []
        
        if any(medical in path for medical in ["/medical-ai/", "/analyze-", "/symptoms"]):
            frameworks.extend([ComplianceFramework.HIPAA, ComplianceFramework.DPDP])
        
        if "/users/" in path or "/export" in path:
            frameworks.append(ComplianceFramework.GDPR)
        
        if not frameworks:
            frameworks.append(ComplianceFramework.SOC2)
        
        return frameworks

class DataClassificationMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        classification = self._classify_response(request.url.path, response)
        response.headers["X-Data-Classification"] = classification.value
        
        if classification in [DataClassification.PHI, DataClassification.RESTRICTED]:
            response.headers["X-Encryption-Required"] = "true"
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
            response.headers["Pragma"] = "no-cache"
        
        return response
    
    def _classify_response(self, path: str, response: Response) -> DataClassification:
        if any(medical in path for medical in ["/medical-ai/", "/analyze-", "/symptoms"]):
            return DataClassification.PHI
        elif "/users/" in path or "/profile" in path:
            return DataClassification.CONFIDENTIAL
        elif response.status_code >= 400:
            return DataClassification.INTERNAL
        else:
            return DataClassification.PUBLIC

class RateLimitingMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.request_counts: Dict[str, Dict[str, Any]] = {}
        
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        client_ip = self._get_client_ip(request)
        current_time = time.time()
        
        if not self._is_rate_limited(client_ip, current_time):
            response = await call_next(request)
            self._update_request_count(client_ip, current_time)
            return response
        else:
            from fastapi import HTTPException
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    def _get_client_ip(self, request: Request) -> str:
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        return request.client.host if request.client else "unknown"
    
    def _is_rate_limited(self, client_ip: str, current_time: float) -> bool:
        if client_ip not in self.request_counts:
            return False
        
        client_data = self.request_counts[client_ip]
        window_start = current_time - 60
        
        recent_requests = [
            req_time for req_time in client_data.get("requests", [])
            if req_time > window_start
        ]
        
        return len(recent_requests) >= self.requests_per_minute
    
    def _update_request_count(self, client_ip: str, current_time: float):
        if client_ip not in self.request_counts:
            self.request_counts[client_ip] = {"requests": []}
        
        self.request_counts[client_ip]["requests"].append(current_time)
        
        window_start = current_time - 60
        self.request_counts[client_ip]["requests"] = [
            req_time for req_time in self.request_counts[client_ip]["requests"]
            if req_time > window_start
        ]
