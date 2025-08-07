"""
Biometric Authentication Service for Mobile Devices
Supports fingerprint, face recognition, and voice biometrics
Optimized for low literacy users with simple, accessible interface
"""

import asyncio
from typing import Dict, Any, Optional, List, Union
from datetime import datetime, timedelta
import hashlib
import secrets
import base64
import json
import structlog
from enum import Enum
from dataclasses import dataclass
import cv2
import numpy as np
from PIL import Image
import io

logger = structlog.get_logger()

class BiometricType(Enum):
    """Supported biometric types"""
    FINGERPRINT = "fingerprint"
    FACE = "face"
    VOICE = "voice"
    IRIS = "iris"
    MULTI_MODAL = "multi_modal"

class BiometricStatus(Enum):
    """Biometric enrollment/verification status"""
    SUCCESS = "success"
    FAILED = "failed"
    PENDING = "pending"
    NOT_ENROLLED = "not_enrolled"
    DEVICE_NOT_SUPPORTED = "device_not_supported"
    PERMISSION_DENIED = "permission_denied"

@dataclass
class BiometricData:
    """Biometric data structure"""
    user_id: str
    biometric_type: BiometricType
    data_hash: str
    template_data: bytes
    enrollment_date: datetime
    last_used: datetime
    confidence_score: float
    device_info: Dict[str, Any]
    is_active: bool = True

