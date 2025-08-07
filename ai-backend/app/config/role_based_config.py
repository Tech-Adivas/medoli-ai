"""
Role-Based Configuration
Comprehensive configuration for healthcare role-based access control and features
"""

from typing import Dict, List, Set, Any, Optional
from enum import Enum
from dataclasses import dataclass, field
from datetime import time

class FeatureFlag(Enum):
    """Feature flags for role-based functionality"""
    ADVANCED_AI_ANALYSIS = "advanced_ai_analysis"
    REAL_TIME_MONITORING = "real_time_monitoring"
    AUTOMATED_DOCUMENTATION = "automated_documentation"
    PREDICTIVE_ANALYTICS = "predictive_analytics"
    CLINICAL_DECISION_SUPPORT = "clinical_decision_support"
    MEDICATION_OPTIMIZATION = "medication_optimization"
    PATIENT_RISK_ASSESSMENT = "patient_risk_assessment"
    EMERGENCY_PROTOCOLS = "emergency_protocols"
    RESEARCH_TOOLS = "research_tools"
    COMPLIANCE_MONITORING = "compliance_monitoring"
    TELEMEDICINE_INTEGRATION = "telemedicine_integration"
    MOBILE_OPTIMIZATION = "mobile_optimization"

@dataclass
class RoleLimits:
    """Rate limits and access limits for roles"""
    requests_per_minute: int = 100
    requests_per_hour: int = 1000
    requests_per_day: int = 10000
    concurrent_sessions: int = 5
    max_file_upload_size_mb: int = 10
    max_batch_operations: int = 10
    priority_queue_access: bool = False

@dataclass
class RoleFeatures:
    """Feature access configuration for roles"""
    enabled_features: Set[FeatureFlag] = field(default_factory=set)
    ai_models_access: List[str] = field(default_factory=list)
    api_endpoints: List[str] = field(default_factory=list)
    data_export_formats: List[str] = field(default_factory=lambda: ["json", "csv"])
    notification_channels: List[str] = field(default_factory=lambda: ["email", "in_app"])
    integration_access: List[str] = field(default_factory=list)

@dataclass
class SecuritySettings:
    """Security settings for roles"""
    require_mfa: bool = False
    session_timeout_minutes: int = 30
    allowed_ip_ranges: Optional[List[str]] = None
    require_device_registration: bool = False
    audit_level: str = "standard"  # basic, standard, detailed, comprehensive
    data_retention_days: int = 90
    encryption_required: bool = True

@dataclass
class WorkflowSettings:
    """Workflow and operational settings"""
    auto_save_interval_seconds: int = 300
    collaboration_enabled: bool = True
    approval_workflows: List[str] = field(default_factory=list)
    escalation_rules: Dict[str, Any] = field(default_factory=dict)
    notification_preferences: Dict[str, bool] = field(default_factory=dict)

