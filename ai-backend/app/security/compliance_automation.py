"""
Automated Compliance Monitoring and Reporting System
Implements comprehensive compliance automation for HIPAA, GDPR, SOC2, and other regulations
"""

import asyncio
import json
import hashlib
from typing import Dict, List, Optional, Any, Set
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict
from enum import Enum
import structlog
from collections import defaultdict, deque
import pandas as pd
from pathlib import Path
import aiofiles
import csv

logger = structlog.get_logger()

class ComplianceFramework(Enum):
    HIPAA = "hipaa"
    GDPR = "gdpr"
    SOC2 = "soc2"
    ISO27001 = "iso27001"
    PCI_DSS = "pci_dss"
    HITECH = "hitech"
    FDA_21_CFR_PART_11 = "fda_21_cfr_part_11"

class ComplianceStatus(Enum):
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    WARNING = "warning"
    UNKNOWN = "unknown"
    REMEDIATION_REQUIRED = "remediation_required"

class DataCategory(Enum):
    PHI = "phi"  # Protected Health Information
    PII = "pii"  # Personally Identifiable Information
    FINANCIAL = "financial"
    BIOMETRIC = "biometric"
    GENETIC = "genetic"
    BEHAVIORAL = "behavioral"

@dataclass
class DataProcessingActivity:
    """Data processing activity for compliance tracking."""
    activity_id: str
    user_id: str
    data_type: DataCategory
    operation: str  # create, read, update, delete, process
    purpose: str
    legal_basis: str
    data_subjects: List[str]
    timestamp: datetime
    retention_period: Optional[int] = None  # days
    consent_obtained: bool = False
    consent_id: Optional[str] = None
    cross_border_transfer: bool = False
    destination_country: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ComplianceViolation:
    """Compliance violation record."""
    violation_id: str
    framework: ComplianceFramework
    control_id: str
    severity: str
    description: str
    user_id: Optional[str]
    timestamp: datetime
    remediation_steps: List[str]
    status: str = "open"
    resolved_at: Optional[datetime] = None
    evidence: List[str] = field(default_factory=list)

@dataclass
class ConsentRecord:
    """User consent record for GDPR compliance."""
    consent_id: str
    user_id: str
    purpose: str
    data_categories: List[DataCategory]
    granted: bool
    timestamp: datetime
    expires_at: Optional[datetime] = None
    withdrawn_at: Optional[datetime] = None
    version: str = "1.0"
    legal_basis: str = "consent"
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class DataRetentionPolicy:
    """Data retention policy definition."""
    policy_id: str
    data_category: DataCategory
    retention_period_days: int
    legal_basis: str
    auto_delete: bool = True
    notification_before_days: int = 30
    exceptions: List[str] = field(default_factory=list)

