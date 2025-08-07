"""
Compliance Configuration for HIPAA/DPDP/GDPR
"""

from enum import Enum
from typing import List, Dict, Any
from pydantic import BaseModel

class DataClassification(Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"

class ComplianceLevel(Enum):
    BASIC = "basic"
    ENHANCED = "enhanced"
    ENTERPRISE = "enterprise"

class DataRetentionPolicy(BaseModel):
    classification: DataClassification
    retention_days: int
    encryption_required: bool
    audit_required: bool
    anonymization_required: bool

class ComplianceConfig:
    """Compliance configuration for HIPAA/DPDP/GDPR"""
    
    # Data Classification
    DATA_CLASSIFICATIONS = {
        "user_profile": DataClassification.CONFIDENTIAL,
        "medical_records": DataClassification.RESTRICTED,
        "conversation_logs": DataClassification.CONFIDENTIAL,
        "ai_responses": DataClassification.CONFIDENTIAL,
        "audit_logs": DataClassification.RESTRICTED,
        "system_logs": DataClassification.INTERNAL
    }
    
    # Data Retention Policies
    RETENTION_POLICIES = {
        DataClassification.PUBLIC: DataRetentionPolicy(
            classification=DataClassification.PUBLIC,
            retention_days=365,
            encryption_required=False,
            audit_required=False,
            anonymization_required=False
        ),
        DataClassification.INTERNAL: DataRetentionPolicy(
            classification=DataClassification.INTERNAL,
            retention_days=1095,  # 3 years
            encryption_required=True,
            audit_required=True,
            anonymization_required=False
        ),
        DataClassification.CONFIDENTIAL: DataRetentionPolicy(
            classification=DataClassification.CONFIDENTIAL,
            retention_days=2555,  # 7 years (HIPAA requirement)
            encryption_required=True,
            audit_required=True,
            anonymization_required=True
        ),
        DataClassification.RESTRICTED: DataRetentionPolicy(
            classification=DataClassification.RESTRICTED,
            retention_days=2555,  # 7 years (HIPAA requirement)
            encryption_required=True,
            audit_required=True,
            anonymization_required=True
        )
    }
    
    # HIPAA Requirements
    HIPAA_REQUIREMENTS = {
        "administrative_safeguards": [
            "security_management_process",
            "assigned_security_responsibility",
            "workforce_security",
            "information_access_management",
            "security_awareness_training",
            "security_incident_procedures",
            "contingency_plan",
            "evaluation"
        ],
        "physical_safeguards": [
            "facility_access_controls",
            "workstation_use",
            "workstation_security",
            "device_and_media_controls"
        ],
        "technical_safeguards": [
            "access_control",
            "audit_controls",
            "integrity",
            "person_or_entity_authentication",
            "transmission_security"
        ]
    }
    
    # DPDP Requirements (India)
    DPDP_REQUIREMENTS = {
        "data_principal_rights": [
            "right_to_access",
            "right_to_correction",
            "right_to_erasure",
            "right_to_portability",
            "right_to_grievance_redressal"
        ],
        "data_fiduciary_obligations": [
            "fair_and_reasonable_processing",
            "purpose_limitation",
            "collection_limitation",
            "data_quality",
            "storage_limitation",
            "reasonable_security_safeguards",
            "breach_notification",
            "data_protection_officer"
        ]
    }
    
    # GDPR Requirements (EU)
    GDPR_REQUIREMENTS = {
        "data_subject_rights": [
            "right_to_be_informed",
            "right_of_access",
            "right_to_rectification",
            "right_to_erasure",
            "right_to_restrict_processing",
            "right_to_data_portability",
            "right_to_object",
            "rights_in_relation_to_automated_decision_making"
        ],
        "data_controller_obligations": [
            "lawful_basis_for_processing",
            "consent_requirements",
            "data_minimization",
            "accuracy",
            "storage_limitation",
            "integrity_and_confidentiality",
            "accountability"
        ]
    }
    
    # Security Controls
    SECURITY_CONTROLS = {
        "authentication": {
            "mfa_required": True,
            "password_policy": {
                "min_length": 12,
                "require_uppercase": True,
                "require_lowercase": True,
                "require_numbers": True,
                "require_special_chars": True,
                "max_age_days": 90
            },
            "session_timeout_minutes": 30,
            "max_failed_attempts": 5,
            "lockout_duration_minutes": 15
        },
        "encryption": {
            "data_at_rest": True,
            "data_in_transit": True,
            "field_level_encryption": True,
            "key_rotation_days": 90
        },
        "access_control": {
            "rbac_enabled": True,
            "least_privilege": True,
            "regular_access_reviews": True,
            "privileged_access_management": True
        },
        "monitoring": {
            "real_time_monitoring": True,
            "anomaly_detection": True,
            "breach_detection": True,
            "compliance_reporting": True
        }
    }
    
    # Audit Requirements
    AUDIT_REQUIREMENTS = {
        "events_to_log": [
            "user_authentication",
            "user_authorization",
            "data_access",
            "data_modification",
            "data_deletion",
            "system_configuration_changes",
            "security_events",
            "privacy_events"
        ],
        "log_retention_days": 2555,
        "log_integrity": True,
        "log_encryption": True,
        "real_time_alerting": True
    }
    
    # Breach Notification
    BREACH_NOTIFICATION = {
        "hipaa_notification_days": 60,
        "gdpr_notification_hours": 72,
        "dpdp_notification_days": 30,
        "internal_escalation_minutes": 30,
        "customer_notification_hours": 24
    } 