class RoleBasedConfig:
    """Comprehensive role-based configuration system"""
    
    def __init__(self):
        self.role_configurations = self._initialize_role_configurations()
        self.feature_flags = self._initialize_feature_flags()
        self.global_settings = self._initialize_global_settings()
        
    def _initialize_role_configurations(self) -> Dict[str, Dict[str, Any]]:
        """Initialize comprehensive role configurations"""
        
        configs = {}
        
        # PATIENT CONFIGURATION
        configs["patient"] = {
            "display_name": "Patient",
            "description": "Individual seeking healthcare services",
            "limits": RoleLimits(
                requests_per_minute=100,
                requests_per_hour=500,
                requests_per_day=2000,
                concurrent_sessions=3,
                max_file_upload_size_mb=50,
                max_batch_operations=5
            ),
            "features": RoleFeatures(
                enabled_features={
                    FeatureFlag.REAL_TIME_MONITORING,
                    FeatureFlag.PATIENT_RISK_ASSESSMENT,
                    FeatureFlag.MOBILE_OPTIMIZATION,
                    FeatureFlag.TELEMEDICINE_INTEGRATION
                },
                ai_models_access=["symptom_checker", "health_education", "wellness_advisor"],
                api_endpoints=[
                    "/patient/*", "/symptom-checker", "/health-education", 
                    "/appointment-booking", "/medication-reminders"
                ],
                data_export_formats=["pdf", "json"],
                notification_channels=["email", "sms", "in_app", "mobile_push"],
                integration_access=["calendar", "fitness_trackers", "pharmacy"]
            ),
            "security": SecuritySettings(
                require_mfa=False,
                session_timeout_minutes=60,
                audit_level="basic",
                data_retention_days=365  # Longer retention for personal health data
            ),
            "workflows": WorkflowSettings(
                auto_save_interval_seconds=180,
                collaboration_enabled=True,  # With family/caregivers
                notification_preferences={
                    "appointment_reminders": True,
                    "medication_alerts": True,
                    "health_tips": True,
                    "emergency_alerts": True
                }
            ),
            "ui_customization": {
                "theme": "patient_friendly",
                "language_options": ["en", "es", "fr", "de", "hi", "ta", "te"],
                "accessibility_features": True,
                "simplified_interface": True
            }
        }
        
        # DOCTOR CONFIGURATION
        configs["doctor"] = {
            "display_name": "Doctor",
            "description": "Licensed medical practitioner",
            "limits": RoleLimits(
                requests_per_minute=500,
                requests_per_hour=5000,
                requests_per_day=20000,
                concurrent_sessions=15,
                max_file_upload_size_mb=500,
                max_batch_operations=50,
                priority_queue_access=True
            ),
            "features": RoleFeatures(
                enabled_features={
                    FeatureFlag.ADVANCED_AI_ANALYSIS,
                    FeatureFlag.CLINICAL_DECISION_SUPPORT,
                    FeatureFlag.PREDICTIVE_ANALYTICS,
                    FeatureFlag.AUTOMATED_DOCUMENTATION,
                    FeatureFlag.MEDICATION_OPTIMIZATION,
                    FeatureFlag.PATIENT_RISK_ASSESSMENT,
                    FeatureFlag.RESEARCH_TOOLS,
                    FeatureFlag.TELEMEDICINE_INTEGRATION
                },
                ai_models_access=[
                    "comprehensive_diagnosis", "treatment_planning", "drug_interaction_checker",
                    "clinical_decision_support", "medical_literature", "evidence_based_medicine"
                ],
                api_endpoints=[
                    "/doctor/*", "/patient-management/*", "/clinical-tools/*",
                    "/diagnostic-tools/*", "/prescription-management/*", "/research/*"
                ],
                data_export_formats=["pdf", "json", "csv", "hl7", "fhir", "dicom"],
                notification_channels=["email", "sms", "in_app", "pager", "secure_messaging"],
                integration_access=[
                    "ehr_systems", "lab_systems", "imaging_systems", "pharmacy_systems",
                    "hospital_information_systems", "clinical_guidelines"
                ]
            ),
            "security": SecuritySettings(
                require_mfa=True,
                session_timeout_minutes=240,  # Longer sessions for clinical work
                audit_level="comprehensive",
                data_retention_days=2555,  # 7 years for medical records
                encryption_required=True
            ),
            "workflows": WorkflowSettings(
                auto_save_interval_seconds=60,  # More frequent saves
                collaboration_enabled=True,
                approval_workflows=["prescription_review", "treatment_plan_approval"],
                escalation_rules={
                    "critical_results": {"notify": ["supervisor", "department_head"], "timeout_minutes": 15},
                    "medication_alerts": {"notify": ["pharmacist"], "timeout_minutes": 30}
                },
                notification_preferences={
                    "critical_lab_results": True,
                    "patient_deterioration": True,
                    "medication_interactions": True,
                    "appointment_changes": True,
                    "research_updates": True
                }
            ),
            "specialty_configs": {
                "cardiologist": {"additional_tools": ["ecg_analysis", "cardiac_imaging"]},
                "neurologist": {"additional_tools": ["brain_imaging", "neurological_assessment"]},
                "psychiatrist": {"additional_tools": ["mental_health_assessment", "therapy_planning"]},
                "surgeon": {"additional_tools": ["surgical_planning", "operative_notes"]},
                "emergency_physician": {"additional_tools": ["trauma_protocols", "emergency_procedures"]}
            }
        }
        
        # NURSE CONFIGURATION
        configs["nurse"] = {
            "display_name": "Nurse",
            "description": "Registered nursing professional",
            "limits": RoleLimits(
                requests_per_minute=300,
                requests_per_hour=3000,
                requests_per_day=15000,
                concurrent_sessions=10,
                max_file_upload_size_mb=100,
                max_batch_operations=25
            ),
            "features": RoleFeatures(
                enabled_features={
                    FeatureFlag.REAL_TIME_MONITORING,
                    FeatureFlag.PATIENT_RISK_ASSESSMENT,
                    FeatureFlag.AUTOMATED_DOCUMENTATION,
                    FeatureFlag.CLINICAL_DECISION_SUPPORT,
                    FeatureFlag.TELEMEDICINE_INTEGRATION
                },
                ai_models_access=[
                    "nursing_assessment", "care_planning", "medication_administration",
                    "patient_education", "risk_assessment"
                ],
                api_endpoints=[
                    "/nurse/*", "/patient-care/*", "/medication-management/*",
                    "/care-coordination/*", "/patient-education/*"
                ],
                data_export_formats=["pdf", "json", "csv", "nursing_notes"],
                notification_channels=["email", "in_app", "mobile_push", "pager"],
                integration_access=["ehr_systems", "medication_systems", "patient_monitors"]
            ),
            "security": SecuritySettings(
                require_mfa=True,
                session_timeout_minutes=180,
                audit_level="detailed",
                data_retention_days=2555,
                encryption_required=True
            ),
            "workflows": WorkflowSettings(
                auto_save_interval_seconds=120,
                collaboration_enabled=True,
                approval_workflows=["medication_administration", "care_plan_updates"],
                escalation_rules={
                    "patient_deterioration": {"notify": ["charge_nurse", "attending_physician"], "timeout_minutes": 10},
                    "medication_errors": {"notify": ["pharmacy", "supervisor"], "timeout_minutes": 5}
                }
            ),
            "shift_configurations": {
                "day_shift": {"hours": "07:00-19:00", "additional_features": ["admission_planning"]},
                "night_shift": {"hours": "19:00-07:00", "additional_features": ["emergency_protocols"]},
                "charge_nurse": {"additional_permissions": ["staff_scheduling", "resource_allocation"]}
            }
        }
        
        # PHARMACIST CONFIGURATION
        configs["pharmacist"] = {
            "display_name": "Pharmacist",
            "description": "Licensed pharmacy professional",
            "limits": RoleLimits(
                requests_per_minute=400,
                requests_per_hour=4000,
                requests_per_day=16000,
                concurrent_sessions=8,
                max_file_upload_size_mb=200,
                max_batch_operations=100,  # High for medication reviews
                priority_queue_access=True
            ),
            "features": RoleFeatures(
                enabled_features={
                    FeatureFlag.MEDICATION_OPTIMIZATION,
                    FeatureFlag.ADVANCED_AI_ANALYSIS,
                    FeatureFlag.CLINICAL_DECISION_SUPPORT,
                    FeatureFlag.PATIENT_RISK_ASSESSMENT,
                    FeatureFlag.AUTOMATED_DOCUMENTATION
                },
                ai_models_access=[
                    "drug_interaction_checker", "medication_optimization", "dosage_calculator",
                    "therapeutic_alternatives", "pharmacogenomics", "adverse_event_prediction"
                ],
                api_endpoints=[
                    "/pharmacist/*", "/medication-management/*", "/drug-interactions/*",
                    "/therapeutic-alternatives/*", "/cost-optimization/*"
                ],
                data_export_formats=["pdf", "json", "csv", "pharmacy_reports"],
                notification_channels=["email", "in_app", "secure_messaging"],
                integration_access=[
                    "pharmacy_systems", "ehr_systems", "drug_databases", 
                    "insurance_systems", "lab_systems"
                ]
            ),
            "security": SecuritySettings(
                require_mfa=True,
                session_timeout_minutes=180,
                audit_level="comprehensive",
                data_retention_days=2555,
                encryption_required=True
            ),
            "workflows": WorkflowSettings(
                collaboration_enabled=True,
                approval_workflows=["controlled_substance_dispensing", "high_risk_medications"],
                escalation_rules={
                    "critical_drug_interactions": {"notify": ["prescribing_physician"], "timeout_minutes": 30},
                    "drug_shortages": {"notify": ["pharmacy_manager"], "timeout_minutes": 60}
                }
            )
        }
        
        # LAB TECHNICIAN CONFIGURATION
        configs["lab_technician"] = {
            "display_name": "Lab Technician",
            "description": "Clinical laboratory professional",
            "limits": RoleLimits(
                requests_per_minute=200,
                requests_per_hour=2000,
                requests_per_day=8000,
                concurrent_sessions=6,
                max_file_upload_size_mb=1000,  # Large for lab data files
                max_batch_operations=200  # High for batch processing
            ),
            "features": RoleFeatures(
                enabled_features={
                    FeatureFlag.AUTOMATED_DOCUMENTATION,
                    FeatureFlag.REAL_TIME_MONITORING,
                    FeatureFlag.PREDICTIVE_ANALYTICS
                },
                ai_models_access=[
                    "lab_result_interpretation", "quality_control", "trend_analysis",
                    "reference_range_validation", "critical_value_detection"
                ],
                api_endpoints=[
                    "/lab/*", "/quality-control/*", "/result-interpretation/*",
                    "/batch-processing/*"
                ],
                data_export_formats=["csv", "json", "lab_reports", "lis_format"],
                integration_access=["lab_instruments", "lis_systems", "ehr_systems"]
            ),
            "security": SecuritySettings(
                session_timeout_minutes=120,
                audit_level="detailed",
                data_retention_days=2555
            )
        }
        
        # EMERGENCY CONFIGURATION
        configs["emergency"] = {
            "display_name": "Emergency Personnel",
            "description": "Emergency medical services personnel",
            "limits": RoleLimits(
                requests_per_minute=1000,  # No limits during emergencies
                requests_per_hour=10000,
                requests_per_day=50000,
                concurrent_sessions=20,
                max_file_upload_size_mb=1000,
                max_batch_operations=100,
                priority_queue_access=True
            ),
            "features": RoleFeatures(
                enabled_features=set(FeatureFlag),  # All features enabled
                ai_models_access=["all_models"],
                api_endpoints=["/*"],  # All endpoints
                data_export_formats=["all_formats"],
                notification_channels=["all_channels"],
                integration_access=["all_systems"]
            ),
            "security": SecuritySettings(
                require_mfa=False,  # Speed over security in emergencies
                session_timeout_minutes=480,  # Long emergency sessions
                audit_level="comprehensive",
                data_retention_days=2555
            ),
            "workflows": WorkflowSettings(
                auto_save_interval_seconds=30,  # Very frequent saves
                collaboration_enabled=True,
                escalation_rules={
                    "mass_casualty": {"notify": ["all_departments"], "timeout_minutes": 1},
                    "critical_patient": {"notify": ["trauma_team"], "timeout_minutes": 2}
                }
            ),
            "emergency_protocols": {
                "break_glass_access": True,
                "override_permissions": True,
                "bypass_approvals": True,
                "real_time_communication": True
            }
        }
        
        # ADMIN CONFIGURATION
        configs["admin"] = {
            "display_name": "System Administrator",
            "description": "System administration and management",
            "limits": RoleLimits(
                requests_per_minute=1000,
                requests_per_hour=10000,
                requests_per_day=100000,
                concurrent_sessions=50,
                max_file_upload_size_mb=5000,
                max_batch_operations=1000,
                priority_queue_access=True
            ),
            "features": RoleFeatures(
                enabled_features=set(FeatureFlag),
                ai_models_access=["all_models", "admin_tools", "analytics_tools"],
                api_endpoints=["/*"],
                data_export_formats=["all_formats"],
                notification_channels=["all_channels"],
                integration_access=["all_systems", "admin_systems"]
            ),
            "security": SecuritySettings(
                require_mfa=True,
                session_timeout_minutes=120,
                audit_level="comprehensive",
                data_retention_days=2555,
                encryption_required=True
            ),
            "admin_capabilities": {
                "user_management": True,
                "system_configuration": True,
                "audit_access": True,
                "backup_management": True,
                "security_monitoring": True,
                "performance_analytics": True
            }
        }
        
        return configs
    
    def _initialize_feature_flags(self) -> Dict[FeatureFlag, Dict[str, Any]]:
        """Initialize feature flag configurations"""
        return {
            FeatureFlag.ADVANCED_AI_ANALYSIS: {
                "description": "Advanced AI-powered medical analysis",
                "default_enabled": False,
                "requires_license": True,
                "performance_impact": "high"
            },
            FeatureFlag.REAL_TIME_MONITORING: {
                "description": "Real-time patient monitoring and alerts",
                "default_enabled": True,
                "requires_license": False,
                "performance_impact": "medium"
            },
            FeatureFlag.CLINICAL_DECISION_SUPPORT: {
                "description": "AI-assisted clinical decision support",
                "default_enabled": True,
                "requires_license": True,
                "performance_impact": "medium"
            },
            FeatureFlag.TELEMEDICINE_INTEGRATION: {
                "description": "Telemedicine platform integration",
                "default_enabled": True,
                "requires_license": False,
                "performance_impact": "low"
            },
            FeatureFlag.RESEARCH_TOOLS: {
                "description": "Research and analytics tools",
                "default_enabled": False,
                "requires_license": True,
                "performance_impact": "high"
            }
        }
    
    def _initialize_global_settings(self) -> Dict[str, Any]:
        """Initialize global system settings"""
        return {
            "system_name": "Medoli AI Healthcare Platform",
            "version": "2.0.0",
            "environment": "production",
            "timezone": "UTC",
            "default_language": "en",
            "supported_languages": ["en", "es", "fr", "de", "hi", "ta", "te", "ml", "kn"],
            "max_concurrent_users": 10000,
            "session_cleanup_interval_minutes": 60,
            "audit_log_retention_days": 2555,
            "backup_frequency_hours": 24,
            "health_check_interval_seconds": 30,
            "rate_limit_window_minutes": 15,
            "emergency_contact": {
                "phone": "+1-800-MEDOLI",
                "email": "emergency@medoli.ai"
            },
            "compliance": {
                "hipaa_enabled": True,
                "gdpr_enabled": True,
                "encryption_standard": "AES-256",
                "audit_standard": "SOC2"
            },
            "integrations": {
                "ehr_systems": ["epic", "cerner", "allscripts"],
                "lab_systems": ["labcorp", "quest", "mayo"],
                "imaging_systems": ["ge_healthcare", "siemens", "philips"],
                "pharmacy_systems": ["surescripts", "ncpdp"]
            }
        }
    
    def get_role_config(self, role: str) -> Optional[Dict[str, Any]]:
        """Get configuration for a specific role"""
        return self.role_configurations.get(role.lower())
    
    def get_feature_config(self, feature: FeatureFlag) -> Optional[Dict[str, Any]]:
        """Get configuration for a specific feature"""
        return self.feature_flags.get(feature)
    
    def is_feature_enabled(self, role: str, feature: FeatureFlag) -> bool:
        """Check if a feature is enabled for a specific role"""
        role_config = self.get_role_config(role)
        if not role_config:
            return False
        
        role_features = role_config.get("features", RoleFeatures())
        return feature in role_features.enabled_features
    
    def get_role_limits(self, role: str) -> Optional[RoleLimits]:
        """Get rate limits for a specific role"""
        role_config = self.get_role_config(role)
        if not role_config:
            return None
        
        return role_config.get("limits")
    
    def get_allowed_endpoints(self, role: str) -> List[str]:
        """Get allowed API endpoints for a specific role"""
        role_config = self.get_role_config(role)
        if not role_config:
            return []
        
        role_features = role_config.get("features", RoleFeatures())
        return role_features.api_endpoints
    
    def get_ai_models_access(self, role: str) -> List[str]:
        """Get AI models accessible to a specific role"""
        role_config = self.get_role_config(role)
        if not role_config:
            return []
        
        role_features = role_config.get("features", RoleFeatures())
        return role_features.ai_models_access

# Global configuration instance
role_based_config = RoleBasedConfig() 