class HIPAACompliance:
    """HIPAA compliance monitoring and enforcement."""
    
    def __init__(self):
        self.access_logs = deque(maxlen=100000)
        self.phi_access_patterns = defaultdict(list)
        self.security_incidents = []
        
        # HIPAA controls mapping
        self.hipaa_controls = {
            "164.308": "Administrative Safeguards",
            "164.310": "Physical Safeguards", 
            "164.312": "Technical Safeguards",
            "164.314": "Organizational Requirements",
            "164.316": "Policies and Procedures"
        }
    
    async def log_phi_access(
        self, 
        user_id: str, 
        patient_id: str, 
        operation: str,
        purpose: str,
        metadata: Dict[str, Any] = None
    ):
        """Log PHI access for audit trail."""
        access_record = {
            'timestamp': datetime.utcnow(),
            'user_id': user_id,
            'patient_id': patient_id,
            'operation': operation,
            'purpose': purpose,
            'ip_address': metadata.get('ip_address') if metadata else None,
            'user_agent': metadata.get('user_agent') if metadata else None,
            'session_id': metadata.get('session_id') if metadata else None
        }
        
        self.access_logs.append(access_record)
        self.phi_access_patterns[user_id].append(access_record)
        
        # Check for unusual access patterns
        await self._check_unusual_access_patterns(user_id)
    
    async def _check_unusual_access_patterns(self, user_id: str):
        """Check for unusual PHI access patterns."""
        user_accesses = self.phi_access_patterns[user_id]
        
        if len(user_accesses) < 10:
            return
        
        # Check for bulk access (many patients in short time)
        recent_accesses = [a for a in user_accesses 
                          if (datetime.utcnow() - a['timestamp']).seconds < 3600]
        
        if len(recent_accesses) > 50:  # More than 50 accesses in 1 hour
            await self._create_security_incident(
                "Unusual PHI Access Pattern",
                f"User {user_id} accessed {len(recent_accesses)} patient records in 1 hour",
                user_id
            )
    
    async def _create_security_incident(self, title: str, description: str, user_id: str):
        """Create security incident record."""
        incident = {
            'incident_id': f"SEC_{int(datetime.utcnow().timestamp())}",
            'title': title,
            'description': description,
            'user_id': user_id,
            'timestamp': datetime.utcnow(),
            'status': 'open',
            'severity': 'medium'
        }
        
        self.security_incidents.append(incident)
        logger.warning("HIPAA security incident created", incident=incident)
    
    async def generate_hipaa_audit_report(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Any]:
        """Generate HIPAA audit report."""
        
        # Filter access logs by date range
        filtered_logs = [
            log for log in self.access_logs
            if start_date <= log['timestamp'] <= end_date
        ]
        
        # Calculate statistics
        total_accesses = len(filtered_logs)
        unique_users = len(set(log['user_id'] for log in filtered_logs))
        unique_patients = len(set(log['patient_id'] for log in filtered_logs))
        
        # Access by operation type
        operations = defaultdict(int)
        for log in filtered_logs:
            operations[log['operation']] += 1
        
        # Access by user
        user_accesses = defaultdict(int)
        for log in filtered_logs:
            user_accesses[log['user_id']] += 1
        
        return {
            'report_period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'summary': {
                'total_phi_accesses': total_accesses,
                'unique_users': unique_users,
                'unique_patients_accessed': unique_patients,
                'security_incidents': len(self.security_incidents)
            },
            'access_by_operation': dict(operations),
            'top_users_by_access': dict(sorted(user_accesses.items(), 
                                             key=lambda x: x[1], reverse=True)[:10]),
            'security_incidents': self.security_incidents,
            'compliance_status': 'compliant' if len(self.security_incidents) == 0 else 'review_required'
        }

