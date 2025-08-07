"""
Simple Interface Service for Low Literacy Users
Voice-first design with visual cues and audio feedback
"""

import asyncio
from typing import Dict, List, Any, Optional
from enum import Enum
import structlog

logger = structlog.get_logger()

class SimpleCommand(Enum):
    """Simple commands for low literacy users"""
    START = "start"
    HELP = "help"
    SYMPTOMS = "symptoms"
    MEDICINE = "medicine"
    DOCTOR = "doctor"
    EMERGENCY = "emergency"
    REPEAT = "repeat"
    SLOW = "slow"
    STOP = "stop"

class SimpleInterface:
    """Simple interface for low literacy users"""
    
    def __init__(self):
        # Simple responses in multiple languages
        self.responses = {
            "en": {
                "welcome": "Hello! I am your health assistant. Say 'help' for options.",
                "help": "You can say: symptoms, medicine, doctor, or emergency.",
                "symptoms": "Tell me what hurts or feels wrong.",
                "medicine": "Tell me what medicine you need help with.",
                "doctor": "I will help you find a doctor.",
                "emergency": "This is an emergency. I will help you quickly.",
                "repeat": "I will repeat that for you.",
                "slow": "I will speak slower.",
                "stop": "Goodbye! Take care.",
                "not_understood": "I didn't understand. Please say it again.",
                "processing": "Let me think about that...",
                "success": "I understand. Let me help you."
            },
            "hi": {
                "welcome": "नमस्ते! मैं आपकी स्वास्थ्य सहायक हूं।",
                "help": "आप कह सकते हैं: लक्षण, दवा, डॉक्टर, या आपातकाल।",
                "symptoms": "मुझे बताएं कि क्या दर्द हो रहा है।",
                "medicine": "मुझे बताएं कि आपको किस दवा में मदद चाहिए।",
                "doctor": "मैं आपको डॉक्टर खोजने में मदद करूंगा।",
                "emergency": "यह आपातकाल है। मैं आपकी तुरंत मदद करूंगा।",
                "repeat": "मैं इसे आपके लिए दोहराऊंगा।",
                "slow": "मैं धीरे बोलूंगा।",
                "stop": "अलविदा! अपना ध्यान रखें।",
                "not_understood": "मैं समझ नहीं पाया। कृपया फिर से कहें।",
                "processing": "मुझे इसके बारे में सोचने दें...",
                "success": "मैं समझ गया। मुझे आपकी मदद करने दें।"
            }
        }
        
        # Visual cues and icons
        self.visual_cues = {
            SimpleCommand.START: {"icon": "🏥", "color": "green", "text": "Start"},
            SimpleCommand.HELP: {"icon": "❓", "color": "blue", "text": "Help"},
            SimpleCommand.SYMPTOMS: {"icon": "🤒", "color": "orange", "text": "Symptoms"},
            SimpleCommand.MEDICINE: {"icon": "💊", "color": "purple", "text": "Medicine"},
            SimpleCommand.DOCTOR: {"icon": "👨‍⚕️", "color": "blue", "text": "Doctor"},
            SimpleCommand.EMERGENCY: {"icon": "🚨", "color": "red", "text": "Emergency"},
            SimpleCommand.REPEAT: {"icon": "🔄", "color": "gray", "text": "Repeat"},
            SimpleCommand.SLOW: {"icon": "🐌", "color": "gray", "text": "Slow"},
            SimpleCommand.STOP: {"icon": "⏹️", "color": "red", "text": "Stop"}
        }
    
    async def process_input(self, text: str, language: str = "en", user_id: str = None) -> Dict[str, Any]:
        """Process user input for low literacy users"""
        try:
            # Simple keyword detection
            text_lower = text.lower()
            
            if any(word in text_lower for word in ["start", "begin", "hello"]):
                command = SimpleCommand.START
            elif any(word in text_lower for word in ["help", "support"]):
                command = SimpleCommand.HELP
            elif any(word in text_lower for word in ["symptoms", "pain", "sick", "hurt"]):
                command = SimpleCommand.SYMPTOMS
            elif any(word in text_lower for word in ["medicine", "pill", "drug"]):
                command = SimpleCommand.MEDICINE
            elif any(word in text_lower for word in ["doctor", "physician"]):
                command = SimpleCommand.DOCTOR
            elif any(word in text_lower for word in ["emergency", "urgent"]):
                command = SimpleCommand.EMERGENCY
            elif any(word in text_lower for word in ["repeat", "again"]):
                command = SimpleCommand.REPEAT
            elif any(word in text_lower for word in ["slow", "slower"]):
                command = SimpleCommand.SLOW
            elif any(word in text_lower for word in ["stop", "end", "bye"]):
                command = SimpleCommand.STOP
            else:
                command = None
            
            if command:
                response = await self._handle_command(command, language, user_id)
            else:
                response = await self._handle_free_text(text, language, user_id)
            
            # Add visual cues
            response["visual_cue"] = self.visual_cues.get(command, {})
            
            logger.info("Input processed", 
                       user_id=user_id, 
                       command=command.value if command else "free_text",
                       language=language)
            
            return response
            
        except Exception as e:
            logger.error("Input processing failed", error=str(e))
            return self._get_error_response(language)
    
    async def _handle_command(self, command: SimpleCommand, language: str, user_id: str) -> Dict[str, Any]:
        """Handle simple commands"""
        try:
            if command == SimpleCommand.START:
                return {
                    "text": self.responses[language]["welcome"],
                    "action": "welcome",
                    "next_options": ["symptoms", "medicine", "doctor", "help"]
                }
            
            elif command == SimpleCommand.HELP:
                return {
                    "text": self.responses[language]["help"],
                    "action": "help",
                    "next_options": ["symptoms", "medicine", "doctor", "emergency"]
                }
            
            elif command == SimpleCommand.SYMPTOMS:
                return {
                    "text": self.responses[language]["symptoms"],
                    "action": "symptoms_input",
                    "next_options": ["repeat", "slow", "stop"]
                }
            
            elif command == SimpleCommand.MEDICINE:
                return {
                    "text": self.responses[language]["medicine"],
                    "action": "medicine_input",
                    "next_options": ["repeat", "slow", "stop"]
                }
            
            elif command == SimpleCommand.DOCTOR:
                return {
                    "text": self.responses[language]["doctor"],
                    "action": "find_doctor",
                    "next_options": ["repeat", "slow", "stop"]
                }
            
            elif command == SimpleCommand.EMERGENCY:
                return {
                    "text": self.responses[language]["emergency"],
                    "action": "emergency",
                    "next_options": ["repeat", "slow", "stop"],
                    "priority": "high"
                }
            
            elif command == SimpleCommand.REPEAT:
                return {
                    "text": self.responses[language]["repeat"],
                    "action": "repeat_last",
                    "next_options": ["slow", "stop"]
                }
            
            elif command == SimpleCommand.SLOW:
                return {
                    "text": self.responses[language]["slow"],
                    "action": "slow_speech",
                    "next_options": ["repeat", "stop"]
                }
            
            elif command == SimpleCommand.STOP:
                return {
                    "text": self.responses[language]["stop"],
                    "action": "end_session",
                    "next_options": []
                }
            
        except Exception as e:
            logger.error("Command handling failed", error=str(e))
            return self._get_error_response(language)
    
    async def _handle_free_text(self, text: str, language: str, user_id: str) -> Dict[str, Any]:
        """Handle free text input"""
        try:
            # Simple keyword detection for common health issues
            health_keywords = {
                "head": "headache",
                "stomach": "stomach pain",
                "chest": "chest pain",
                "fever": "fever",
                "cough": "cough",
                "pain": "general pain",
                "dizzy": "dizziness",
                "tired": "fatigue"
            }
            
            detected_issue = None
            for keyword, issue in health_keywords.items():
                if keyword in text.lower():
                    detected_issue = issue
                    break
            
            if detected_issue:
                response_text = f"I understand you have {detected_issue}. Let me help you."
                action = "symptom_analysis"
            else:
                response_text = self.responses[language]["not_understood"]
                action = "clarification_needed"
            
            return {
                "text": response_text,
                "action": action,
                "detected_issue": detected_issue,
                "next_options": ["repeat", "slow", "help", "stop"]
            }
            
        except Exception as e:
            logger.error("Free text handling failed", error=str(e))
            return self._get_error_response(language)
    
    def _get_error_response(self, language: str) -> Dict[str, Any]:
        """Get error response"""
        return {
            "text": self.responses[language]["not_understood"],
            "action": "error",
            "next_options": ["help", "stop"]
        }
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        return list(self.responses.keys())
    
    def get_visual_interface_data(self) -> Dict[str, Any]:
        """Get data for visual interface"""
        return {
            "commands": {cmd.value: self.visual_cues[cmd] for cmd in SimpleCommand},
            "colors": {
                "primary": "#4CAF50",
                "secondary": "#2196F3",
                "warning": "#FF9800",
                "danger": "#F44336",
                "success": "#4CAF50"
            },
            "icons": self.visual_cues
        } 