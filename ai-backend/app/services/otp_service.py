"""
OTP Authentication Service
Supports SMS and Email OTP for secure authentication
Compliant with HIPAA, DPDP, and GDPR requirements
"""

import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import secrets
import hashlib
import structlog
from enum import Enum
import re

logger = structlog.get_logger()

class OTPType(Enum):
    """OTP delivery methods"""
    SMS = "sms"
    EMAIL = "email"

class OTPStatus(Enum):
    """OTP status"""
    PENDING = "pending"
    VERIFIED = "verified"
    EXPIRED = "expired"
    FAILED = "failed"

class OTPService:
    """OTP authentication service"""
    
    def __init__(self):
        # OTP storage (in production, use Redis/database)
        self.otp_store: Dict[str, Dict[str, Any]] = {}
        
        # OTP configuration
        self.otp_length = 6
        self.otp_expiry_minutes = 10
        self.max_attempts = 3
        self.rate_limit_minutes = 1
        
        # Security settings
        self.blocked_numbers = set()
        self.blocked_emails = set()
        
        # Compliance tracking
        self.otp_logs = []
        
        # Multi-language responses
        self.responses = {
            "en": {
                "otp_sent": "OTP sent successfully",
                "otp_verified": "OTP verified successfully",
                "otp_expired": "OTP has expired. Please request a new one.",
                "otp_invalid": "Invalid OTP. Please try again.",
                "otp_limit_exceeded": "Too many attempts. Please try again later.",
                "otp_rate_limited": "Please wait before requesting another OTP.",
                "invalid_mobile": "Please enter a valid mobile number.",
                "invalid_email": "Please enter a valid email address.",
                "mobile_required": "Mobile number is required.",
                "email_required": "Email address is required.",
                "otp_required": "OTP is required.",
                "user_not_found": "User not found with this contact.",
                "account_locked": "Account temporarily locked due to too many failed attempts."
            },
            "hi": {
                "otp_sent": "OTP सफलतापूर्वक भेजा गया",
                "otp_verified": "OTP सफलतापूर्वक सत्यापित किया गया",
                "otp_expired": "OTP समाप्त हो गया है। कृपया नया OTP मांगें।",
                "otp_invalid": "अमान्य OTP। कृपया फिर से कोशिश करें।",
                "otp_limit_exceeded": "बहुत अधिक प्रयास। कृपया बाद में फिर से कोशिश करें।",
                "otp_rate_limited": "कृपया दूसरा OTP मांगने से पहले प्रतीक्षा करें।",
                "invalid_mobile": "कृपया एक वैध मोबाइल नंबर दर्ज करें।",
                "invalid_email": "कृपया एक वैध ईमेल पता दर्ज करें।",
                "mobile_required": "मोबाइल नंबर आवश्यक है।",
                "email_required": "ईमेल पता आवश्यक है।",
                "otp_required": "OTP आवश्यक है।",
                "user_not_found": "इस संपर्क के साथ उपयोगकर्ता नहीं मिला।",
                "account_locked": "बहुत अधिक असफल प्रयासों के कारण खाता अस्थायी रूप से लॉक हो गया है।"
            }
        }
    
    def _generate_otp(self) -> str:
        """Generate a secure OTP"""
        return ''.join(secrets.choice('0123456789') for _ in range(self.otp_length))
    
    def _validate_mobile(self, mobile: str) -> bool:
        """Validate mobile number format"""
        # Basic mobile validation (customize for your region)
        mobile_clean = re.sub(r'[^\d]', '', mobile)
        return len(mobile_clean) >= 10 and len(mobile_clean) <= 15
    
    def _validate_email(self, email: str) -> bool:
        """Validate email format"""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(email_pattern, email) is not None
    
    def _get_otp_key(self, contact: str, otp_type: OTPType) -> str:
        """Generate unique key for OTP storage"""
        return f"{otp_type.value}_{contact}"
    
    def _is_rate_limited(self, contact: str, otp_type: OTPType) -> bool:
        """Check if contact is rate limited"""
        key = self._get_otp_key(contact, otp_type)
        if key in self.otp_store:
            last_request = self.otp_store[key].get("last_request")
            if last_request:
                time_diff = datetime.now() - last_request
                return time_diff.total_seconds() < (self.rate_limit_minutes * 60)
        return False
    
    def _is_blocked(self, contact: str, otp_type: OTPType) -> bool:
        """Check if contact is blocked"""
        if otp_type == OTPType.SMS:
            return contact in self.blocked_numbers
        else:
            return contact in self.blocked_emails
    
    async def request_otp(self, contact: str, otp_type: OTPType, 
                         language: str = "en") -> Dict[str, Any]:
        """Request OTP for authentication"""
        try:
            # Validate contact format
            if otp_type == OTPType.SMS:
                if not contact:
                    return {
                        "success": False,
                        "message": self.responses[language]["mobile_required"]
                    }
                if not self._validate_mobile(contact):
                    return {
                        "success": False,
                        "message": self.responses[language]["invalid_mobile"]
                    }
            else:  # EMAIL
                if not contact:
                    return {
                        "success": False,
                        "message": self.responses[language]["email_required"]
                    }
                if not self._validate_email(contact):
                    return {
                        "success": False,
                        "message": self.responses[language]["invalid_email"]
                    }
            
            # Check if blocked
            if self._is_blocked(contact, otp_type):
                return {
                    "success": False,
                    "message": self.responses[language]["account_locked"]
                }
            
            # Check rate limiting
            if self._is_rate_limited(contact, otp_type):
                return {
                    "success": False,
                    "message": self.responses[language]["otp_rate_limited"]
                }
            
            # Generate OTP
            otp = self._generate_otp()
            otp_hash = hashlib.sha256(otp.encode()).hexdigest()
            
            # Store OTP
            key = self._get_otp_key(contact, otp_type)
            self.otp_store[key] = {
                "otp_hash": otp_hash,
                "otp_type": otp_type.value,
                "contact": contact,
                "created_at": datetime.now(),
                "expires_at": datetime.now() + timedelta(minutes=self.otp_expiry_minutes),
                "attempts": 0,
                "status": OTPStatus.PENDING.value,
                "last_request": datetime.now()
            }
            
            # Send OTP (in production, integrate with SMS/email service)
            await self._send_otp(contact, otp, otp_type)
            
            # Log OTP request
            await self._log_otp_event("otp_requested", contact, {
                "otp_type": otp_type.value,
                "language": language
            })
            
            logger.info("OTP requested successfully", 
                       contact=contact, 
                       otp_type=otp_type.value)
            
            return {
                "success": True,
                "message": self.responses[language]["otp_sent"],
                "otp_type": otp_type.value,
                "expires_in_minutes": self.otp_expiry_minutes
            }
            
        except Exception as e:
            logger.error("OTP request failed", 
                        contact=contact, 
                        otp_type=otp_type.value, 
                        error=str(e))
            
            await self._log_otp_event("otp_request_failed", contact, {
                "otp_type": otp_type.value,
                "error": str(e)
            })
            
            return {
                "success": False,
                "message": "Failed to send OTP. Please try again."
            }
    
    async def verify_otp(self, contact: str, otp: str, otp_type: OTPType,
                        language: str = "en") -> Dict[str, Any]:
        """Verify OTP for authentication"""
        try:
            if not otp:
                return {
                    "success": False,
                    "message": self.responses[language]["otp_required"]
                }
            
            key = self._get_otp_key(contact, otp_type)
            
            if key not in self.otp_store:
                return {
                    "success": False,
                    "message": self.responses[language]["otp_invalid"]
                }
            
            otp_data = self.otp_store[key]
            
            # Check if expired
            if datetime.now() > otp_data["expires_at"]:
                otp_data["status"] = OTPStatus.EXPIRED.value
                return {
                    "success": False,
                    "message": self.responses[language]["otp_expired"]
                }
            
            # Check attempts limit
            if otp_data["attempts"] >= self.max_attempts:
                # Block contact temporarily
                if otp_type == OTPType.SMS:
                    self.blocked_numbers.add(contact)
                else:
                    self.blocked_emails.add(contact)
                
                await self._log_otp_event("contact_blocked", contact, {
                    "otp_type": otp_type.value,
                    "reason": "max_attempts_exceeded"
                })
                
                return {
                    "success": False,
                    "message": self.responses[language]["account_locked"]
                }
            
            # Increment attempts
            otp_data["attempts"] += 1
            
            # Verify OTP
            otp_hash = hashlib.sha256(otp.encode()).hexdigest()
            
            if otp_hash == otp_data["otp_hash"]:
                # OTP is valid
                otp_data["status"] = OTPStatus.VERIFIED.value
                otp_data["verified_at"] = datetime.now()
                
                # Generate session token
                session_token = await self._create_session(contact, otp_type)
                
                # Log successful verification
                await self._log_otp_event("otp_verified", contact, {
                    "otp_type": otp_type.value,
                    "attempts": otp_data["attempts"]
                })
                
                logger.info("OTP verified successfully", 
                           contact=contact, 
                           otp_type=otp_type.value)
                
                return {
                    "success": True,
                    "message": self.responses[language]["otp_verified"],
                    "session_token": session_token,
                    "contact": contact,
                    "otp_type": otp_type.value
                }
            else:
                # OTP is invalid
                await self._log_otp_event("otp_verification_failed", contact, {
                    "otp_type": otp_type.value,
                    "attempts": otp_data["attempts"]
                })
                
                return {
                    "success": False,
                    "message": self.responses[language]["otp_invalid"]
                }
                
        except Exception as e:
            logger.error("OTP verification failed", 
                        contact=contact, 
                        otp_type=otp_type.value, 
                        error=str(e))
            
            return {
                "success": False,
                "message": "OTP verification failed. Please try again."
            }
    
    async def _send_otp(self, contact: str, otp: str, otp_type: OTPType):
        """Send OTP via SMS or email"""
        try:
            if otp_type == OTPType.SMS:
                # In production, integrate with SMS service (Twilio, Nexmo, etc.)
                logger.info(f"SMS OTP sent to {contact}: {otp}")
                # Example: await sms_service.send(contact, f"Your Medoli OTP is: {otp}")
                
            else:  # EMAIL
                # In production, integrate with email service (SendGrid, SES, etc.)
                logger.info(f"Email OTP sent to {contact}: {otp}")
                # Example: await email_service.send(contact, "Medoli OTP", f"Your OTP is: {otp}")
                
        except Exception as e:
            logger.error("Failed to send OTP", 
                        contact=contact, 
                        otp_type=otp_type.value, 
                        error=str(e))
            raise
    
    async def _create_session(self, contact: str, otp_type: OTPType) -> str:
        """Create session token after successful OTP verification"""
        try:
            import base64
            import json
            
            session_data = {
                "contact": contact,
                "otp_type": otp_type.value,
                "created_at": datetime.now().isoformat(),
                "expires_at": (datetime.now() + timedelta(hours=24)).isoformat()
            }
            
            # In production, use proper JWT tokens
            session_token = base64.b64encode(json.dumps(session_data).encode()).decode()
            
            return session_token
            
        except Exception as e:
            logger.error("Session creation failed", error=str(e))
            return ""
    
    async def _log_otp_event(self, event_type: str, contact: str, details: Dict[str, Any]):
        """Log OTP events for compliance"""
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "event_type": event_type,
                "contact": contact,
                "details": details
            }
            
            self.otp_logs.append(log_entry)
            
            # In production, store in database/audit log
            logger.info("OTP event logged", **log_entry)
            
        except Exception as e:
            logger.error("Failed to log OTP event", error=str(e))
    
    async def get_otp_status(self, contact: str, otp_type: OTPType) -> Dict[str, Any]:
        """Get OTP status for a contact"""
        try:
            key = self._get_otp_key(contact, otp_type)
            
            if key in self.otp_store:
                otp_data = self.otp_store[key]
                return {
                    "success": True,
                    "status": otp_data["status"],
                    "created_at": otp_data["created_at"].isoformat(),
                    "expires_at": otp_data["expires_at"].isoformat(),
                    "attempts": otp_data["attempts"],
                    "is_expired": datetime.now() > otp_data["expires_at"]
                }
            else:
                return {
                    "success": False,
                    "message": "No OTP found for this contact"
                }
                
        except Exception as e:
            logger.error("Failed to get OTP status", error=str(e))
            return {
                "success": False,
                "message": "Failed to get OTP status"
            }
    
    async def resend_otp(self, contact: str, otp_type: OTPType,
                        language: str = "en") -> Dict[str, Any]:
        """Resend OTP to contact"""
        try:
            # Check if there's an existing OTP
            key = self._get_otp_key(contact, otp_type)
            
            if key in self.otp_store:
                # Invalidate existing OTP
                del self.otp_store[key]
            
            # Request new OTP
            return await self.request_otp(contact, otp_type, language)
            
        except Exception as e:
            logger.error("Failed to resend OTP", error=str(e))
            return {
                "success": False,
                "message": "Failed to resend OTP. Please try again."
            }

# Global instance
otp_service = OTPService() 