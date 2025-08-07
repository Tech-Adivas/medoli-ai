"""
Enhanced Role-Based Access Control (RBAC) Service
Extended with autonomous agents permissions
"""

from typing import Dict, List, Optional, Set, Any
from enum import Enum
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
import jwt
from passlib.context import CryptContext

logger = logging.getLogger(__name__)

class AdvancedUserRole(Enum):
    """Advanced user roles with autonomous agents support"""
    SYSTEM_ADMIN = "system_admin"
    CLINICAL_ADMIN = "clinical_admin"
    ADMIN = "admin"  # Added for backward compatibility
    DOCTOR = "doctor"  # Added for backward compatibility
    PHYSICIAN = "physician"
    CARDIOLOGIST = "cardiologist"  # Added for specialty roles
    NEUROLOGIST = "neurologist"  # Added for specialty roles
    SURGEON = "surgeon"  # Added for specialty roles
    EMERGENCY_PHYSICIAN = "emergency_physician"  # Added for specialty roles
    NURSE = "nurse"
    PHARMACIST = "pharmacist"
    MEDICAL_STUDENT = "medical_student"
    RESEARCHER = "researcher"
    IT_ADMIN = "it_admin"
    AUTONOMOUS_AGENT = "autonomous_agent"  # New role for autonomous agents
    AUTONOMOUS_SUPERVISOR = "autonomous_supervisor"  # New role for supervising autonomous agents

class AdvancedPermission(Enum):
    """Advanced permissions including autonomous agents"""
    # Existing permissions
    READ_PATIENT_DATA = "read_patient_data"
    WRITE_PATIENT_DATA = "write_patient_data"
    DELETE_PATIENT_DATA = "delete_patient_data"
    READ_CLINICAL_DOCS = "read_clinical_docs"
    WRITE_CLINICAL_DOCS = "write_clinical_docs"
    DELETE_CLINICAL_DOCS = "delete_clinical_docs"
    READ_LAB_RESULTS = "read_lab_results"
    WRITE_LAB_RESULTS = "write_lab_results"
    READ_MEDICATIONS = "read_medications"
    WRITE_MEDICATIONS = "write_medications"
    READ_IMAGING = "read_imaging"
    WRITE_IMAGING = "write_imaging"
    READ_VITAL_SIGNS = "read_vital_signs"
    WRITE_VITAL_SIGNS = "write_vital_signs"
    READ_ALLERGIES = "read_allergies"
    WRITE_ALLERGIES = "write_allergies"
    READ_PROBLEMS = "read_problems"
    WRITE_PROBLEMS = "write_problems"
    READ_PROCEDURES = "read_procedures"
    WRITE_PROCEDURES = "write_procedures"
    READ_ENCOUNTERS = "read_encounters"
    WRITE_ENCOUNTERS = "write_encounters"
    READ_APPOINTMENTS = "read_appointments"
    WRITE_APPOINTMENTS = "write_appointments"
    READ_BILLING = "read_billing"
    WRITE_BILLING = "write_billing"
    READ_REPORTS = "read_reports"
    WRITE_REPORTS = "write_reports"
    READ_AUDIT_LOGS = "read_audit_logs"
    WRITE_AUDIT_LOGS = "write_audit_logs"
    READ_SYSTEM_CONFIG = "read_system_config"
    WRITE_SYSTEM_CONFIG = "write_system_config"
    READ_USER_MANAGEMENT = "read_user_management"
    WRITE_USER_MANAGEMENT = "write_user_management"
    READ_ROLE_MANAGEMENT = "read_role_management"
    WRITE_ROLE_MANAGEMENT = "write_role_management"
    READ_PERMISSION_MANAGEMENT = "read_permission_management"
    WRITE_PERMISSION_MANAGEMENT = "write_permission_management"
    READ_BACKUP_RESTORE = "read_backup_restore"
    WRITE_BACKUP_RESTORE = "write_backup_restore"
    READ_SYSTEM_MONITORING = "read_system_monitoring"
    WRITE_SYSTEM_MONITORING = "write_system_monitoring"
    READ_PERFORMANCE_ANALYTICS = "read_performance_analytics"
    WRITE_PERFORMANCE_ANALYTICS = "write_performance_analytics"
    READ_SECURITY_AUDIT = "read_security_audit"
    WRITE_SECURITY_AUDIT = "write_security_audit"
    READ_COMPLIANCE_REPORTS = "read_compliance_reports"
    WRITE_COMPLIANCE_REPORTS = "write_compliance_reports"
    READ_DATA_INTEGRITY = "read_data_integrity"
    WRITE_DATA_INTEGRITY = "write_data_integrity"
    READ_API_MANAGEMENT = "read_api_management"
    WRITE_API_MANAGEMENT = "write_api_management"
    READ_WORKFLOW_MANAGEMENT = "read_workflow_management"
    WRITE_WORKFLOW_MANAGEMENT = "write_workflow_management"
    READ_NOTIFICATION_MANAGEMENT = "read_notification_management"
    WRITE_NOTIFICATION_MANAGEMENT = "write_notification_management"
    READ_INTEGRATION_MANAGEMENT = "read_integration_management"
    WRITE_INTEGRATION_MANAGEMENT = "write_integration_management"
    READ_AI_MODEL_MANAGEMENT = "read_ai_model_management"
    WRITE_AI_MODEL_MANAGEMENT = "write_ai_model_management"
    READ_PROVIDER_MANAGEMENT = "read_provider_management"
    WRITE_PROVIDER_MANAGEMENT = "write_provider_management"
    READ_CACHE_MANAGEMENT = "read_cache_management"
    WRITE_CACHE_MANAGEMENT = "write_cache_management"
    READ_ERROR_RECOVERY = "read_error_recovery"
    WRITE_ERROR_RECOVERY = "write_error_recovery"
    READ_STREAMING_ANALYSIS = "read_streaming_analysis"
    WRITE_STREAMING_ANALYSIS = "write_streaming_analysis"
    READ_ALERT_MANAGEMENT = "read_alert_management"
    WRITE_ALERT_MANAGEMENT = "write_alert_management"
    READ_SCALING_MANAGEMENT = "read_scaling_management"
    WRITE_SCALING_MANAGEMENT = "write_scaling_management"
    
    # New autonomous agents permissions
    AUTONOMOUS_AGENTS = "autonomous_agents"
    AUTONOMOUS_DOCUMENTATION = "autonomous_documentation"
    AUTONOMOUS_WORKFLOW = "autonomous_workflow"
    AUTONOMOUS_QUALITY_ASSURANCE = "autonomous_quality_assurance"
    AUTONOMOUS_VOICE_PROCESSING = "autonomous_voice_processing"
    AUTONOMOUS_COMPLIANCE = "autonomous_compliance"
    AUTONOMOUS_DECISION_SUPPORT = "autonomous_decision_support"
    AUTONOMOUS_PATIENT_CONTEXT = "autonomous_patient_context"
    AUTONOMOUS_ORCHESTRATION = "autonomous_orchestration"
    AUTONOMOUS_CONFIGURATION = "autonomous_configuration"
    AUTONOMOUS_MONITORING = "autonomous_monitoring"
    AUTONOMOUS_ESCALATION = "autonomous_escalation"
    AUTONOMOUS_APPROVAL = "autonomous_approval"
    AUTONOMOUS_TESTING = "autonomous_testing"
    AUTONOMOUS_BATCH_PROCESSING = "autonomous_batch_processing"
    AUTONOMOUS_PERFORMANCE_ANALYTICS = "autonomous_performance_analytics"
    AUTONOMOUS_SYSTEM_ADMIN = "autonomous_system_admin"

