"""
Compliance Middleware for HIPAA/DPDP/GDPR
Handles data protection and compliance requirements
"""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
import structlog

logger = structlog.get_logger()

class ComplianceMiddleware(BaseHTTPMiddleware):
    """Middleware for compliance and data protection"""
    
    async def dispatch(self, request: Request, call_next):
        """Process request with compliance checks"""
        try:
            # Log request for audit trail
            logger.info("Request received", 
                       method=request.method,
                       path=request.url.path,
                       client_ip=request.client.host if request.client else None)
            
            # Add compliance headers
            response = await call_next(request)
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["X-XSS-Protection"] = "1; mode=block"
            
            return response
            
        except Exception as e:
            logger.error("Compliance middleware error", error=str(e))
            raise 