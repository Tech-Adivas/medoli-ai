"""
Role-Based Access Control Service
Manages user roles and permissions for HIPAA compliance
"""

from enum import Enum
from typing import Dict, List, Set, Optional, Any
from datetime import datetime
import structlog

logger = structlog.get_logger()

class UserRole(Enum):
    """User roles for RBAC"""
    PATIENT = "patient"
    DOCTOR = "doctor"
    NURSE = "nurse"
    ADMIN = "admin"
    COMPLIANCE_OFFICER = "compliance_officer"
    DATA_ANALYST = "data_analyst"
    SYSTEM_ADMIN = "system_admin"

class Permission(Enum):
    """System permissions"""
    # Patient permissions
    READ_OWN_RECORDS = "read_own_records"
    UPDATE_OWN_PROFILE = "update_own_profile"
    CREATE_OWN_APPOINTMENTS = "create_own_appointments"
    
    # Medical staff permissions
    READ_PATIENT_RECORDS = "read_patient_records"
    WRITE_DIAGNOSIS = "write_diagnosis"
    PRESCRIBE_MEDICATION = "prescribe_medication"
    ORDER_LAB_TESTS = "order_lab_tests"
    VIEW_LAB_RESULTS = "view_lab_results"
    
    # Administrative permissions
    MANAGE_USERS = "manage_users"
    MANAGE_ROLES = "manage_roles"
    VIEW_SYSTEM_LOGS = "view_system_logs"
    EXPORT_DATA = "export_data"
    
    # Compliance permissions
    VIEW_AUDIT_LOGS = "view_audit_logs"
    MANAGE_COMPLIANCE = "manage_compliance"
    ACCESS_ENCRYPTION_KEYS = "access_encryption_keys"
    VIEW_SECURITY_REPORTS = "view_security_reports"
    
    # System permissions
    READ_ALL = "read_all"
    WRITE_ALL = "write_all"
    DELETE_ALL = "delete_all"
    SYSTEM_CONFIGURATION = "system_configuration"

