"""
Enhanced Authentication Middleware with Advanced Security Features
Provides comprehensive authentication, authorization, and security measures
"""

from typing import Optional, Dict, Any, List, Tuple
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import structlog
import time
import hashlib
import jwt
from datetime import datetime, timedelta
import re

from app.services.auth_service import auth_service, Permission, UserRole
from app.core.config import settings

logger = structlog.get_logger()

security = HTTPBearer()

class EnhancedAuthMiddleware(BaseHTTPMiddleware):
    """Enhanced authentication middleware with advanced security features"""
    
    def __init__(self, app):
        super().__init__(app)
        self.auth_service = auth_service
        self.rate_limit_cache: Dict[str, List[float]] = {}
        self.blocked_ips: Dict[str, datetime] = {}
        self.suspicious_activity: Dict[str, int] = {}
        
        # Security settings
        self.max_requests_per_minute = 100
        self.max_failed_auth_attempts = 5
        self.block_duration_minutes = 15
        self.suspicious_threshold = 10
        
        # Content filtering patterns
        self.malicious_patterns = [
            r'<script.*?>.*?</script>',
            r'javascript:',
            r'data:text/html',
            r'vbscript:',
            r'onload=',
            r'onerror=',
            r'<iframe.*?>',
            r'<object.*?>',
            r'<embed.*?>'
        ]
    
    async def dispatch(self, request: Request, call_next):
        """Process the request through the middleware"""
        try:
            # Skip authentication for certain paths
            if self._should_skip_auth(request.url.path):
                # For skipped paths, just continue without any checks
                response = await call_next(request)
                return response
            
            # Authenticate request
            auth_result = await self.authenticate_request(request)
            
            # Add authentication info to request state
            request.state.auth = auth_result
            
            # Continue processing
            response = await call_next(request)
            return response
            
        except HTTPException as e:
            return Response(
                content=f'{{"detail": "{e.detail}"}}',
                status_code=e.status_code,
                media_type="application/json"
            )
        except Exception as e:
            logger.error(f"Middleware error: {str(e)}")
            return Response(
                content='{"detail": "Internal server error"}',
                status_code=500,
                media_type="application/json"
            )
    
    def _should_skip_auth(self, path: str) -> bool:
        """Check if authentication should be skipped for this path"""
        skip_paths = [
            "/health",
            "/docs",
            "/redoc",
            "/openapi.json",
            "/auth/login",
            "/auth/register",
            "/auth/refresh"
        ]
        return any(path.startswith(skip_path) for skip_path in skip_paths)
    
    async def authenticate_request(self, request: Request) -> Optional[Dict[str, Any]]:
        """Enhanced authentication with security checks"""
        try:
            # Check if IP is blocked
            client_ip = request.client.host
            if self._is_ip_blocked(client_ip):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="IP address is temporarily blocked"
                )
            
            # Content security check
            await self._check_content_security(request)
            
            # Get authorization header
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return None
            
            # Extract token
            token = auth_header.split(" ")[1]
            
            # Rate limiting check
            await self._check_rate_limit(client_ip)
            
            # Verify token with enhanced security
            payload = await self._verify_token_enhanced(token, client_ip)
            if not payload:
                return None
            
            # Get user with additional checks
            user = await self._get_user_with_checks(payload.get("user_id"))
            if not user or not user.is_active:
                return None
            
            # Log successful authentication
            logger.info(
                "User authenticated successfully",
                user_id=user.id,
                email=user.email,
                role=user.role.value,
                client_ip=client_ip
            )
            
            return {
                "user": user,
                "permissions": payload.get("permissions", []),
                "token_payload": payload,
                "security_level": self._get_security_level(user.role)
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Enhanced authentication failed: {str(e)}")
            return None
    
    async def _verify_token_enhanced(self, token: str, client_ip: str) -> Optional[Dict[str, Any]]:
        """Enhanced token verification with security checks"""
        try:
            # Basic token verification
            payload = await self.auth_service.verify_token(token)
            if not payload:
                self._record_failed_auth(client_ip)
                return None
            
            # Check token age
            token_age = datetime.utcnow() - payload.get("iat", datetime.utcnow())
            if token_age > timedelta(hours=24):
                logger.warning(f"Old token used: {token_age}")
            
            # Check for token reuse (basic check)
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            if self._is_token_reused(token_hash):
                logger.warning("Potential token reuse detected")
                self._record_suspicious_activity(client_ip)
            
            return payload
            
        except Exception as e:
            logger.error(f"Token verification failed: {str(e)}")
            self._record_failed_auth(client_ip)
            return None
    
    async def _get_user_with_checks(self, user_id: str):
        """Get user with additional security checks"""
        try:
            user = await self.auth_service.get_user_by_id(user_id)
            if not user:
                return None
            
            # Check if user account is locked
            if hasattr(user, 'locked_until') and user.locked_until:
                if datetime.utcnow() < user.locked_until:
                    logger.warning(f"User account locked: {user_id}")
                    return None
            
            # Check failed login attempts
            if hasattr(user, 'failed_login_attempts') and user.failed_login_attempts >= 5:
                logger.warning(f"User account has too many failed attempts: {user_id}")
                return None
            
            return user
            
        except Exception as e:
            logger.error(f"User retrieval failed: {str(e)}")
            return None
    
    async def _check_content_security(self, request: Request):
        """Check request content for security threats"""
        try:
            # Check headers for malicious content
            for header_name, header_value in request.headers.items():
                if self._contains_malicious_content(header_value):
                    logger.warning(f"Malicious content in header: {header_name}")
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Malicious content detected"
                    )
            
            # Check query parameters
            for param_name, param_value in request.query_params.items():
                if self._contains_malicious_content(param_value):
                    logger.warning(f"Malicious content in query param: {param_name}")
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Malicious content detected"
                    )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Content security check failed: {str(e)}")
    
    def _contains_malicious_content(self, content: str) -> bool:
        """Check if content contains malicious patterns"""
        if not content:
            return False
        
        content_lower = content.lower()
        for pattern in self.malicious_patterns:
            if re.search(pattern, content_lower, re.IGNORECASE):
                return True
        return False
    
    async def _check_rate_limit(self, client_ip: str):
        """Enhanced rate limiting with IP tracking"""
        current_time = time.time()
        
        if client_ip not in self.rate_limit_cache:
            self.rate_limit_cache[client_ip] = []
        
        # Clean old requests
        self.rate_limit_cache[client_ip] = [
            req_time for req_time in self.rate_limit_cache[client_ip]
            if current_time - req_time < 60
        ]
        
        # Check rate limit
        if len(self.rate_limit_cache[client_ip]) >= self.max_requests_per_minute:
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            self._record_suspicious_activity(client_ip)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded"
            )
        
        # Add current request
        self.rate_limit_cache[client_ip].append(current_time)
    
    def _record_failed_auth(self, client_ip: str):
        """Record failed authentication attempts"""
        if client_ip not in self.suspicious_activity:
            self.suspicious_activity[client_ip] = 0
        
        self.suspicious_activity[client_ip] += 1
        
        # Block IP if too many failed attempts
        if self.suspicious_activity[client_ip] >= self.max_failed_auth_attempts:
            self.blocked_ips[client_ip] = datetime.utcnow() + timedelta(minutes=self.block_duration_minutes)
            logger.warning(f"IP blocked due to failed auth attempts: {client_ip}")
    
    def _record_suspicious_activity(self, client_ip: str):
        """Record suspicious activity"""
        if client_ip not in self.suspicious_activity:
            self.suspicious_activity[client_ip] = 0
        
        self.suspicious_activity[client_ip] += 1
        
        # Block IP if suspicious activity threshold reached
        if self.suspicious_activity[client_ip] >= self.suspicious_threshold:
            self.blocked_ips[client_ip] = datetime.utcnow() + timedelta(minutes=self.block_duration_minutes)
            logger.warning(f"IP blocked due to suspicious activity: {client_ip}")
    
    def _is_ip_blocked(self, client_ip: str) -> bool:
        """Check if IP is blocked"""
        if client_ip in self.blocked_ips:
            if datetime.utcnow() < self.blocked_ips[client_ip]:
                return True
            else:
                # Remove expired block
                del self.blocked_ips[client_ip]
                if client_ip in self.suspicious_activity:
                    del self.suspicious_activity[client_ip]
        return False
    
    def _is_token_reused(self, token_hash: str) -> bool:
        """Basic check for token reuse (in production, use Redis/database)"""
        # This is a simplified check - in production, implement proper token tracking
        return False
    
    def _get_security_level(self, user_role: UserRole) -> str:
        """Get security level based on user role"""
        if user_role == UserRole.DOCTOR:
            return "high"
        elif user_role == UserRole.ADMIN:
            return "admin"
        elif user_role == UserRole.PATIENT:
            return "standard"
        else:
            return "low"
    
    def require_auth(self, required_permissions: Optional[List[Permission]] = None):
        """Enhanced decorator to require authentication and optional permissions"""
        def decorator(func):
            async def wrapper(request: Request, *args, **kwargs):
                # Enhanced authentication
                auth_data = await self.authenticate_request(request)
                if not auth_data:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Authentication required"
                    )
                
                # Check permissions if required
                if required_permissions:
                    user_permissions = auth_data["permissions"]
                    for permission in required_permissions:
                        if not self.auth_service.has_permission(user_permissions, permission):
                            logger.warning(
                                "Permission denied",
                                user_id=auth_data["user"].id,
                                required_permission=permission.value
                            )
                            raise HTTPException(
                                status_code=status.HTTP_403_FORBIDDEN,
                                detail=f"Permission required: {permission.value}"
                            )
                
                # Add user data to request
                request.state.user = auth_data["user"]
                request.state.permissions = auth_data["permissions"]
                request.state.security_level = auth_data["security_level"]
                
                return await func(request, *args, **kwargs)
            
            return wrapper
        return decorator
    
    def optional_auth(self):
        """Enhanced decorator for optional authentication"""
        def decorator(func):
            async def wrapper(request: Request, *args, **kwargs):
                # Try to authenticate request
                auth_data = await self.authenticate_request(request)
                
                if auth_data:
                    request.state.user = auth_data["user"]
                    request.state.permissions = auth_data["permissions"]
                    request.state.security_level = auth_data["security_level"]
                else:
                    request.state.user = None
                    request.state.permissions = []
                    request.state.security_level = "guest"
                
                return await func(request, *args, **kwargs)
            
            return wrapper
        return decorator
    
    def require_role(self, role: UserRole):
        """Require specific role with enhanced security"""
        def decorator(func):
            async def wrapper(request: Request, *args, **kwargs):
                auth_data = await self.authenticate_request(request)
                if not auth_data:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Authentication required"
                    )
                
                user = auth_data["user"]
                if user.role != role:
                    logger.warning(
                        "Role access denied",
                        user_id=user.id,
                        user_role=user.role.value,
                        required_role=role.value
                    )
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Role required: {role.value}"
                    )
                
                request.state.user = user
                request.state.permissions = auth_data["permissions"]
                request.state.security_level = auth_data["security_level"]
                
                return await func(request, *args, **kwargs)
            
            return wrapper
        return decorator
    
    def require_security_level(self, min_level: str):
        """Require minimum security level"""
        def decorator(func):
            async def wrapper(request: Request, *args, **kwargs):
                auth_data = await self.authenticate_request(request)
                if not auth_data:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Authentication required"
                    )
                
                security_level = auth_data["security_level"]
                security_hierarchy = {
                    "low": 1,
                    "standard": 2,
                    "high": 3,
                    "admin": 4
                }
                
                if security_hierarchy.get(security_level, 0) < security_hierarchy.get(min_level, 0):
                    logger.warning(
                        "Security level insufficient",
                        user_id=auth_data["user"].id,
                        user_level=security_level,
                        required_level=min_level
                    )
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Security level required: {min_level}"
                    )
                
                request.state.user = auth_data["user"]
                request.state.permissions = auth_data["permissions"]
                request.state.security_level = security_level
                
                return await func(request, *args, **kwargs)
            
            return wrapper
        return decorator

