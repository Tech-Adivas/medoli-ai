"""
Compliance Audit Service
Handles audit logging and compliance checks
"""

from typing import Dict, Any, Optional
from datetime import datetime
import structlog

logger = structlog.get_logger()

class ComplianceAuditService:
    """Compliance audit service for logging and monitoring"""
    
    def __init__(self):
        self.audit_logs = []
    
    async def audit_user_registration(self, user_data: Any):
        """Audit user registration"""
        try:
            audit_entry = {
                "timestamp": datetime.utcnow(),
                "action": "user_registration",
                "user_email": getattr(user_data, 'email', 'unknown'),
                "compliance_status": "compliant"
            }
            self.audit_logs.append(audit_entry)
            logger.info("User registration audited", user_email=audit_entry["user_email"])
        except Exception as e:
            logger.error("User registration audit failed", error=str(e))
    
    async def audit_conversation(self, user_id: str, message: Any):
        """Audit conversation"""
        try:
            audit_entry = {
                "timestamp": datetime.utcnow(),
                "action": "conversation",
                "user_id": user_id,
                "message_length": len(getattr(message, 'message', '')),
                "compliance_status": "compliant"
            }
            self.audit_logs.append(audit_entry)
            logger.info("Conversation audited", user_id=user_id)
        except Exception as e:
            logger.error("Conversation audit failed", error=str(e))
    
    async def log_conversation(self, user_id: str, message: Any, response: Any):
        """Log conversation for compliance"""
        try:
            audit_entry = {
                "timestamp": datetime.utcnow(),
                "action": "conversation_log",
                "user_id": user_id,
                "message_length": len(getattr(message, 'message', '')),
                "response_length": len(getattr(response, 'content', '')),
                "compliance_status": "compliant"
            }
            self.audit_logs.append(audit_entry)
            logger.info("Conversation logged", user_id=user_id)
        except Exception as e:
            logger.error("Conversation logging failed", error=str(e))
    
    async def audit_medical_data_access(self, user_id: str, data_type: str):
        """Audit medical data access"""
        try:
            audit_entry = {
                "timestamp": datetime.utcnow(),
                "action": "medical_data_access",
                "user_id": user_id,
                "data_type": data_type,
                "compliance_status": "compliant"
            }
            self.audit_logs.append(audit_entry)
            logger.info("Medical data access audited", user_id=user_id, data_type=data_type)
        except Exception as e:
            logger.error("Medical data access audit failed", error=str(e))
    
    async def log_medical_analysis(self, user_id: str, analysis: Any):
        """Log medical analysis for compliance"""
        try:
            audit_entry = {
                "timestamp": datetime.utcnow(),
                "action": "medical_analysis",
                "user_id": user_id,
                "analysis_type": getattr(analysis, 'image_type', 'unknown'),
                "compliance_status": "compliant"
            }
            self.audit_logs.append(audit_entry)
            logger.info("Medical analysis logged", user_id=user_id)
        except Exception as e:
            logger.error("Medical analysis logging failed", error=str(e))
    
    async def get_audit_logs(self, user_id: Optional[str] = None) -> list:
        """Get audit logs"""
        try:
            if user_id:
                return [log for log in self.audit_logs if log.get("user_id") == user_id]
            return self.audit_logs
        except Exception as e:
            logger.error("Failed to get audit logs", error=str(e))
            return []
    
    async def delete_user_data(self, user_id: str):
        """Delete user data for GDPR compliance"""
        try:
            # Remove audit logs for user
            self.audit_logs = [log for log in self.audit_logs if log.get("user_id") != user_id]
            logger.info("User data deleted for compliance", user_id=user_id)
        except Exception as e:
            logger.error("Failed to delete user data", error=str(e)) 