class RBACService:
    """Role-Based Access Control service"""
    
    def __init__(self):
        # Role-permission mappings
        self.role_permissions = {
            UserRole.PATIENT: {
                Permission.READ_OWN_RECORDS,
                Permission.UPDATE_OWN_PROFILE,
                Permission.CREATE_OWN_APPOINTMENTS
            },
            UserRole.DOCTOR: {
                Permission.READ_PATIENT_RECORDS,
                Permission.WRITE_DIAGNOSIS,
                Permission.PRESCRIBE_MEDICATION,
                Permission.ORDER_LAB_TESTS,
                Permission.VIEW_LAB_RESULTS,
                Permission.READ_OWN_RECORDS,
                Permission.UPDATE_OWN_PROFILE
            },
            UserRole.NURSE: {
                Permission.READ_PATIENT_RECORDS,
                Permission.VIEW_LAB_RESULTS,
                Permission.READ_OWN_RECORDS,
                Permission.UPDATE_OWN_PROFILE
            },
            UserRole.ADMIN: {
                Permission.MANAGE_USERS,
                Permission.MANAGE_ROLES,
                Permission.VIEW_SYSTEM_LOGS,
                Permission.EXPORT_DATA,
                Permission.READ_ALL,
                Permission.WRITE_ALL
            },
            UserRole.COMPLIANCE_OFFICER: {
                Permission.VIEW_AUDIT_LOGS,
                Permission.MANAGE_COMPLIANCE,
                Permission.VIEW_SECURITY_REPORTS,
                Permission.EXPORT_DATA,
                Permission.READ_ALL
            },
            UserRole.DATA_ANALYST: {
                Permission.READ_ALL,
                Permission.EXPORT_DATA,
                Permission.VIEW_SYSTEM_LOGS
            },
            UserRole.SYSTEM_ADMIN: {
                Permission.READ_ALL,
                Permission.WRITE_ALL,
                Permission.DELETE_ALL,
                Permission.SYSTEM_CONFIGURATION,
                Permission.ACCESS_ENCRYPTION_KEYS,
                Permission.MANAGE_USERS,
                Permission.MANAGE_ROLES
            }
        }
        
        # User role assignments (in production, store in database)
        self.user_roles: Dict[str, Set[UserRole]] = {}
        
        # Session management
        self.user_sessions: Dict[str, Dict[str, Any]] = {}
    
    def assign_role(self, user_id: str, role: UserRole) -> bool:
        """Assign a role to a user"""
        try:
            if user_id not in self.user_roles:
                self.user_roles[user_id] = set()
            
            self.user_roles[user_id].add(role)
            
            logger.info("Role assigned", user_id=user_id, role=role.value)
            return True
            
        except Exception as e:
            logger.error("Failed to assign role", user_id=user_id, role=role.value, error=str(e))
            return False
    
    def remove_role(self, user_id: str, role: UserRole) -> bool:
        """Remove a role from a user"""
        try:
            if user_id in self.user_roles and role in self.user_roles[user_id]:
                self.user_roles[user_id].remove(role)
                
                # Remove user if no roles left
                if not self.user_roles[user_id]:
                    del self.user_roles[user_id]
                
                logger.info("Role removed", user_id=user_id, role=role.value)
                return True
            
            logger.warning("Role not found for user", user_id=user_id, role=role.value)
            return False
            
        except Exception as e:
            logger.error("Failed to remove role", user_id=user_id, role=role.value, error=str(e))
            return False
    
    def get_user_roles(self, user_id: str) -> Set[UserRole]:
        """Get all roles for a user"""
        return self.user_roles.get(user_id, set())
    
    def has_permission(self, user_id: str, permission: Permission) -> bool:
        """Check if user has a specific permission"""
        try:
            user_roles = self.get_user_roles(user_id)
            
            for role in user_roles:
                if permission in self.role_permissions.get(role, set()):
                    return True
            
            logger.warning("Permission denied", user_id=user_id, permission=permission.value)
            return False
            
        except Exception as e:
            logger.error("Permission check failed", user_id=user_id, permission=permission.value, error=str(e))
            return False
    
    def check_permission(self, user_id: str, permission: Permission, resource_id: Optional[str] = None) -> bool:
        """Check permission with resource context"""
        try:
            # Basic permission check
            if not self.has_permission(user_id, permission):
                return False
            
            # Resource-specific checks
            if resource_id and permission == Permission.READ_OWN_RECORDS:
                # Check if user is accessing their own records
                return self._is_own_resource(user_id, resource_id)
            
            return True
            
        except Exception as e:
            logger.error("Permission check failed", user_id=user_id, permission=permission.value, error=str(e))
            return False
    
    def _is_own_resource(self, user_id: str, resource_id: str) -> bool:
        """Check if resource belongs to user"""
        # In production, implement proper resource ownership check
        return user_id == resource_id or resource_id.startswith(user_id)
    
    def create_session(self, user_id: str, session_data: Dict[str, Any]) -> str:
        """Create a user session"""
        try:
            session_id = f"session_{user_id}_{datetime.utcnow().timestamp()}"
            
            self.user_sessions[session_id] = {
                "user_id": user_id,
                "created_at": datetime.utcnow(),
                "last_activity": datetime.utcnow(),
                "roles": list(self.get_user_roles(user_id)),
                **session_data
            }
            
            logger.info("Session created", user_id=user_id, session_id=session_id)
            return session_id
            
        except Exception as e:
            logger.error("Failed to create session", user_id=user_id, error=str(e))
            raise
    
    def validate_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Validate a user session"""
        try:
            if session_id in self.user_sessions:
                session = self.user_sessions[session_id]
                
                # Check session timeout (30 minutes)
                timeout = timedelta(minutes=30)
                if datetime.utcnow() - session["last_activity"] > timeout:
                    del self.user_sessions[session_id]
                    logger.warning("Session expired", session_id=session_id)
                    return None
                
                # Update last activity
                session["last_activity"] = datetime.utcnow()
                
                return session
            
            return None
            
        except Exception as e:
            logger.error("Session validation failed", session_id=session_id, error=str(e))
            return None
    
    def end_session(self, session_id: str) -> bool:
        """End a user session"""
        try:
            if session_id in self.user_sessions:
                del self.user_sessions[session_id]
                logger.info("Session ended", session_id=session_id)
                return True
            
            return False
            
        except Exception as e:
            logger.error("Failed to end session", session_id=session_id, error=str(e))
            return False
    
    def get_user_permissions(self, user_id: str) -> Set[Permission]:
        """Get all permissions for a user"""
        try:
            user_roles = self.get_user_roles(user_id)
            permissions = set()
            
            for role in user_roles:
                permissions.update(self.role_permissions.get(role, set()))
            
            return permissions
            
        except Exception as e:
            logger.error("Failed to get user permissions", user_id=user_id, error=str(e))
            return set()
    
    def audit_permission_check(self, user_id: str, permission: Permission, granted: bool, resource_id: Optional[str] = None):
        """Audit permission checks for compliance"""
        try:
            audit_entry = {
                "timestamp": datetime.utcnow(),
                "user_id": user_id,
                "permission": permission.value,
                "granted": granted,
                "resource_id": resource_id,
                "user_roles": [role.value for role in self.get_user_roles(user_id)]
            }
            
            logger.info("Permission audit", **audit_entry)
            
        except Exception as e:
            logger.error("Failed to audit permission check", error=str(e)) 