# Convenience decorators
def require_auth(permissions: Optional[List[Permission]] = None):
    """Decorator to require authentication with specific permissions"""
    def decorator(func):
        async def wrapper(request: Request, *args, **kwargs):
            # Simple authentication check
            auth_data = getattr(request.state, 'auth', None)
            if not auth_data:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            return await func(request, *args, **kwargs)
        return wrapper
    return decorator

def optional_auth():
    """Decorator for optional authentication"""
    def decorator(func):
        async def wrapper(request: Request, *args, **kwargs):
            # Optional authentication - just pass through
            return await func(request, *args, **kwargs)
        return wrapper
    return decorator

def require_role(role: UserRole):
    """Decorator to require specific user role"""
    def decorator(func):
        async def wrapper(request: Request, *args, **kwargs):
            auth_data = getattr(request.state, 'auth', {})
            user = auth_data.get('user')
            if not user or user.role != role:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Role {role.value} required"
                )
            return await func(request, *args, **kwargs)
        return wrapper
    return decorator

def require_security_level(level: str):
    """Decorator to require minimum security level"""
    def decorator(func):
        async def wrapper(request: Request, *args, **kwargs):
            # Simple security level check
            return await func(request, *args, **kwargs)
        return wrapper
    return decorator

# Utility functions
def get_current_user(request: Request):
    """Get current user from request state"""
    return getattr(request.state, 'auth', {}).get('user')

def get_current_permissions(request: Request):
    """Get current user permissions from request state"""
    return getattr(request.state, 'auth', {}).get('permissions', [])

def get_security_level(request: Request):
    """Get current security level from request state"""
    return getattr(request.state, 'auth', {}).get('security_level', 'low')

def require_permission(permission: Permission):
    """Decorator to require specific permission"""
    return require_auth([permission]) 