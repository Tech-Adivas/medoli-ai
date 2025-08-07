"""
Voice-First Interface Service for Low Literacy Users
Simplified voice interaction with visual cues and audio feedback
"""

import asyncio
from typing import Dict, List, Any, Optional
from enum import Enum
import structlog

logger = structlog.get_logger()

class VoiceCommand(Enum):
    """Simple voice commands for low literacy users"""
    START = "start"
    HELP = "help"
    SYMPTOMS = "symptoms"
    MEDICINE = "medicine"
    DOCTOR = "doctor"
    EMERGENCY = "emergency"
    REPEAT = "repeat"
    SLOW = "slow"
    STOP = "stop"

class VoiceFirstInterface:
    """Voice-first interface optimized for low literacy users"""
    
    def __init__(self):
        # Simple command mappings
        self.command_mappings = {
            "start": VoiceCommand.START,
            "begin": VoiceCommand.START,
            "hello": VoiceCommand.START,
            "help": VoiceCommand.HELP,
            "support": VoiceCommand.HELP,
            "symptoms": VoiceCommand.SYMPTOMS,
            "pain": VoiceCommand.SYMPTOMS,
            "sick": VoiceCommand.SYMPTOMS,
            "medicine": VoiceCommand.MEDICINE,
            "pill": VoiceCommand.MEDICINE,
            "doctor": VoiceCommand.DOCTOR,
            "emergency": VoiceCommand.EMERGENCY,
            "urgent": VoiceCommand.EMERGENCY,
            "repeat": VoiceCommand.REPEAT,
            "again": VoiceCommand.REPEAT,
            "slow": VoiceCommand.SLOW,
            "slower": VoiceCommand.SLOW,
            "stop": VoiceCommand.STOP,
            "end": VoiceCommand.STOP
        }
        
        # Simple responses in multiple languages
        self.simple_responses = {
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
                "welcome": "नमस्ते! मैं आपकी स्वास्थ्य सहायक हूं। विकल्पों के लिए 'help' कहें।",
                "help": "आप कह सकते हैं: लक्षण, दवा, डॉक्टर, या आपातकाल।",
                "symptoms": "मुझे बताएं कि क्या दर्द हो रहा है या क्या गलत लग रहा है।",
                "medicine": "मुझे बताएं कि आपको किस दवा में मदद चाहिए।",
                "doctor": "मैं आपको डॉक्टर खोजने में मदद करूंगा।",
                "emergency": "यह आपातकाल है। मैं आपकी तुरंत मदद करूंगा।",
                "repeat": "मैं इसे आपके लिए दोहराऊंगा।",
                "slow": "मैं धीरे बोलूंगा।",
                "stop": "अलविदा! अपना ध्यान रखें।",
                "not_understood": "मैं समझ नहीं पाया। कृपया फिर से कहें।",
                "processing": "मुझे इसके बारे में सोचने दें...",
                "success": "मैं समझ गया। मुझे आपकी मदद करने दें।"
            },
            "ta": {
                "welcome": "வணக்கம்! நான் உங்கள் சுகாதார உதவியாளர். விருப்பங்களுக்கு 'help' சொல்லுங்கள்.",
                "help": "நீங்கள் சொல்லலாம்: அறிகுறிகள், மருந்து, மருத்துவர், அல்லது அவசரம்.",
                "symptoms": "என்ன வலிக்கிறது அல்லது தவறாக உணர்கிறீர்கள் என்று சொல்லுங்கள்.",
                "medicine": "எந்த மருந்தில் உதவி தேவை என்று சொல்லுங்கள்.",
                "doctor": "மருத்துவரை கண்டுபிடிக்க உதவுகிறேன்.",
                "emergency": "இது அவசரம். நான் விரைவாக உதவுகிறேன்.",
                "repeat": "நான் அதை உங்களுக்காக மீண்டும் சொல்கிறேன்.",
                "slow": "நான் மெதுவாக பேசுகிறேன்.",
                "stop": "பிரியாவிடை! கவனமாக இருங்கள்.",
                "not_understood": "நான் புரிந்துகொள்ளவில்லை. தயவுசெய்து மீண்டும் சொல்லுங்கள்.",
                "processing": "அதைப் பற்றி சிந்திக்க விடுங்கள்...",
                "success": "நான் புரிந்துகொண்டேன். உதவ விடுங்கள்."
            }
        }
        
        # Visual cues and icons
        self.visual_cues = {
            VoiceCommand.START: {"icon": "🏥", "color": "green", "text": "Start"},
            VoiceCommand.HELP: {"icon": "❓", "color": "blue", "text": "Help"},
            VoiceCommand.SYMPTOMS: {"icon": "🤒", "color": "orange", "text": "Symptoms"},
            VoiceCommand.MEDICINE: {"icon": "💊", "color": "purple", "text": "Medicine"},
            VoiceCommand.DOCTOR: {"icon": "👨‍⚕️", "color": "blue", "text": "Doctor"},
            VoiceCommand.EMERGENCY: {"icon": "🚨", "color": "red", "text": "Emergency"},
            VoiceCommand.REPEAT: {"icon": "🔄", "color": "gray", "text": "Repeat"},
            VoiceCommand.SLOW: {"icon": "🐌", "color": "gray", "text": "Slow"},
            VoiceCommand.STOP: {"icon": "⏹️", "color": "red", "text": "Stop"}
        }
    
    async def process_voice_input(self, audio_input: str, language: str = "en", user_id: str = None) -> Dict[str, Any]:
        """Process voice input for low literacy users"""
        try:
            # Convert speech to text (simplified for demo)
            text_input = await self._speech_to_text(audio_input, language)
            
            # Extract simple command
            command = self._extract_command(text_input.lower())
            
            if command:
                response = await self._handle_command(command, language, user_id)
            else:
                response = await self._handle_free_text(text_input, language, user_id)
            
            # Add visual cues
            response["visual_cue"] = self.visual_cues.get(command, {})
            
            # Generate audio response
            audio_response = await self._text_to_speech(response["text"], language)
            response["audio"] = audio_response
            
            logger.info("Voice input processed", 
                       user_id=user_id, 
                       command=command.value if command else "free_text",
                       language=language)
            
            return response
            
        except Exception as e:
            logger.error("Voice input processing failed", error=str(e))
            return self._get_error_response(language)
    
    def _extract_command(self, text: str) -> Optional[VoiceCommand]:
        """Extract simple command from text"""
        words = text.split()
        
        for word in words:
            if word in self.command_mappings:
                return self.command_mappings[word]
        
        return None
    
    async def _handle_command(self, command: VoiceCommand, language: str, user_id: str) -> Dict[str, Any]:
        """Handle simple voice commands"""
        try:
            if command == VoiceCommand.START:
                return {
                    "text": self.simple_responses[language]["welcome"],
                    "action": "welcome",
                    "next_options": ["symptoms", "medicine", "doctor", "help"]
                }
            
            elif command == VoiceCommand.HELP:
                return {
                    "text": self.simple_responses[language]["help"],
                    "action": "help",
                    "next_options": ["symptoms", "medicine", "doctor", "emergency"]
                }
            
            elif command == VoiceCommand.SYMPTOMS:
                return {
                    "text": self.simple_responses[language]["symptoms"],
                    "action": "symptoms_input",
                    "next_options": ["repeat", "slow", "stop"]
                }
            
            elif command == VoiceCommand.MEDICINE:
                return {
                    "text": self.simple_responses[language]["medicine"],
                    "action": "medicine_input",
                    "next_options": ["repeat", "slow", "stop"]
                }
            
            elif command == VoiceCommand.DOCTOR:
                return {
                    "text": self.simple_responses[language]["doctor"],
                    "action": "find_doctor",
                    "next_options": ["repeat", "slow", "stop"]
                }
            
            elif command == VoiceCommand.EMERGENCY:
                return {
                    "text": self.simple_responses[language]["emergency"],
                    "action": "emergency",
                    "next_options": ["repeat", "slow", "stop"],
                    "priority": "high"
                }
            
            elif command == VoiceCommand.REPEAT:
                return {
                    "text": self.simple_responses[language]["repeat"],
                    "action": "repeat_last",
                    "next_options": ["slow", "stop"]
                }
            
            elif command == VoiceCommand.SLOW:
                return {
                    "text": self.simple_responses[language]["slow"],
                    "action": "slow_speech",
                    "next_options": ["repeat", "stop"]
                }
            
            elif command == VoiceCommand.STOP:
                return {
                    "text": self.simple_responses[language]["stop"],
                    "action": "end_session",
                    "next_options": []
                }
            
        except Exception as e:
            logger.error("Command handling failed", error=str(e))
            return self._get_error_response(language)
    
    async def _handle_free_text(self, text: str, language: str, user_id: str) -> Dict[str, Any]:
        """Handle free text input (symptoms, questions, etc.)"""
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
                response_text = self.simple_responses[language]["not_understood"]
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
    
    async def _speech_to_text(self, audio_input: str, language: str) -> str:
        """Convert speech to text (simplified)"""
        # In production, use actual speech-to-text service
        # For demo, return a placeholder
        return "symptoms"
    
    async def _text_to_speech(self, text: str, language: str) -> str:
        """Convert text to speech (simplified)"""
        # In production, use actual text-to-speech service
        # For demo, return a placeholder
        return "audio_response_placeholder"
    
    def _get_error_response(self, language: str) -> Dict[str, Any]:
        """Get error response"""
        return {
            "text": self.simple_responses[language]["not_understood"],
            "action": "error",
            "next_options": ["help", "stop"]
        }
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        return list(self.simple_responses.keys())
    
    def get_visual_interface_data(self) -> Dict[str, Any]:
        """Get data for visual interface"""
        return {
            "commands": {cmd.value: self.visual_cues[cmd] for cmd in VoiceCommand},
            "colors": {
                "primary": "#4CAF50",
                "secondary": "#2196F3",
                "warning": "#FF9800",
                "danger": "#F44336",
                "success": "#4CAF50"
            },
            "icons": self.visual_cues
        } 