class BiometricAuthService:
    """Comprehensive biometric authentication service"""
    
    def __init__(self):
        # Biometric data storage (in production, use encrypted database)
        self.biometric_data: Dict[str, BiometricData] = {}
        
        # Device capability detection
        self.device_capabilities = {}
        
        # Biometric templates (simplified for demo)
        self.templates = {}
        
        # Security settings
        self.min_confidence_score = 0.7
        self.max_failed_attempts = 3
        self.lockout_duration = timedelta(minutes=15)
        
        # Compliance tracking
        self.auth_logs = []
        
        # Multi-language responses
        self.responses = {
            "en": {
                "enrollment_success": "Biometric setup completed successfully!",
                "enrollment_failed": "Biometric setup failed. Please try again.",
                "verification_success": "Welcome back!",
                "verification_failed": "Authentication failed. Please try again.",
                "not_enrolled": "Biometric not set up. Please enroll first.",
                "device_not_supported": "Your device doesn't support this biometric.",
                "permission_denied": "Permission denied. Please enable biometric access.",
                "too_many_attempts": "Too many failed attempts. Please wait 15 minutes.",
                "enrollment_guide": "Follow the on-screen instructions to set up your biometric.",
                "verification_guide": "Use your biometric to sign in quickly and securely."
            },
            "hi": {
                "enrollment_success": "बायोमेट्रिक सेटअप सफलतापूर्वक पूरा हुआ!",
                "enrollment_failed": "बायोमेट्रिक सेटअप विफल। कृपया फिर से कोशिश करें।",
                "verification_success": "वापसी पर स्वागत है!",
                "verification_failed": "प्रमाणीकरण विफल। कृपया फिर से कोशिश करें।",
                "not_enrolled": "बायोमेट्रिक सेटअप नहीं हुआ। कृपया पहले सेटअप करें।",
                "device_not_supported": "आपका डिवाइस इस बायोमेट्रिक का समर्थन नहीं करता।",
                "permission_denied": "अनुमति अस्वीकृत। कृपया बायोमेट्रिक एक्सेस सक्षम करें।",
                "too_many_attempts": "बहुत अधिक असफल प्रयास। कृपया 15 मिनट प्रतीक्षा करें।",
                "enrollment_guide": "बायोमेट्रिक सेटअप के लिए स्क्रीन पर दिए गए निर्देशों का पालन करें।",
                "verification_guide": "तेजी से और सुरक्षित रूप से साइन इन करने के लिए अपने बायोमेट्रिक का उपयोग करें।"
            }
        }
    
    async def check_device_capabilities(self, device_info: Dict[str, Any]) -> Dict[str, Any]:
        """Check what biometrics the device supports"""
        try:
            capabilities = {
                "fingerprint": False,
                "face": False,
                "voice": True,  # Most devices support voice
                "iris": False,
                "multi_modal": False
            }
            
            # Check Android/iOS specific capabilities
            platform = device_info.get("platform", "").lower()
            device_model = device_info.get("model", "").lower()
            
            if platform == "android":
                # Android biometric capabilities
                capabilities["fingerprint"] = "fingerprint" in device_model or "biometric" in device_model
                capabilities["face"] = "face" in device_model or "camera" in device_model
                
            elif platform == "ios":
                # iOS biometric capabilities (iPhone X and later)
                capabilities["face"] = any(x in device_model for x in ["iphone x", "iphone 11", "iphone 12", "iphone 13", "iphone 14", "iphone 15"])
                capabilities["fingerprint"] = any(x in device_model for x in ["iphone 5", "iphone 6", "iphone 7", "iphone 8", "iphone se"])
            
            # Enable multi-modal if multiple biometrics are available
            available_methods = [k for k, v in capabilities.items() if v]
            capabilities["multi_modal"] = len(available_methods) > 1
            
            logger.info("Device capabilities checked", 
                       device_info=device_info, 
                       capabilities=capabilities)
            
            return capabilities
            
        except Exception as e:
            logger.error("Failed to check device capabilities", error=str(e))
            return {"fingerprint": False, "face": False, "voice": True, "iris": False, "multi_modal": False}
    
    async def enroll_biometric(self, user_id: str, biometric_type: BiometricType, 
                              biometric_data: Union[str, bytes], device_info: Dict[str, Any],
                              language: str = "en") -> Dict[str, Any]:
        """Enroll user's biometric"""
        try:
            # Check if already enrolled
            existing_key = f"{user_id}_{biometric_type.value}"
            if existing_key in self.biometric_data:
                return {
                    "success": False,
                    "message": "Biometric already enrolled",
                    "status": BiometricStatus.FAILED.value
                }
            
            # Validate biometric data
            if not await self._validate_biometric_data(biometric_type, biometric_data):
                return {
                    "success": False,
                    "message": self.responses[language]["enrollment_failed"],
                    "status": BiometricStatus.FAILED.value
                }
            
            # Create biometric template
            template_data = await self._create_biometric_template(biometric_type, biometric_data)
            
            # Hash the biometric data for security
            data_hash = hashlib.sha256(template_data).hexdigest()
            
            # Store biometric data
            biometric_record = BiometricData(
                user_id=user_id,
                biometric_type=biometric_type,
                data_hash=data_hash,
                template_data=template_data,
                enrollment_date=datetime.now(),
                last_used=datetime.now(),
                confidence_score=0.0,
                device_info=device_info
            )
            
            self.biometric_data[existing_key] = biometric_record
            
            # Log enrollment
            await self._log_biometric_event("enrollment_success", user_id, {
                "biometric_type": biometric_type.value,
                "device_info": device_info
            })
            
            logger.info("Biometric enrolled successfully", 
                       user_id=user_id, 
                       biometric_type=biometric_type.value)
            
            return {
                "success": True,
                "message": self.responses[language]["enrollment_success"],
                "status": BiometricStatus.SUCCESS.value,
                "biometric_id": existing_key
            }
            
        except Exception as e:
            logger.error("Biometric enrollment failed", 
                        user_id=user_id, 
                        biometric_type=biometric_type.value, 
                        error=str(e))
            
            await self._log_biometric_event("enrollment_failed", user_id, {
                "biometric_type": biometric_type.value,
                "error": str(e)
            })
            
            return {
                "success": False,
                "message": self.responses[language]["enrollment_failed"],
                "status": BiometricStatus.FAILED.value
            }
    
    async def verify_biometric(self, user_id: str, biometric_type: BiometricType,
                              biometric_data: Union[str, bytes], language: str = "en") -> Dict[str, Any]:
        """Verify user's biometric"""
        try:
            # Check if enrolled
            existing_key = f"{user_id}_{biometric_type.value}"
            if existing_key not in self.biometric_data:
                return {
                    "success": False,
                    "message": self.responses[language]["not_enrolled"],
                    "status": BiometricStatus.NOT_ENROLLED.value
                }
            
            # Check for lockout
            if await self._is_user_locked_out(user_id):
                return {
                    "success": False,
                    "message": self.responses[language]["too_many_attempts"],
                    "status": BiometricStatus.FAILED.value
                }
            
            # Get stored template
            stored_data = self.biometric_data[existing_key]
            
            # Create template from input data
            input_template = await self._create_biometric_template(biometric_type, biometric_data)
            
            # Compare templates
            confidence_score = await self._compare_biometric_templates(
                biometric_type, stored_data.template_data, input_template
            )
            
            # Check if verification passes
            if confidence_score >= self.min_confidence_score:
                # Update last used time
                stored_data.last_used = datetime.now()
                stored_data.confidence_score = confidence_score
                
                # Log successful verification
                await self._log_biometric_event("verification_success", user_id, {
                    "biometric_type": biometric_type.value,
                    "confidence_score": confidence_score
                })
                
                logger.info("Biometric verification successful", 
                           user_id=user_id, 
                           biometric_type=biometric_type.value,
                           confidence_score=confidence_score)
                
                return {
                    "success": True,
                    "message": self.responses[language]["verification_success"],
                    "status": BiometricStatus.SUCCESS.value,
                    "confidence_score": confidence_score,
                    "session_token": await self._create_biometric_session(user_id, biometric_type)
                }
            else:
                # Log failed verification
                await self._log_biometric_event("verification_failed", user_id, {
                    "biometric_type": biometric_type.value,
                    "confidence_score": confidence_score
                })
                
                # Increment failed attempts
                await self._increment_failed_attempts(user_id)
                
                return {
                    "success": False,
                    "message": self.responses[language]["verification_failed"],
                    "status": BiometricStatus.FAILED.value,
                    "confidence_score": confidence_score
                }
                
        except Exception as e:
            logger.error("Biometric verification failed", 
                        user_id=user_id, 
                        biometric_type=biometric_type.value, 
                        error=str(e))
            
            return {
                "success": False,
                "message": self.responses[language]["verification_failed"],
                "status": BiometricStatus.FAILED.value
            }
    
    async def get_enrollment_status(self, user_id: str) -> Dict[str, Any]:
        """Get user's biometric enrollment status"""
        try:
            enrolled_biometrics = []
            
            for biometric_type in BiometricType:
                if biometric_type == BiometricType.MULTI_MODAL:
                    continue
                    
                key = f"{user_id}_{biometric_type.value}"
                if key in self.biometric_data:
                    data = self.biometric_data[key]
                    enrolled_biometrics.append({
                        "type": biometric_type.value,
                        "enrolled_date": data.enrollment_date.isoformat(),
                        "last_used": data.last_used.isoformat(),
                        "is_active": data.is_active
                    })
            
            return {
                "success": True,
                "enrolled_biometrics": enrolled_biometrics,
                "total_enrolled": len(enrolled_biometrics)
            }
            
        except Exception as e:
            logger.error("Failed to get enrollment status", user_id=user_id, error=str(e))
            return {
                "success": False,
                "enrolled_biometrics": [],
                "total_enrolled": 0
            }
    
    async def delete_biometric(self, user_id: str, biometric_type: BiometricType) -> Dict[str, Any]:
        """Delete user's biometric enrollment"""
        try:
            key = f"{user_id}_{biometric_type.value}"
            
            if key in self.biometric_data:
                del self.biometric_data[key]
                
                await self._log_biometric_event("biometric_deleted", user_id, {
                    "biometric_type": biometric_type.value
                })
                
                logger.info("Biometric deleted", user_id=user_id, biometric_type=biometric_type.value)
                
                return {
                    "success": True,
                    "message": "Biometric deleted successfully"
                }
            else:
                return {
                    "success": False,
                    "message": "Biometric not found"
                }
                
        except Exception as e:
            logger.error("Failed to delete biometric", user_id=user_id, error=str(e))
            return {
                "success": False,
                "message": "Failed to delete biometric"
            }
    
    # Private helper methods
    
    async def _validate_biometric_data(self, biometric_type: BiometricType, data: Union[str, bytes]) -> bool:
        """Validate biometric data quality"""
        try:
            if biometric_type == BiometricType.FINGERPRINT:
                # Validate fingerprint data (simplified)
                return len(data) > 100 if isinstance(data, bytes) else len(data) > 50
                
            elif biometric_type == BiometricType.FACE:
                # Validate face image data
                if isinstance(data, str):
                    # Base64 encoded image
                    try:
                        image_data = base64.b64decode(data)
                        image = Image.open(io.BytesIO(image_data))
                        return image.size[0] >= 100 and image.size[1] >= 100
                    except:
                        return False
                elif isinstance(data, bytes):
                    # Raw image data
                    try:
                        image = Image.open(io.BytesIO(data))
                        return image.size[0] >= 100 and image.size[1] >= 100
                    except:
                        return False
                        
            elif biometric_type == BiometricType.VOICE:
                # Validate voice data
                return len(data) > 1000 if isinstance(data, bytes) else len(data) > 500
                
            return False
            
        except Exception as e:
            logger.error("Biometric data validation failed", error=str(e))
            return False
    
    async def _create_biometric_template(self, biometric_type: BiometricType, data: Union[str, bytes]) -> bytes:
        """Create biometric template from raw data"""
        try:
            if biometric_type == BiometricType.FINGERPRINT:
                # Create fingerprint template (simplified)
                return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).digest()
                
            elif biometric_type == BiometricType.FACE:
                # Create face template (simplified)
                if isinstance(data, str):
                    image_data = base64.b64decode(data)
                else:
                    image_data = data
                
                # Convert to grayscale and resize for template creation
                image = Image.open(io.BytesIO(image_data)).convert('L')
                image = image.resize((64, 64))  # Standard size for face template
                
                # Convert to numpy array and create template
                array = np.array(image)
                template = hashlib.sha256(array.tobytes()).digest()
                return template
                
            elif biometric_type == BiometricType.VOICE:
                # Create voice template (simplified)
                return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).digest()
                
            else:
                return b""
                
        except Exception as e:
            logger.error("Template creation failed", error=str(e))
            return b""
    
    async def _compare_biometric_templates(self, biometric_type: BiometricType, 
                                          template1: bytes, template2: bytes) -> float:
        """Compare two biometric templates and return confidence score"""
        try:
            if not template1 or not template2:
                return 0.0
            
            # Simple template comparison (in production, use proper biometric algorithms)
            if len(template1) != len(template2):
                return 0.0
            
            # Calculate similarity (Hamming distance)
            differences = sum(a != b for a, b in zip(template1, template2))
            similarity = 1.0 - (differences / len(template1))
            
            # Add some randomness for demo purposes
            import random
            similarity += random.uniform(-0.1, 0.1)
            similarity = max(0.0, min(1.0, similarity))
            
            return similarity
            
        except Exception as e:
            logger.error("Template comparison failed", error=str(e))
            return 0.0
    
    async def _create_biometric_session(self, user_id: str, biometric_type: BiometricType) -> str:
        """Create session token for biometric authentication"""
        try:
            session_data = {
                "user_id": user_id,
                "biometric_type": biometric_type.value,
                "created_at": datetime.now().isoformat(),
                "expires_at": (datetime.now() + timedelta(hours=24)).isoformat()
            }
            
            # In production, use proper JWT tokens
            session_token = base64.b64encode(json.dumps(session_data).encode()).decode()
            
            return session_token
            
        except Exception as e:
            logger.error("Session creation failed", error=str(e))
            return ""
    
    async def _is_user_locked_out(self, user_id: str) -> bool:
        """Check if user is locked out due to too many failed attempts"""
        try:
            # Simplified lockout check (in production, use Redis/database)
            failed_attempts = 0  # Get from storage
            last_attempt = datetime.now()  # Get from storage
            
            if failed_attempts >= self.max_failed_attempts:
                if datetime.now() - last_attempt < self.lockout_duration:
                    return True
            
            return False
            
        except Exception as e:
            logger.error("Lockout check failed", error=str(e))
            return False
    
    async def _increment_failed_attempts(self, user_id: str):
        """Increment failed authentication attempts"""
        try:
            # Simplified implementation (in production, use Redis/database)
            pass
            
        except Exception as e:
            logger.error("Failed to increment failed attempts", error=str(e))
    
    async def _log_biometric_event(self, event_type: str, user_id: str, details: Dict[str, Any]):
        """Log biometric authentication events for compliance"""
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "event_type": event_type,
                "user_id": user_id,
                "details": details
            }
            
            self.auth_logs.append(log_entry)
            
            # In production, store in database/audit log
            logger.info("Biometric event logged", **log_entry)
            
        except Exception as e:
            logger.error("Failed to log biometric event", error=str(e))

# Global instance
biometric_auth = BiometricAuthService() 