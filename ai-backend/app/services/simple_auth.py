"""
Simplified Authentication Service for Low Literacy Users
Voice-based login, simplified security, and accessibility compliance
"""

import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import hashlib
import secrets
import structlog
from enum import Enum

logger = structlog.get_logger()

class AuthMethod(Enum):
    """Authentication methods for low literacy users"""
    VOICE = "voice"
    PIN = "pin"
    PICTURE = "picture"
    EMERGENCY = "emergency"
    GUEST = "guest"
    FACE = "face"

class SimpleAuthService:
    """Simplified authentication for low literacy users"""
    
    def __init__(self):
        # Simple PIN codes (4-6 digits)
        self.pin_users = {}
        
        # Voice patterns (simplified)
        self.voice_users = {}
        
        # Picture-based authentication
        self.picture_users = {}
        
        # Emergency access
        self.emergency_codes = {
            "911": "emergency_access",
            "000": "emergency_access",
            "999": "emergency_access"
        }
        
        # Guest access (limited functionality)
        self.guest_sessions = {}
        
        # Compliance tracking
        self.auth_logs = []
        
        # Simple responses in multiple languages
        self.auth_responses = {
            "en": {
                "welcome": "Welcome! How would you like to sign in?",
                "voice_prompt": "Please say your name clearly.",
                "pin_prompt": "Please enter your 4-digit PIN.",
                "picture_prompt": "Please select your picture.",
                "emergency_prompt": "This is emergency access. Limited features available.",
                "guest_prompt": "You are using guest access. Some features may be limited.",
                "success": "Welcome! You are now signed in.",
                "failed": "Sorry, that didn't work. Please try again.",
                "help": "You can say: voice, PIN, picture, emergency, or guest.",
                "timeout": "Session timed out. Please sign in again.",
                "logout": "You have been signed out. Take care!"
            },
            "hi": {
                "welcome": "स्वागत है! आप कैसे साइन इन करना चाहते हैं?",
                "voice_prompt": "कृपया अपना नाम स्पष्ट रूप से बोलें।",
                "pin_prompt": "कृपया अपना 4-अंकीय PIN दर्ज करें।",
                "picture_prompt": "कृपया अपनी तस्वीर चुनें।",
                "emergency_prompt": "यह आपातकालीन पहुंच है। सीमित सुविधाएं उपलब्ध हैं।",
                "guest_prompt": "आप गेस्ट एक्सेस का उपयोग कर रहे हैं। कुछ सुविधाएं सीमित हो सकती हैं।",
                "success": "स्वागत है! आप अब साइन इन हैं।",
                "failed": "क्षमा करें, वह काम नहीं किया। कृपया फिर से कोशिश करें।",
                "help": "आप कह सकते हैं: आवाज, PIN, तस्वीर, आपातकाल, या गेस्ट।",
                "timeout": "सत्र समाप्त हो गया। कृपया फिर से साइन इन करें।",
                "logout": "आप साइन आउट हो गए हैं। अपना ध्यान रखें!"
            }
        }
    
    async def get_auth_options(self, language: str = "en") -> Dict[str, Any]:
        """Get available authentication options"""
        return {
            "options": [
                {
                    "id": "voice",
                    "icon": "🎤",
                    "text": "Voice" if language == "en" else "आवाज",
                    "description": "Say your name" if language == "en" else "अपना नाम बोलें",
                    "color": "#4CAF50"
                },
                {
                    "id": "pin",
                    "icon": "🔢",
                    "text": "PIN",
                    "description": "Enter 4-digit code" if language == "en" else "4-अंकीय कोड दर्ज करें",
                    "color": "#2196F3"
                },
                {
                    "id": "picture",
                    "icon": "🖼️",
                    "text": "Picture" if language == "en" else "तस्वीर",
                    "description": "Select your picture" if language == "en" else "अपनी तस्वीर चुनें",
                    "color": "#9C27B0"
                },
                {
                    "id": "emergency",
                    "icon": "🚨",
                    "text": "Emergency" if language == "en" else "आपातकाल",
                    "description": "Emergency access" if language == "en" else "आपातकालीन पहुंच",
                    "color": "#F44336"
                },
                {
                    "id": "guest",
                    "icon": "👤",
                    "text": "Guest" if language == "en" else "गेस्ट",
                    "description": "Limited access" if language == "en" else "सीमित पहुंच",
                    "color": "#607D8B"
                },
                {
                    "id": "face",
                    "icon": "👤",
                    "text": "Face" if language == "en" else "फेस",
                    "description": "Face recognition" if language == "en" else "फेस पहचान",
                    "color": "#607D8B"
                }
            ],
            "welcome_message": self.auth_responses[language]["welcome"],
            "help_message": self.auth_responses[language]["help"]
        }
    
    async def authenticate_voice(self, voice_data: str, language: str = "en") -> Dict[str, Any]:
        """Authenticate using voice"""
        try:
            # Simplified voice recognition (in production, use actual voice recognition)
            voice_text = await self._process_voice_input(voice_data)
            
            # Check against registered voice patterns
            user_id = await self._match_voice_pattern(voice_text)
            
            if user_id:
                session_token = await self._create_session(user_id, AuthMethod.VOICE)
                await self._log_auth_event("voice_success", user_id, {"method": "voice"})
                
                return {
                    "success": True,
                    "message": self.auth_responses[language]["success"],
                    "session_token": session_token,
                    "user_id": user_id,
                    "method": "voice"
                }
            else:
                await self._log_auth_event("voice_failed", "unknown", {"method": "voice"})
                return {
                    "success": False,
                    "message": self.auth_responses[language]["failed"],
                    "method": "voice"
                }
                
        except Exception as e:
            logger.error("Voice authentication failed", error=str(e))
            return {
                "success": False,
                "message": self.auth_responses[language]["failed"],
                "method": "voice"
            }
    
    async def authenticate_pin(self, pin: str, language: str = "en") -> Dict[str, Any]:
        """Authenticate using PIN"""
        try:
            # Validate PIN format
            if not pin.isdigit() or len(pin) < 4 or len(pin) > 6:
                return {
                    "success": False,
                    "message": "Invalid PIN format. Please enter 4-6 digits.",
                    "method": "pin"
                }
            
            # Check PIN against registered users
            user_id = self.pin_users.get(pin)
            
            if user_id:
                session_token = await self._create_session(user_id, AuthMethod.PIN)
                await self._log_auth_event("pin_success", user_id, {"method": "pin"})
                
                return {
                    "success": True,
                    "message": self.auth_responses[language]["success"],
                    "session_token": session_token,
                    "user_id": user_id,
                    "method": "pin"
                }
            else:
                await self._log_auth_event("pin_failed", "unknown", {"method": "pin"})
                return {
                    "success": False,
                    "message": self.auth_responses[language]["failed"],
                    "method": "pin"
                }
                
        except Exception as e:
            logger.error("PIN authentication failed", error=str(e))
            return {
                "success": False,
                "message": self.auth_responses[language]["failed"],
                "method": "pin"
            }
    
    async def authenticate_picture(self, picture_id: str, language: str = "en") -> Dict[str, Any]:
        """Authenticate using picture selection"""
        try:
            # Check picture against registered users
            user_id = self.picture_users.get(picture_id)
            
            if user_id:
                session_token = await self._create_session(user_id, AuthMethod.PICTURE)
                await self._log_auth_event("picture_success", user_id, {"method": "picture"})
                
                return {
                    "success": True,
                    "message": self.auth_responses[language]["success"],
                    "session_token": session_token,
                    "user_id": user_id,
                    "method": "picture"
                }
            else:
                await self._log_auth_event("picture_failed", "unknown", {"method": "picture"})
                return {
                    "success": False,
                    "message": self.auth_responses[language]["failed"],
                    "method": "picture"
                }
                
        except Exception as e:
            logger.error("Picture authentication failed", error=str(e))
            return {
                "success": False,
                "message": self.auth_responses[language]["failed"],
                "method": "picture"
            }
    
    async def authenticate_emergency(self, emergency_code: str, language: str = "en") -> Dict[str, Any]:
        """Emergency authentication"""
        try:
            if emergency_code in self.emergency_codes:
                session_token = await self._create_emergency_session()
                await self._log_auth_event("emergency_success", "emergency_user", {"method": "emergency"})
                
                return {
                    "success": True,
                    "message": self.auth_responses[language]["emergency_prompt"],
                    "session_token": session_token,
                    "user_id": "emergency_user",
                    "method": "emergency",
                    "access_level": "limited"
                }
            else:
                await self._log_auth_event("emergency_failed", "unknown", {"method": "emergency"})
                return {
                    "success": False,
                    "message": "Invalid emergency code.",
                    "method": "emergency"
                }
                
        except Exception as e:
            logger.error("Emergency authentication failed", error=str(e))
            return {
                "success": False,
                "message": "Emergency authentication failed.",
                "method": "emergency"
            }
    
    async def authenticate_guest(self, language: str = "en") -> Dict[str, Any]:
        """Guest authentication (no credentials required)"""
        try:
            session_token = await self._create_guest_session()
            await self._log_auth_event("guest_success", "guest_user", {"method": "guest"})
            
            return {
                "success": True,
                "message": self.auth_responses[language]["guest_prompt"],
                "session_token": session_token,
                "user_id": "guest_user",
                "method": "guest",
                "access_level": "limited"
            }
            
        except Exception as e:
            logger.error("Guest authentication failed", error=str(e))
            return {
                "success": False,
                "message": "Guest authentication failed.",
                "method": "guest"
            }
    
    async def authenticate_face(self, face_data: str, language: str = "en") -> Dict[str, Any]:
        """Authenticate using face recognition"""
        try:
            # Simplified face recognition (in production, use actual face recognition)
            face_text = await self._process_face_input(face_data)
            
            # Check against registered face patterns
            user_id = await self._match_face_pattern(face_text)
            
            if user_id:
                session_token = await self._create_session(user_id, AuthMethod.FACE)
                await self._log_auth_event("face_success", user_id, {"method": "face"})
                
                return {
                    "success": True,
                    "message": self.auth_responses[language]["success"],
                    "session_token": session_token,
                    "user_id": user_id,
                    "method": "face"
                }
            else:
                await self._log_auth_event("face_failed", "unknown", {"method": "face"})
                return {
                    "success": False,
                    "message": self.auth_responses[language]["failed"],
                    "method": "face"
                }
                
        except Exception as e:
            logger.error("Face authentication failed", error=str(e))
            return {
                "success": False,
                "message": self.auth_responses[language]["failed"],
                "method": "face"
            }
    
    async def validate_session(self, session_token: str) -> Dict[str, Any]:
        """Validate session token"""
        try:
            # Check if session exists and is valid
            session = self._get_session(session_token)
            
            if session and not self._is_session_expired(session):
                return {
                    "valid": True,
                    "user_id": session["user_id"],
                    "method": session["method"],
                    "access_level": session.get("access_level", "full")
                }
            else:
                return {
                    "valid": False,
                    "message": "Session expired or invalid."
                }
                
        except Exception as e:
            logger.error("Session validation failed", error=str(e))
            return {
                "valid": False,
                "message": "Session validation failed."
            }
    
    async def logout(self, session_token: str, language: str = "en") -> Dict[str, Any]:
        """Logout user"""
        try:
            session = self._get_session(session_token)
            if session:
                await self._log_auth_event("logout", session["user_id"], {"method": session["method"]})
                self._remove_session(session_token)
                
                return {
                    "success": True,
                    "message": self.auth_responses[language]["logout"]
                }
            else:
                return {
                    "success": False,
                    "message": "Invalid session."
                }
                
        except Exception as e:
            logger.error("Logout failed", error=str(e))
            return {
                "success": False,
                "message": "Logout failed."
            }
    
    # Helper methods
    async def _process_voice_input(self, voice_data: str) -> str:
        """Process voice input (simplified)"""
        # In production, use actual speech-to-text service
        return voice_data.lower()
    
    async def _match_voice_pattern(self, voice_text: str) -> Optional[str]:
        """Match voice pattern to user (simplified)"""
        # In production, use actual voice recognition
        voice_patterns = {
            "john": "user_001",
            "jane": "user_002",
            "mike": "user_003"
        }
        return voice_patterns.get(voice_text)
    
    async def _process_face_input(self, face_data: str) -> str:
        """Process face input data"""
        # In production, use actual face recognition
        # For demo, return a simplified face identifier
        return face_data.lower().strip()
    
    async def _match_face_pattern(self, face_text: str) -> Optional[str]:
        """Match face pattern against registered users"""
        # In production, use actual face recognition algorithms
        # For demo, use simple text matching
        if face_text in ["demo_face", "john", "jane", "user"]:
            return f"user_{face_text}"
        return None
    
    async def _create_session(self, user_id: str, method: AuthMethod) -> str:
        """Create user session"""
        session_token = secrets.token_urlsafe(32)
        session = {
            "user_id": user_id,
            "method": method.value,
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(hours=24),
            "access_level": "full"
        }
        self.guest_sessions[session_token] = session
        return session_token
    
    async def _create_emergency_session(self) -> str:
        """Create emergency session"""
        session_token = secrets.token_urlsafe(32)
        session = {
            "user_id": "emergency_user",
            "method": "emergency",
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(hours=1),
            "access_level": "limited"
        }
        self.guest_sessions[session_token] = session
        return session_token
    
    async def _create_guest_session(self) -> str:
        """Create guest session"""
        session_token = secrets.token_urlsafe(32)
        session = {
            "user_id": "guest_user",
            "method": "guest",
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(hours=2),
            "access_level": "limited"
        }
        self.guest_sessions[session_token] = session
        return session_token
    
    def _get_session(self, session_token: str) -> Optional[Dict[str, Any]]:
        """Get session by token"""
        return self.guest_sessions.get(session_token)
    
    def _is_session_expired(self, session: Dict[str, Any]) -> bool:
        """Check if session is expired"""
        return datetime.utcnow() > session["expires_at"]
    
    def _remove_session(self, session_token: str):
        """Remove session"""
        self.guest_sessions.pop(session_token, None)
    
    async def _log_auth_event(self, event_type: str, user_id: str, details: Dict[str, Any]):
        """Log authentication event for compliance"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "user_id": user_id,
            "details": details,
            "ip_address": "unknown",  # In production, get from request
            "user_agent": "simple_auth"
        }
        self.auth_logs.append(log_entry)
        logger.info("Auth event logged", **log_entry)
    
    def get_compliance_data(self) -> Dict[str, Any]:
        """Get compliance data for auditing"""
        return {
            "total_sessions": len(self.guest_sessions),
            "auth_logs": self.auth_logs,
            "methods_used": self._get_method_usage_stats(),
            "failed_attempts": self._get_failed_attempts()
        }
    
    def _get_method_usage_stats(self) -> Dict[str, int]:
        """Get authentication method usage statistics"""
        stats = {"voice": 0, "pin": 0, "picture": 0, "emergency": 0, "guest": 0, "face": 0}
        for log in self.auth_logs:
            if log["event_type"].endswith("_success"):
                method = log["details"].get("method", "unknown")
                if method in stats:
                    stats[method] += 1
        return stats
    
    def _get_failed_attempts(self) -> List[Dict[str, Any]]:
        """Get failed authentication attempts"""
        return [log for log in self.auth_logs if log["event_type"].endswith("_failed")] 