@dataclass
class User:
    """Enhanced user model with autonomous agents support"""
    id: str
    username: str
    email: str
    role: AdvancedUserRole
    permissions: Set[AdvancedPermission]
    department: Optional[str] = None
    specialty: Optional[str] = None
    license_number: Optional[str] = None
    is_active: bool = True
    created_at: datetime = None
    last_login: Optional[datetime] = None
    autonomous_agent_id: Optional[str] = None  # For autonomous agent users
    autonomous_supervisor_id: Optional[str] = None  # For supervised autonomous agents

class EnhancedRBACService:
    """Enhanced RBAC service with autonomous agents support"""
    
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.role_permissions = self._initialize_role_permissions()
        self.users: Dict[str, User] = {}
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.autonomous_agents: Dict[str, Dict[str, Any]] = {}
        
    def _initialize_role_permissions(self) -> Dict[AdvancedUserRole, Set[AdvancedPermission]]:
        """Initialize role-based permissions including autonomous agents"""
        return {
            AdvancedUserRole.SYSTEM_ADMIN: {
                # All existing permissions
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.DELETE_PATIENT_DATA, AdvancedPermission.READ_CLINICAL_DOCS,
                AdvancedPermission.WRITE_CLINICAL_DOCS, AdvancedPermission.DELETE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.WRITE_LAB_RESULTS,
                AdvancedPermission.READ_MEDICATIONS, AdvancedPermission.WRITE_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.WRITE_IMAGING,
                AdvancedPermission.READ_VITAL_SIGNS, AdvancedPermission.WRITE_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.WRITE_ALLERGIES,
                AdvancedPermission.READ_PROBLEMS, AdvancedPermission.WRITE_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.WRITE_PROCEDURES,
                AdvancedPermission.READ_ENCOUNTERS, AdvancedPermission.WRITE_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.WRITE_APPOINTMENTS,
                AdvancedPermission.READ_BILLING, AdvancedPermission.WRITE_BILLING,
                AdvancedPermission.READ_REPORTS, AdvancedPermission.WRITE_REPORTS,
                AdvancedPermission.READ_AUDIT_LOGS, AdvancedPermission.WRITE_AUDIT_LOGS,
                AdvancedPermission.READ_SYSTEM_CONFIG, AdvancedPermission.WRITE_SYSTEM_CONFIG,
                AdvancedPermission.READ_USER_MANAGEMENT, AdvancedPermission.WRITE_USER_MANAGEMENT,
                AdvancedPermission.READ_ROLE_MANAGEMENT, AdvancedPermission.WRITE_ROLE_MANAGEMENT,
                AdvancedPermission.READ_PERMISSION_MANAGEMENT, AdvancedPermission.WRITE_PERMISSION_MANAGEMENT,
                AdvancedPermission.READ_BACKUP_RESTORE, AdvancedPermission.WRITE_BACKUP_RESTORE,
                AdvancedPermission.READ_SYSTEM_MONITORING, AdvancedPermission.WRITE_SYSTEM_MONITORING,
                AdvancedPermission.READ_PERFORMANCE_ANALYTICS, AdvancedPermission.WRITE_PERFORMANCE_ANALYTICS,
                AdvancedPermission.READ_SECURITY_AUDIT, AdvancedPermission.WRITE_SECURITY_AUDIT,
                AdvancedPermission.READ_COMPLIANCE_REPORTS, AdvancedPermission.WRITE_COMPLIANCE_REPORTS,
                AdvancedPermission.READ_DATA_INTEGRITY, AdvancedPermission.WRITE_DATA_INTEGRITY,
                AdvancedPermission.READ_API_MANAGEMENT, AdvancedPermission.WRITE_API_MANAGEMENT,
                AdvancedPermission.READ_WORKFLOW_MANAGEMENT, AdvancedPermission.WRITE_WORKFLOW_MANAGEMENT,
                AdvancedPermission.READ_NOTIFICATION_MANAGEMENT, AdvancedPermission.WRITE_NOTIFICATION_MANAGEMENT,
                AdvancedPermission.READ_INTEGRATION_MANAGEMENT, AdvancedPermission.WRITE_INTEGRATION_MANAGEMENT,
                AdvancedPermission.READ_AI_MODEL_MANAGEMENT, AdvancedPermission.WRITE_AI_MODEL_MANAGEMENT,
                AdvancedPermission.READ_PROVIDER_MANAGEMENT, AdvancedPermission.WRITE_PROVIDER_MANAGEMENT,
                AdvancedPermission.READ_CACHE_MANAGEMENT, AdvancedPermission.WRITE_CACHE_MANAGEMENT,
                AdvancedPermission.READ_ERROR_RECOVERY, AdvancedPermission.WRITE_ERROR_RECOVERY,
                AdvancedPermission.READ_STREAMING_ANALYSIS, AdvancedPermission.WRITE_STREAMING_ANALYSIS,
                AdvancedPermission.READ_ALERT_MANAGEMENT, AdvancedPermission.WRITE_ALERT_MANAGEMENT,
                AdvancedPermission.READ_SCALING_MANAGEMENT, AdvancedPermission.WRITE_SCALING_MANAGEMENT,
                
                # All autonomous agents permissions
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_WORKFLOW, AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE,
                AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING, AdvancedPermission.AUTONOMOUS_COMPLIANCE,
                AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT, AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT,
                AdvancedPermission.AUTONOMOUS_ORCHESTRATION, AdvancedPermission.AUTONOMOUS_CONFIGURATION,
                AdvancedPermission.AUTONOMOUS_MONITORING, AdvancedPermission.AUTONOMOUS_ESCALATION,
                AdvancedPermission.AUTONOMOUS_APPROVAL, AdvancedPermission.AUTONOMOUS_TESTING,
                AdvancedPermission.AUTONOMOUS_BATCH_PROCESSING, AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS,
                AdvancedPermission.AUTONOMOUS_SYSTEM_ADMIN
            },
            
            AdvancedUserRole.CLINICAL_ADMIN: {
                # Clinical permissions
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.WRITE_LAB_RESULTS,
                AdvancedPermission.READ_MEDICATIONS, AdvancedPermission.WRITE_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.WRITE_IMAGING,
                AdvancedPermission.READ_VITAL_SIGNS, AdvancedPermission.WRITE_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.WRITE_ALLERGIES,
                AdvancedPermission.READ_PROBLEMS, AdvancedPermission.WRITE_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.WRITE_PROCEDURES,
                AdvancedPermission.READ_ENCOUNTERS, AdvancedPermission.WRITE_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.WRITE_APPOINTMENTS,
                AdvancedPermission.READ_REPORTS, AdvancedPermission.WRITE_REPORTS,
                AdvancedPermission.READ_AUDIT_LOGS, AdvancedPermission.READ_SYSTEM_MONITORING,
                AdvancedPermission.READ_PERFORMANCE_ANALYTICS, AdvancedPermission.READ_COMPLIANCE_REPORTS,
                AdvancedPermission.READ_WORKFLOW_MANAGEMENT, AdvancedPermission.WRITE_WORKFLOW_MANAGEMENT,
                AdvancedPermission.READ_NOTIFICATION_MANAGEMENT, AdvancedPermission.WRITE_NOTIFICATION_MANAGEMENT,
                
                # Autonomous agents permissions for clinical admin
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_WORKFLOW, AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE,
                AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING, AdvancedPermission.AUTONOMOUS_COMPLIANCE,
                AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT, AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT,
                AdvancedPermission.AUTONOMOUS_ORCHESTRATION, AdvancedPermission.AUTONOMOUS_MONITORING,
                AdvancedPermission.AUTONOMOUS_ESCALATION, AdvancedPermission.AUTONOMOUS_APPROVAL,
                AdvancedPermission.AUTONOMOUS_BATCH_PROCESSING, AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            },
            
            AdvancedUserRole.ADMIN: {
                # Admin permissions (subset of system admin)
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.WRITE_LAB_RESULTS,
                AdvancedPermission.READ_MEDICATIONS, AdvancedPermission.WRITE_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.WRITE_IMAGING,
                AdvancedPermission.READ_VITAL_SIGNS, AdvancedPermission.WRITE_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.WRITE_ALLERGIES,
                AdvancedPermission.READ_PROBLEMS, AdvancedPermission.WRITE_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.WRITE_PROCEDURES,
                AdvancedPermission.READ_ENCOUNTERS, AdvancedPermission.WRITE_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.WRITE_APPOINTMENTS,
                AdvancedPermission.READ_REPORTS, AdvancedPermission.WRITE_REPORTS,
                AdvancedPermission.READ_AUDIT_LOGS, AdvancedPermission.READ_SYSTEM_MONITORING,
                AdvancedPermission.READ_PERFORMANCE_ANALYTICS, AdvancedPermission.READ_COMPLIANCE_REPORTS,
                AdvancedPermission.READ_WORKFLOW_MANAGEMENT, AdvancedPermission.WRITE_WORKFLOW_MANAGEMENT,
                AdvancedPermission.READ_NOTIFICATION_MANAGEMENT, AdvancedPermission.WRITE_NOTIFICATION_MANAGEMENT,
                AdvancedPermission.READ_USER_MANAGEMENT, AdvancedPermission.WRITE_USER_MANAGEMENT,
                AdvancedPermission.READ_ROLE_MANAGEMENT, AdvancedPermission.WRITE_ROLE_MANAGEMENT,
                AdvancedPermission.READ_PERMISSION_MANAGEMENT, AdvancedPermission.WRITE_PERMISSION_MANAGEMENT,
                
                # Autonomous agents permissions for admin
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_WORKFLOW, AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE,
                AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING, AdvancedPermission.AUTONOMOUS_COMPLIANCE,
                AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT, AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT,
                AdvancedPermission.AUTONOMOUS_ORCHESTRATION, AdvancedPermission.AUTONOMOUS_CONFIGURATION,
                AdvancedPermission.AUTONOMOUS_MONITORING, AdvancedPermission.AUTONOMOUS_ESCALATION,
                AdvancedPermission.AUTONOMOUS_APPROVAL, AdvancedPermission.AUTONOMOUS_TESTING,
                AdvancedPermission.AUTONOMOUS_BATCH_PROCESSING, AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            },
            
            AdvancedUserRole.DOCTOR: {
                # Doctor permissions (same as physician for backward compatibility)
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.WRITE_LAB_RESULTS,
                AdvancedPermission.READ_MEDICATIONS, AdvancedPermission.WRITE_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.WRITE_IMAGING,
                AdvancedPermission.READ_VITAL_SIGNS, AdvancedPermission.WRITE_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.WRITE_ALLERGIES,
                AdvancedPermission.READ_PROBLEMS, AdvancedPermission.WRITE_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.WRITE_PROCEDURES,
                AdvancedPermission.READ_ENCOUNTERS, AdvancedPermission.WRITE_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.WRITE_APPOINTMENTS,
                AdvancedPermission.READ_REPORTS, AdvancedPermission.WRITE_REPORTS,
                
                # Autonomous agents permissions for doctors
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE, AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING,
                AdvancedPermission.AUTONOMOUS_COMPLIANCE, AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT,
                AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT, AdvancedPermission.AUTONOMOUS_ORCHESTRATION,
                AdvancedPermission.AUTONOMOUS_ESCALATION, AdvancedPermission.AUTONOMOUS_APPROVAL,
                AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            },
            
            AdvancedUserRole.PHYSICIAN: {
                # Physician permissions
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.WRITE_LAB_RESULTS,
                AdvancedPermission.READ_MEDICATIONS, AdvancedPermission.WRITE_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.WRITE_IMAGING,
                AdvancedPermission.READ_VITAL_SIGNS, AdvancedPermission.WRITE_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.WRITE_ALLERGIES,
                AdvancedPermission.READ_PROBLEMS, AdvancedPermission.WRITE_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.WRITE_PROCEDURES,
                AdvancedPermission.READ_ENCOUNTERS, AdvancedPermission.WRITE_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.WRITE_APPOINTMENTS,
                AdvancedPermission.READ_REPORTS, AdvancedPermission.WRITE_REPORTS,
                
                # Autonomous agents permissions for physicians
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE, AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING,
                AdvancedPermission.AUTONOMOUS_COMPLIANCE, AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT,
                AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT, AdvancedPermission.AUTONOMOUS_ORCHESTRATION,
                AdvancedPermission.AUTONOMOUS_ESCALATION, AdvancedPermission.AUTONOMOUS_APPROVAL,
                AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            },
            
            AdvancedUserRole.CARDIOLOGIST: {
                # Cardiologist permissions (same as physician with additional cardiac-specific permissions)
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.WRITE_LAB_RESULTS,
                AdvancedPermission.READ_MEDICATIONS, AdvancedPermission.WRITE_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.WRITE_IMAGING,
                AdvancedPermission.READ_VITAL_SIGNS, AdvancedPermission.WRITE_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.WRITE_ALLERGIES,
                AdvancedPermission.READ_PROBLEMS, AdvancedPermission.WRITE_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.WRITE_PROCEDURES,
                AdvancedPermission.READ_ENCOUNTERS, AdvancedPermission.WRITE_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.WRITE_APPOINTMENTS,
                AdvancedPermission.READ_REPORTS, AdvancedPermission.WRITE_REPORTS,
                
                # Autonomous agents permissions for cardiologists
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE, AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING,
                AdvancedPermission.AUTONOMOUS_COMPLIANCE, AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT,
                AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT, AdvancedPermission.AUTONOMOUS_ORCHESTRATION,
                AdvancedPermission.AUTONOMOUS_ESCALATION, AdvancedPermission.AUTONOMOUS_APPROVAL,
                AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            },
            
            AdvancedUserRole.NEUROLOGIST: {
                # Neurologist permissions (same as physician)
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.WRITE_LAB_RESULTS,
                AdvancedPermission.READ_MEDICATIONS, AdvancedPermission.WRITE_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.WRITE_IMAGING,
                AdvancedPermission.READ_VITAL_SIGNS, AdvancedPermission.WRITE_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.WRITE_ALLERGIES,
                AdvancedPermission.READ_PROBLEMS, AdvancedPermission.WRITE_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.WRITE_PROCEDURES,
                AdvancedPermission.READ_ENCOUNTERS, AdvancedPermission.WRITE_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.WRITE_APPOINTMENTS,
                AdvancedPermission.READ_REPORTS, AdvancedPermission.WRITE_REPORTS,
                
                # Autonomous agents permissions for neurologists
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE, AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING,
                AdvancedPermission.AUTONOMOUS_COMPLIANCE, AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT,
                AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT, AdvancedPermission.AUTONOMOUS_ORCHESTRATION,
                AdvancedPermission.AUTONOMOUS_ESCALATION, AdvancedPermission.AUTONOMOUS_APPROVAL,
                AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            },
            
            AdvancedUserRole.SURGEON: {
                # Surgeon permissions (same as physician)
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.WRITE_LAB_RESULTS,
                AdvancedPermission.READ_MEDICATIONS, AdvancedPermission.WRITE_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.WRITE_IMAGING,
                AdvancedPermission.READ_VITAL_SIGNS, AdvancedPermission.WRITE_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.WRITE_ALLERGIES,
                AdvancedPermission.READ_PROBLEMS, AdvancedPermission.WRITE_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.WRITE_PROCEDURES,
                AdvancedPermission.READ_ENCOUNTERS, AdvancedPermission.WRITE_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.WRITE_APPOINTMENTS,
                AdvancedPermission.READ_REPORTS, AdvancedPermission.WRITE_REPORTS,
                
                # Autonomous agents permissions for surgeons
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE, AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING,
                AdvancedPermission.AUTONOMOUS_COMPLIANCE, AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT,
                AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT, AdvancedPermission.AUTONOMOUS_ORCHESTRATION,
                AdvancedPermission.AUTONOMOUS_ESCALATION, AdvancedPermission.AUTONOMOUS_APPROVAL,
                AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            },
            
            AdvancedUserRole.EMERGENCY_PHYSICIAN: {
                # Emergency physician permissions (same as physician)
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.WRITE_LAB_RESULTS,
                AdvancedPermission.READ_MEDICATIONS, AdvancedPermission.WRITE_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.WRITE_IMAGING,
                AdvancedPermission.READ_VITAL_SIGNS, AdvancedPermission.WRITE_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.WRITE_ALLERGIES,
                AdvancedPermission.READ_PROBLEMS, AdvancedPermission.WRITE_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.WRITE_PROCEDURES,
                AdvancedPermission.READ_ENCOUNTERS, AdvancedPermission.WRITE_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.WRITE_APPOINTMENTS,
                AdvancedPermission.READ_REPORTS, AdvancedPermission.WRITE_REPORTS,
                
                # Autonomous agents permissions for emergency physicians
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE, AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING,
                AdvancedPermission.AUTONOMOUS_COMPLIANCE, AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT,
                AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT, AdvancedPermission.AUTONOMOUS_ORCHESTRATION,
                AdvancedPermission.AUTONOMOUS_ESCALATION, AdvancedPermission.AUTONOMOUS_APPROVAL,
                AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            },
            
            AdvancedUserRole.NURSE: {
                # Nurse permissions
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.READ_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.READ_VITAL_SIGNS,
                AdvancedPermission.WRITE_VITAL_SIGNS, AdvancedPermission.READ_ALLERGIES,
                AdvancedPermission.WRITE_ALLERGIES, AdvancedPermission.READ_PROBLEMS,
                AdvancedPermission.WRITE_PROBLEMS, AdvancedPermission.READ_PROCEDURES,
                AdvancedPermission.READ_ENCOUNTERS, AdvancedPermission.WRITE_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.WRITE_APPOINTMENTS,
                AdvancedPermission.READ_REPORTS, AdvancedPermission.WRITE_REPORTS,
                
                # Limited autonomous agents permissions for nurses
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE, AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING,
                AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT, AdvancedPermission.AUTONOMOUS_ESCALATION
            },
            
            AdvancedUserRole.PHARMACIST: {
                # Pharmacist permissions
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.READ_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.READ_MEDICATIONS,
                AdvancedPermission.WRITE_MEDICATIONS, AdvancedPermission.READ_ALLERGIES,
                AdvancedPermission.WRITE_ALLERGIES, AdvancedPermission.READ_REPORTS,
                AdvancedPermission.WRITE_REPORTS,
                
                # Limited autonomous agents permissions for pharmacists
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE,
                AdvancedPermission.AUTONOMOUS_COMPLIANCE, AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT,
                AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT
            },
            
            AdvancedUserRole.MEDICAL_STUDENT: {
                # Medical student permissions (read-only)
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.READ_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.READ_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.READ_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.READ_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.READ_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.READ_REPORTS,
                
                # Limited autonomous agents permissions for medical students
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT
            },
            
            AdvancedUserRole.RESEARCHER: {
                # Researcher permissions
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.READ_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.READ_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.READ_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.READ_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.READ_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.READ_REPORTS,
                AdvancedPermission.READ_PERFORMANCE_ANALYTICS,
                
                # Limited autonomous agents permissions for researchers
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            },
            
            AdvancedUserRole.IT_ADMIN: {
                # IT admin permissions
                AdvancedPermission.READ_SYSTEM_CONFIG, AdvancedPermission.WRITE_SYSTEM_CONFIG,
                AdvancedPermission.READ_USER_MANAGEMENT, AdvancedPermission.WRITE_USER_MANAGEMENT,
                AdvancedPermission.READ_ROLE_MANAGEMENT, AdvancedPermission.WRITE_ROLE_MANAGEMENT,
                AdvancedPermission.READ_PERMISSION_MANAGEMENT, AdvancedPermission.WRITE_PERMISSION_MANAGEMENT,
                AdvancedPermission.READ_BACKUP_RESTORE, AdvancedPermission.WRITE_BACKUP_RESTORE,
                AdvancedPermission.READ_SYSTEM_MONITORING, AdvancedPermission.WRITE_SYSTEM_MONITORING,
                AdvancedPermission.READ_PERFORMANCE_ANALYTICS, AdvancedPermission.WRITE_PERFORMANCE_ANALYTICS,
                AdvancedPermission.READ_SECURITY_AUDIT, AdvancedPermission.WRITE_SECURITY_AUDIT,
                AdvancedPermission.READ_DATA_INTEGRITY, AdvancedPermission.WRITE_DATA_INTEGRITY,
                AdvancedPermission.READ_API_MANAGEMENT, AdvancedPermission.WRITE_API_MANAGEMENT,
                AdvancedPermission.READ_INTEGRATION_MANAGEMENT, AdvancedPermission.WRITE_INTEGRATION_MANAGEMENT,
                AdvancedPermission.READ_AI_MODEL_MANAGEMENT, AdvancedPermission.WRITE_AI_MODEL_MANAGEMENT,
                AdvancedPermission.READ_PROVIDER_MANAGEMENT, AdvancedPermission.WRITE_PROVIDER_MANAGEMENT,
                AdvancedPermission.READ_CACHE_MANAGEMENT, AdvancedPermission.WRITE_CACHE_MANAGEMENT,
                AdvancedPermission.READ_ERROR_RECOVERY, AdvancedPermission.WRITE_ERROR_RECOVERY,
                AdvancedPermission.READ_STREAMING_ANALYSIS, AdvancedPermission.WRITE_STREAMING_ANALYSIS,
                AdvancedPermission.READ_ALERT_MANAGEMENT, AdvancedPermission.WRITE_ALERT_MANAGEMENT,
                AdvancedPermission.READ_SCALING_MANAGEMENT, AdvancedPermission.WRITE_SCALING_MANAGEMENT,
                
                # Autonomous agents permissions for IT admin
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_CONFIGURATION,
                AdvancedPermission.AUTONOMOUS_MONITORING, AdvancedPermission.AUTONOMOUS_TESTING,
                AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS, AdvancedPermission.AUTONOMOUS_SYSTEM_ADMIN
            },
            
            AdvancedUserRole.AUTONOMOUS_AGENT: {
                # Autonomous agent permissions (limited)
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.READ_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.READ_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.READ_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.READ_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.READ_REPORTS,
                
                # Autonomous agent specific permissions
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_WORKFLOW, AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE,
                AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING, AdvancedPermission.AUTONOMOUS_COMPLIANCE,
                AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT, AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT,
                AdvancedPermission.AUTONOMOUS_ORCHESTRATION, AdvancedPermission.AUTONOMOUS_MONITORING,
                AdvancedPermission.AUTONOMOUS_ESCALATION, AdvancedPermission.AUTONOMOUS_APPROVAL,
                AdvancedPermission.AUTONOMOUS_BATCH_PROCESSING, AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            },
            
            AdvancedUserRole.AUTONOMOUS_SUPERVISOR: {
                # Autonomous supervisor permissions
                AdvancedPermission.READ_PATIENT_DATA, AdvancedPermission.WRITE_PATIENT_DATA,
                AdvancedPermission.READ_CLINICAL_DOCS, AdvancedPermission.WRITE_CLINICAL_DOCS,
                AdvancedPermission.READ_LAB_RESULTS, AdvancedPermission.READ_MEDICATIONS,
                AdvancedPermission.READ_IMAGING, AdvancedPermission.READ_VITAL_SIGNS,
                AdvancedPermission.READ_ALLERGIES, AdvancedPermission.READ_PROBLEMS,
                AdvancedPermission.READ_PROCEDURES, AdvancedPermission.READ_ENCOUNTERS,
                AdvancedPermission.READ_APPOINTMENTS, AdvancedPermission.READ_REPORTS,
                AdvancedPermission.READ_AUDIT_LOGS, AdvancedPermission.READ_SYSTEM_MONITORING,
                AdvancedPermission.READ_PERFORMANCE_ANALYTICS, AdvancedPermission.READ_COMPLIANCE_REPORTS,
                
                # Autonomous supervisor specific permissions
                AdvancedPermission.AUTONOMOUS_AGENTS, AdvancedPermission.AUTONOMOUS_DOCUMENTATION,
                AdvancedPermission.AUTONOMOUS_WORKFLOW, AdvancedPermission.AUTONOMOUS_QUALITY_ASSURANCE,
                AdvancedPermission.AUTONOMOUS_VOICE_PROCESSING, AdvancedPermission.AUTONOMOUS_COMPLIANCE,
                AdvancedPermission.AUTONOMOUS_DECISION_SUPPORT, AdvancedPermission.AUTONOMOUS_PATIENT_CONTEXT,
                AdvancedPermission.AUTONOMOUS_ORCHESTRATION, AdvancedPermission.AUTONOMOUS_CONFIGURATION,
                AdvancedPermission.AUTONOMOUS_MONITORING, AdvancedPermission.AUTONOMOUS_ESCALATION,
                AdvancedPermission.AUTONOMOUS_APPROVAL, AdvancedPermission.AUTONOMOUS_TESTING,
                AdvancedPermission.AUTONOMOUS_BATCH_PROCESSING, AdvancedPermission.AUTONOMOUS_PERFORMANCE_ANALYTICS
            }
        }
    
    def create_user(
        self,
        username: str,
        email: str,
        password: str,
        role: AdvancedUserRole,
        department: Optional[str] = None,
        specialty: Optional[str] = None,
        license_number: Optional[str] = None,
        autonomous_agent_id: Optional[str] = None,
        autonomous_supervisor_id: Optional[str] = None
    ) -> User:
        """Create a new user with autonomous agents support"""
        user_id = f"user_{len(self.users) + 1}"
        
        user = User(
            id=user_id,
            username=username,
            email=email,
            role=role,
            permissions=self.role_permissions[role],
            department=department,
            specialty=specialty,
            license_number=license_number,
            created_at=datetime.utcnow(),
            autonomous_agent_id=autonomous_agent_id,
            autonomous_supervisor_id=autonomous_supervisor_id
        )
        
        self.users[user_id] = user
        logger.info(f"Created user {username} with role {role.value}")
        
        return user
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return self.users.get(user_id)
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        for user in self.users.values():
            if user.username == username:
                return user
        return None
    
    def has_permission(self, user: User, permission: AdvancedPermission) -> bool:
        """Check if user has specific permission"""
        return permission in user.permissions
    
    def has_role(self, user: User, role: AdvancedUserRole) -> bool:
        """Check if user has specific role"""
        return user.role == role
    
    def is_autonomous_agent(self, user: User) -> bool:
        """Check if user is an autonomous agent"""
        return user.role == AdvancedUserRole.AUTONOMOUS_AGENT
    
    def is_autonomous_supervisor(self, user: User) -> bool:
        """Check if user is an autonomous supervisor"""
        return user.role == AdvancedUserRole.AUTONOMOUS_SUPERVISOR
    
    def can_supervise_autonomous_agent(self, supervisor: User, agent: User) -> bool:
        """Check if supervisor can supervise autonomous agent"""
        if not self.is_autonomous_supervisor(supervisor):
            return False
        
        if not self.is_autonomous_agent(agent):
            return False
        
        # Check if agent is assigned to this supervisor
        return agent.autonomous_supervisor_id == supervisor.id
    
    def get_autonomous_agents_for_supervisor(self, supervisor_id: str) -> List[User]:
        """Get all autonomous agents supervised by a supervisor"""
        return [
            user for user in self.users.values()
            if user.autonomous_supervisor_id == supervisor_id and self.is_autonomous_agent(user)
        ]
    
    def register_autonomous_agent(
        self,
        agent_id: str,
        agent_name: str,
        agent_type: str,
        supervisor_id: Optional[str] = None
    ) -> User:
        """Register an autonomous agent"""
        agent_user = self.create_user(
            username=f"agent_{agent_name}",
            email=f"{agent_name}@autonomous.medoli.ai",
            password="",  # Autonomous agents don't use passwords
            role=AdvancedUserRole.AUTONOMOUS_AGENT,
            autonomous_agent_id=agent_id,
            autonomous_supervisor_id=supervisor_id
        )
        
        # Register agent metadata
        self.autonomous_agents[agent_id] = {
            "agent_name": agent_name,
            "agent_type": agent_type,
            "supervisor_id": supervisor_id,
            "registered_at": datetime.utcnow(),
            "status": "active"
        }
        
        logger.info(f"Registered autonomous agent {agent_name} with ID {agent_id}")
        return agent_user
    
    def get_autonomous_agent_info(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get autonomous agent information"""
        return self.autonomous_agents.get(agent_id)
    
    def update_autonomous_agent_status(self, agent_id: str, status: str) -> bool:
        """Update autonomous agent status"""
        if agent_id in self.autonomous_agents:
            self.autonomous_agents[agent_id]["status"] = status
            self.autonomous_agents[agent_id]["last_updated"] = datetime.utcnow()
            return True
        return False
    
    def get_all_autonomous_agents(self) -> List[Dict[str, Any]]:
        """Get all registered autonomous agents"""
        return list(self.autonomous_agents.values())
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Hash password"""
        return self.pwd_context.hash(password)
    
    def create_session(self, user: User, expires_in: int = 3600) -> str:
        """Create user session"""
        session_id = f"session_{len(self.sessions) + 1}"
        expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
        
        self.sessions[session_id] = {
            "user_id": user.id,
            "username": user.username,
            "role": user.role.value,
            "permissions": [p.value for p in user.permissions],
            "created_at": datetime.utcnow(),
            "expires_at": expires_at
        }
        
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID"""
        session = self.sessions.get(session_id)
        if session and session["expires_at"] > datetime.utcnow():
            return session
        return None
    
    def delete_session(self, session_id: str) -> bool:
        """Delete session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False
    
    def cleanup_expired_sessions(self):
        """Clean up expired sessions"""
        current_time = datetime.utcnow()
        expired_sessions = [
            session_id for session_id, session in self.sessions.items()
            if session["expires_at"] <= current_time
        ]
        
        for session_id in expired_sessions:
            del self.sessions[session_id]
        
        if expired_sessions:
            logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")

# Global RBAC service instance
rbac_service = EnhancedRBACService()
enhanced_rbac_service = rbac_service 