"""
Authentication Middleware
Handles authentication and authorization for API endpoints
"""

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional, List
import logging

from app.services.auth_service import auth_service
from app.models.user import User
from app.services.enhanced_rbac_service import AdvancedUserRole, AdvancedPermission, enhanced_rbac_service

logger = logging.getLogger(__name__)

# Security scheme
security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> User:
    """Get current authenticated user"""
    token = credentials.credentials
    user = await auth_service.get_current_user(token)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    return user

async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current active user"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user

async def require_auth(
    current_user: User = Depends(get_current_user)
) -> User:
    """Require authentication for endpoint"""
    return current_user

async def optional_auth(
    request: Request
) -> Optional[User]:
    """Optional authentication for endpoint"""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    
    token = auth_header.split(" ")[1]
    return await auth_service.get_current_user(token)

async def require_role(required_role: str):
    """Require specific role for endpoint"""
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role != required_role:
                    raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role {required_role} required"
            )
        return current_user
    return role_checker

async def require_roles(required_roles: List[str]):
    """Require one of the specified roles for endpoint"""
    async def roles_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in required_roles:
                            raise HTTPException(
                                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"One of roles {required_roles} required"
            )
        return current_user
    return roles_checker

async def require_permission(permission: AdvancedPermission):
    """Require specific permission for endpoint"""
    async def permission_checker(current_user: User = Depends(get_current_user)) -> User:
        if not enhanced_rbac_service.has_permission(str(current_user.id), permission):
                raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission {permission.value} required"
            )
        return current_user
    return permission_checker

async def require_permissions(permissions: List[AdvancedPermission]):
    """Require all specified permissions for endpoint"""
    async def permissions_checker(current_user: User = Depends(get_current_user)) -> User:
        for permission in permissions:
            if not enhanced_rbac_service.has_permission(str(current_user.id), permission):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission {permission.value} required"
                )
        return current_user
    return permissions_checker

async def require_any_permission(permissions: List[AdvancedPermission]):
    """Require any of the specified permissions for endpoint"""
    async def any_permission_checker(current_user: User = Depends(get_current_user)) -> User:
        for permission in permissions:
            if enhanced_rbac_service.has_permission(str(current_user.id), permission):
                return current_user
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"One of permissions {[p.value for p in permissions]} required"
        )
    return any_permission_checker

async def get_authenticated_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get authenticated user with additional context"""
    return current_user

# Role-specific dependencies
async def require_doctor(current_user: User = Depends(get_current_user)) -> User:
    """Require doctor role"""
    if current_user.role not in ["doctor", "cardiologist", "neurologist", "surgeon", "emergency_physician"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Doctor role required"
        )
    return current_user

async def require_nurse(current_user: User = Depends(get_current_user)) -> User:
    """Require nurse role"""
    if current_user.role != "nurse":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Nurse role required"
        )
    return current_user

async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require admin role"""
    if current_user.role not in ["admin", "system_admin", "hospital_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin role required"
        )
    return current_user

async def require_patient(current_user: User = Depends(get_current_user)) -> User:
    """Require patient role"""
    if current_user.role != "patient":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Patient role required"
        )
    return current_user

# Permission-specific dependencies
async def require_read_patient_records(current_user: User = Depends(get_current_user)) -> User:
    """Require permission to read patient records"""
    if not enhanced_rbac_service.has_permission(str(current_user.id), AdvancedPermission.READ_PATIENT_RECORDS):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission to read patient records required"
        )
    return current_user

async def require_write_patient_notes(current_user: User = Depends(get_current_user)) -> User:
    """Require permission to write patient notes"""
    if not enhanced_rbac_service.has_permission(str(current_user.id), AdvancedPermission.WRITE_PATIENT_NOTES):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission to write patient notes required"
        )
    return current_user

async def require_prescribe_medication(current_user: User = Depends(get_current_user)) -> User:
    """Require permission to prescribe medication"""
    if not enhanced_rbac_service.has_permission(str(current_user.id), AdvancedPermission.PRESCRIBE_MEDICATION):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission to prescribe medication required"
        )
    return current_user

# Global auth middleware instance
auth_middleware = {
    "get_current_user": get_current_user,
    "get_current_active_user": get_current_active_user,
    "require_auth": require_auth,
    "optional_auth": optional_auth,
    "require_role": require_role,
    "require_roles": require_roles,
    "require_permission": require_permission,
    "require_permissions": require_permissions,
    "require_any_permission": require_any_permission,
    "get_authenticated_user": get_authenticated_user,
    "require_doctor": require_doctor,
    "require_nurse": require_nurse,
    "require_admin": require_admin,
    "require_patient": require_patient,
    "require_read_patient_records": require_read_patient_records,
    "require_write_patient_notes": require_write_patient_notes,
    "require_prescribe_medication": require_prescribe_medication
} 