class GDPRCompliance:
    """GDPR compliance monitoring and enforcement."""
    
    def __init__(self):
        self.consent_records = {}
        self.data_processing_activities = deque(maxlen=100000)
        self.data_subject_requests = []
        self.breach_notifications = []
        
        # GDPR rights
        self.gdpr_rights = [
            'right_to_information',
            'right_of_access',
            'right_to_rectification',
            'right_to_erasure',
            'right_to_restrict_processing',
            'right_to_data_portability',
            'right_to_object',
            'rights_related_to_automated_decision_making'
        ]
    
    async def record_consent(self, consent: ConsentRecord):
        """Record user consent for GDPR compliance."""
        self.consent_records[consent.consent_id] = consent
        
        logger.info(
            "GDPR consent recorded",
            consent_id=consent.consent_id,
            user_id=consent.user_id,
            purpose=consent.purpose,
            granted=consent.granted
        )
    
    async def withdraw_consent(self, consent_id: str, user_id: str):
        """Withdraw user consent."""
        if consent_id in self.consent_records:
            consent = self.consent_records[consent_id]
            if consent.user_id == user_id:
                consent.withdrawn_at = datetime.utcnow()
                consent.granted = False
                
                # Trigger data processing review
                await self._review_data_processing_after_withdrawal(user_id, consent.purpose)
                
                logger.info(
                    "GDPR consent withdrawn",
                    consent_id=consent_id,
                    user_id=user_id
                )
    
    async def _review_data_processing_after_withdrawal(self, user_id: str, purpose: str):
        """Review data processing activities after consent withdrawal."""
        # Find related processing activities
        related_activities = [
            activity for activity in self.data_processing_activities
            if activity.user_id == user_id and activity.purpose == purpose
        ]
        
        # Create tasks for data deletion/anonymization
        for activity in related_activities:
            logger.info(
                "Data processing review required after consent withdrawal",
                user_id=user_id,
                activity_id=activity.activity_id,
                purpose=purpose
            )
    
    async def log_data_processing(self, activity: DataProcessingActivity):
        """Log data processing activity."""
        self.data_processing_activities.append(activity)
        
        # Check consent validity
        await self._validate_processing_consent(activity)
    
    async def _validate_processing_consent(self, activity: DataProcessingActivity):
        """Validate that processing has valid consent or legal basis."""
        if activity.legal_basis == "consent":
            if not activity.consent_obtained or not activity.consent_id:
                logger.warning(
                    "GDPR violation: Processing without valid consent",
                    activity_id=activity.activity_id,
                    user_id=activity.user_id
                )
                return False
            
            # Check if consent is still valid
            consent = self.consent_records.get(activity.consent_id)
            if not consent or not consent.granted or consent.withdrawn_at:
                logger.warning(
                    "GDPR violation: Processing with invalid/withdrawn consent",
                    activity_id=activity.activity_id,
                    consent_id=activity.consent_id
                )
                return False
        
        return True
    
    async def handle_data_subject_request(
        self, 
        user_id: str, 
        request_type: str, 
        details: Dict[str, Any]
    ) -> str:
        """Handle data subject rights requests."""
        request_id = f"DSR_{int(datetime.utcnow().timestamp())}"
        
        request = {
            'request_id': request_id,
            'user_id': user_id,
            'request_type': request_type,
            'details': details,
            'timestamp': datetime.utcnow(),
            'status': 'pending',
            'due_date': datetime.utcnow() + timedelta(days=30)  # GDPR 30-day requirement
        }
        
        self.data_subject_requests.append(request)
        
        # Process specific request types
        if request_type == 'right_of_access':
            await self._process_access_request(request)
        elif request_type == 'right_to_erasure':
            await self._process_erasure_request(request)
        elif request_type == 'right_to_data_portability':
            await self._process_portability_request(request)
        
        logger.info(
            "GDPR data subject request received",
            request_id=request_id,
            user_id=user_id,
            request_type=request_type
        )
        
        return request_id
    
    async def _process_access_request(self, request: Dict[str, Any]):
        """Process right of access request."""
        user_id = request['user_id']
        
        # Collect all data for the user
        user_data = {
            'personal_data': await self._collect_personal_data(user_id),
            'processing_activities': [
                asdict(activity) for activity in self.data_processing_activities
                if activity.user_id == user_id
            ],
            'consent_records': [
                asdict(consent) for consent in self.consent_records.values()
                if consent.user_id == user_id
            ]
        }
        
        # Store the response (in production, would be securely delivered to user)
        request['response_data'] = user_data
        request['status'] = 'completed'
    
    async def _collect_personal_data(self, user_id: str) -> Dict[str, Any]:
        """Collect all personal data for a user."""
        # This would query all systems and databases
        # For now, return a placeholder
        return {
            'user_profile': f"Profile data for {user_id}",
            'medical_records': f"Medical data for {user_id}",
            'usage_analytics': f"Usage data for {user_id}"
        }
    
    async def generate_gdpr_compliance_report(self) -> Dict[str, Any]:
        """Generate GDPR compliance report."""
        total_consents = len(self.consent_records)
        active_consents = len([c for c in self.consent_records.values() if c.granted])
        withdrawn_consents = len([c for c in self.consent_records.values() if c.withdrawn_at])
        
        # Data subject requests statistics
        dsr_stats = defaultdict(int)
        for request in self.data_subject_requests:
            dsr_stats[request['request_type']] += 1
        
        # Processing activities by legal basis
        legal_basis_stats = defaultdict(int)
        for activity in self.data_processing_activities:
            legal_basis_stats[activity.legal_basis] += 1
        
        return {
            'consent_management': {
                'total_consents': total_consents,
                'active_consents': active_consents,
                'withdrawn_consents': withdrawn_consents,
                'consent_rate': active_consents / total_consents if total_consents > 0 else 0
            },
            'data_subject_requests': {
                'total_requests': len(self.data_subject_requests),
                'by_type': dict(dsr_stats),
                'pending_requests': len([r for r in self.data_subject_requests if r['status'] == 'pending']),
                'overdue_requests': len([
                    r for r in self.data_subject_requests 
                    if r['status'] == 'pending' and r['due_date'] < datetime.utcnow()
                ])
            },
            'data_processing': {
                'total_activities': len(self.data_processing_activities),
                'by_legal_basis': dict(legal_basis_stats)
            },
            'breach_notifications': len(self.breach_notifications)
        }

class ComplianceAutomation:
    """Main compliance automation system."""
    
    def __init__(self):
        self.hipaa = HIPAACompliance()
        self.gdpr = GDPRCompliance()
        
        # Data retention policies
        self.retention_policies = {}
        
        # Compliance monitoring
        self.compliance_checks = {}
        self.violations = []
        
        # Initialize default retention policies
        self._initialize_retention_policies()
    
    def _initialize_retention_policies(self):
        """Initialize default data retention policies."""
        self.retention_policies = {
            DataCategory.PHI: DataRetentionPolicy(
                policy_id="phi_retention",
                data_category=DataCategory.PHI,
                retention_period_days=2555,  # 7 years for medical records
                legal_basis="HIPAA requirement",
                auto_delete=False,  # Medical records need manual review
                notification_before_days=90
            ),
            DataCategory.PII: DataRetentionPolicy(
                policy_id="pii_retention",
                data_category=DataCategory.PII,
                retention_period_days=1095,  # 3 years
                legal_basis="Business requirement",
                auto_delete=True,
                notification_before_days=30
            ),
            DataCategory.BEHAVIORAL: DataRetentionPolicy(
                policy_id="behavioral_retention",
                data_category=DataCategory.BEHAVIORAL,
                retention_period_days=365,  # 1 year
                legal_basis="Analytics purposes",
                auto_delete=True,
                notification_before_days=30
            )
        }
    
    async def check_compliance_status(self, framework: ComplianceFramework) -> ComplianceStatus:
        """Check overall compliance status for a framework."""
        
        if framework == ComplianceFramework.HIPAA:
            return await self._check_hipaa_compliance()
        elif framework == ComplianceFramework.GDPR:
            return await self._check_gdpr_compliance()
        else:
            return ComplianceStatus.UNKNOWN
    
    async def _check_hipaa_compliance(self) -> ComplianceStatus:
        """Check HIPAA compliance status."""
        # Check for open security incidents
        open_incidents = [i for i in self.hipaa.security_incidents if i['status'] == 'open']
        
        if len(open_incidents) > 0:
            return ComplianceStatus.REMEDIATION_REQUIRED
        
        # Check access log completeness
        if len(self.hipaa.access_logs) == 0:
            return ComplianceStatus.WARNING
        
        return ComplianceStatus.COMPLIANT
    
    async def _check_gdpr_compliance(self) -> ComplianceStatus:
        """Check GDPR compliance status."""
        # Check for overdue data subject requests
        overdue_requests = [
            r for r in self.gdpr.data_subject_requests
            if r['status'] == 'pending' and r['due_date'] < datetime.utcnow()
        ]
        
        if len(overdue_requests) > 0:
            return ComplianceStatus.NON_COMPLIANT
        
        # Check consent validity
        total_processing = len(self.gdpr.data_processing_activities)
        consent_based = len([
            a for a in self.gdpr.data_processing_activities
            if a.legal_basis == 'consent' and a.consent_obtained
        ])
        
        if total_processing > 0 and consent_based / total_processing < 0.8:
            return ComplianceStatus.WARNING
        
        return ComplianceStatus.COMPLIANT
    
    async def run_automated_compliance_checks(self):
        """Run automated compliance checks."""
        
        # Check data retention
        await self._check_data_retention()
        
        # Check consent expiration
        await self._check_consent_expiration()
        
        # Check for data minimization
        await self._check_data_minimization()
        
        # Generate compliance violations if needed
        await self._generate_compliance_violations()
    
    async def _check_data_retention(self):
        """Check data retention compliance."""
        current_time = datetime.utcnow()
        
        for activity in self.gdpr.data_processing_activities:
            if activity.retention_period:
                retention_deadline = activity.timestamp + timedelta(days=activity.retention_period)
                
                if current_time > retention_deadline:
                    # Data should be deleted
                    logger.warning(
                        "Data retention violation",
                        activity_id=activity.activity_id,
                        retention_deadline=retention_deadline
                    )
    
    async def _check_consent_expiration(self):
        """Check for expired consents."""
        current_time = datetime.utcnow()
        
        for consent in self.gdpr.consent_records.values():
            if consent.expires_at and current_time > consent.expires_at and consent.granted:
                logger.warning(
                    "Expired consent detected",
                    consent_id=consent.consent_id,
                    user_id=consent.user_id,
                    expires_at=consent.expires_at
                )
    
    async def _check_data_minimization(self):
        """Check data minimization principle compliance."""
        # This would analyze data usage patterns to ensure only necessary data is collected
        pass
    
    async def _generate_compliance_violations(self):
        """Generate compliance violation records."""
        # This would create formal violation records based on detected issues
        pass
    
    async def generate_comprehensive_compliance_report(self) -> Dict[str, Any]:
        """Generate comprehensive compliance report."""
        
        # Get individual framework reports
        hipaa_report = await self.hipaa.generate_hipaa_audit_report(
            datetime.utcnow() - timedelta(days=30),
            datetime.utcnow()
        )
        
        gdpr_report = await self.gdpr.generate_gdpr_compliance_report()
        
        # Overall compliance status
        compliance_status = {}
        for framework in ComplianceFramework:
            compliance_status[framework.value] = (await self.check_compliance_status(framework)).value
        
        return {
            'report_generated_at': datetime.utcnow().isoformat(),
            'compliance_status': compliance_status,
            'hipaa_report': hipaa_report,
            'gdpr_report': gdpr_report,
            'data_retention_policies': {
                k.value: asdict(v) for k, v in self.retention_policies.items()
            },
            'total_violations': len(self.violations),
            'recommendations': await self._generate_compliance_recommendations()
        }
    
    async def _generate_compliance_recommendations(self) -> List[str]:
        """Generate compliance improvement recommendations."""
        recommendations = []
        
        # Check HIPAA status
        hipaa_status = await self._check_hipaa_compliance()
        if hipaa_status != ComplianceStatus.COMPLIANT:
            recommendations.append("Review and resolve open HIPAA security incidents")
            recommendations.append("Implement additional PHI access monitoring")
        
        # Check GDPR status
        gdpr_status = await self._check_gdpr_compliance()
        if gdpr_status != ComplianceStatus.COMPLIANT:
            recommendations.append("Process overdue data subject requests within 30-day requirement")
            recommendations.append("Review consent collection processes")
        
        # General recommendations
        recommendations.extend([
            "Conduct regular compliance training for all staff",
            "Implement automated data retention policies",
            "Regular third-party compliance audits",
            "Update privacy policies and consent forms"
        ])
        
        return recommendations
    
    async def export_audit_trail(self, filename: str, format: str = "csv"):
        """Export audit trail for compliance purposes."""
        
        if format == "csv":
            await self._export_csv_audit_trail(filename)
        elif format == "json":
            await self._export_json_audit_trail(filename)
    
    async def _export_csv_audit_trail(self, filename: str):
        """Export audit trail as CSV."""
        
        audit_data = []
        
        # HIPAA access logs
        for log in self.hipaa.access_logs:
            audit_data.append({
                'timestamp': log['timestamp'].isoformat(),
                'type': 'phi_access',
                'user_id': log['user_id'],
                'patient_id': log['patient_id'],
                'operation': log['operation'],
                'purpose': log['purpose'],
                'ip_address': log.get('ip_address', ''),
                'session_id': log.get('session_id', '')
            })
        
        # GDPR processing activities
        for activity in self.gdpr.data_processing_activities:
            audit_data.append({
                'timestamp': activity.timestamp.isoformat(),
                'type': 'data_processing',
                'user_id': activity.user_id,
                'patient_id': '',
                'operation': activity.operation,
                'purpose': activity.purpose,
                'data_type': activity.data_type.value,
                'legal_basis': activity.legal_basis
            })
        
        # Write CSV file
        async with aiofiles.open(filename, 'w', newline='') as csvfile:
            if audit_data:
                fieldnames = audit_data[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                await writer.writeheader()
                for row in audit_data:
                    await writer.writerow(row)
    
    async def _export_json_audit_trail(self, filename: str):
        """Export audit trail as JSON."""
        
        audit_data = {
            'hipaa_access_logs': [
                {
                    **log,
                    'timestamp': log['timestamp'].isoformat()
                }
                for log in self.hipaa.access_logs
            ],
            'gdpr_processing_activities': [
                {
                    **asdict(activity),
                    'timestamp': activity.timestamp.isoformat(),
                    'data_type': activity.data_type.value
                }
                for activity in self.gdpr.data_processing_activities
            ],
            'export_timestamp': datetime.utcnow().isoformat()
        }
        
        async with aiofiles.open(filename, 'w') as jsonfile:
            await jsonfile.write(json.dumps(audit_data, indent=2))

# Global compliance automation instance
compliance_automation = ComplianceAutomation() 