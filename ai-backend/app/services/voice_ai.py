"""
Speech-to-text and text-to-speech for 12 Indian languages
"""

import asyncio
import base64
import io
import json
import logging
import os
import tempfile
from typing import Dict, List, Optional, Any
import aiofiles
import aiohttp
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class VoiceProcessingResult(BaseModel):
    text: str
    language: str
    confidence: float
    processing_time: float

class TTSResult(BaseModel):
    audio_data: str
    language: str
    voice_type: str
    duration: float

class VoiceAIService:
    def __init__(self):
        self.supported_languages = {
            "en": {"name": "English", "whisper_code": "en", "tts_voice": "en-US-AriaNeural"},
            "hi": {"name": "Hindi", "whisper_code": "hi", "tts_voice": "hi-IN-SwaraNeural"},
            "ta": {"name": "Tamil", "whisper_code": "ta", "tts_voice": "ta-IN-PallaviNeural"},
            "te": {"name": "Telugu", "whisper_code": "te", "tts_voice": "te-IN-ShrutiNeural"},
            "bn": {"name": "Bengali", "whisper_code": "bn", "tts_voice": "bn-IN-TanishaaNeural"},
            "mr": {"name": "Marathi", "whisper_code": "mr", "tts_voice": "mr-IN-AarohiNeural"},
            "gu": {"name": "Gujarati", "whisper_code": "gu", "tts_voice": "gu-IN-DhwaniNeural"},
            "kn": {"name": "Kannada", "whisper_code": "kn", "tts_voice": "kn-IN-SapnaNeural"},
            "ml": {"name": "Malayalam", "whisper_code": "ml", "tts_voice": "ml-IN-SobhanaNeural"},
            "pa": {"name": "Punjabi", "whisper_code": "pa", "tts_voice": "pa-IN-GaganNeural"},
            "or": {"name": "Odia", "whisper_code": "or", "tts_voice": "or-IN-SubhasiniNeural"},
            "as": {"name": "Assamese", "whisper_code": "as", "tts_voice": "as-IN-YasminNeural"}
        }
        
        self.whisper_api_key = os.getenv("OPENAI_API_KEY")
        self.azure_speech_key = os.getenv("AZURE_SPEECH_KEY")
        self.azure_speech_region = os.getenv("AZURE_SPEECH_REGION", "centralindia")
        self.initialized = False
        
    async def initialize(self):
        """Initialize the Voice AI Service"""
        try:
            logger.info("Initializing Voice AI Service")
            
            if not self.whisper_api_key:
                logger.warning("OpenAI API key not found, speech-to-text will use mock responses")
                
            if not self.azure_speech_key:
                logger.warning("Azure Speech key not found, text-to-speech will use mock responses")
            
            
            self.initialized = True
            logger.info("Voice AI Service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Voice AI Service: {e}")
            self.initialized = False

    async def speech_to_text(self, audio_data: bytes, language: str = "en") -> VoiceProcessingResult:
        import time
        start_time = time.time()
        
        try:
            if language not in self.supported_languages:
                language = "en"
            
            whisper_lang = self.supported_languages[language]["whisper_code"]
            
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_file.write(audio_data)
                temp_file_path = temp_file.name
            
            try:
                text = await self._transcribe_with_whisper(temp_file_path, whisper_lang)
                confidence = 0.9
            except Exception as e:
                logger.error(f"Whisper transcription failed: {e}")
                text = await self._transcribe_with_azure(audio_data, language)
                confidence = 0.8
            finally:
                os.unlink(temp_file_path)
            
            processing_time = time.time() - start_time
            
            return VoiceProcessingResult(
                text=text,
                language=language,
                confidence=confidence,
                processing_time=processing_time
            )
            
        except Exception as e:
            logger.error(f"Speech-to-text failed: {e}")
            return VoiceProcessingResult(
                text="",
                language=language,
                confidence=0.0,
                processing_time=time.time() - start_time
            )

    async def _transcribe_with_whisper(self, audio_file_path: str, language: str) -> str:
        if not self.whisper_api_key:
            raise Exception("OpenAI API key not configured")
        
        async with aiohttp.ClientSession() as session:
            with open(audio_file_path, 'rb') as audio_file:
                form_data = aiohttp.FormData()
                form_data.add_field('file', audio_file, filename='audio.wav')
                form_data.add_field('model', 'whisper-1')
                form_data.add_field('language', language)
                
                headers = {'Authorization': f'Bearer {self.whisper_api_key}'}
                
                async with session.post(
                    'https://api.openai.com/v1/audio/transcriptions',
                    data=form_data,
                    headers=headers
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get('text', '')
                    else:
                        raise Exception(f"Whisper API error: {response.status}")

    async def _transcribe_with_azure(self, audio_data: bytes, language: str) -> str:
        if not self.azure_speech_key:
            return "Speech recognition not available"
        
        return f"[Transcribed audio in {language}]"

    async def text_to_speech(self, text: str, language: str = "en", voice_type: str = "female") -> TTSResult:
        import time
        start_time = time.time()
        
        try:
            if language not in self.supported_languages:
                language = "en"
            
            voice_name = self.supported_languages[language]["tts_voice"]
            
            if voice_type == "male":
                voice_name = voice_name.replace("Neural", "Neural").replace("Aria", "Guy").replace("Swara", "Madhur")
            
            audio_data = await self._synthesize_with_azure(text, voice_name, language)
            
            duration = len(audio_data) / 16000.0
            
            return TTSResult(
                audio_data=base64.b64encode(audio_data).decode(),
                language=language,
                voice_type=voice_type,
                duration=duration
            )
            
        except Exception as e:
            logger.error(f"Text-to-speech failed: {e}")
            return TTSResult(
                audio_data="",
                language=language,
                voice_type=voice_type,
                duration=0.0
            )

    async def _synthesize_with_azure(self, text: str, voice_name: str, language: str) -> bytes:
        if not self.azure_speech_key:
            return b""
        
        ssml = f"""
        <speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='{language}'>
            <voice name='{voice_name}'>
                <prosody rate='medium' pitch='medium'>
                    {text}
                </prosody>
            </voice>
        </speak>
        """
        
        headers = {
            'Ocp-Apim-Subscription-Key': self.azure_speech_key,
            'Content-Type': 'application/ssml+xml',
            'X-Microsoft-OutputFormat': 'riff-16khz-16bit-mono-pcm'
        }
        
        url = f"https://{self.azure_speech_region}.tts.speech.microsoft.com/cognitiveservices/v1"
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, data=ssml, headers=headers) as response:
                if response.status == 200:
                    return await response.read()
                else:
                    logger.error(f"Azure TTS error: {response.status}")
                    return b""

    async def process_voice_command(self, audio_data: bytes, language: str = "en") -> Dict[str, Any]:
        transcription_result = await self.speech_to_text(audio_data, language)
        
        if not transcription_result.text:
            return {
                "success": False,
                "error": "Could not transcribe audio",
                "transcription": transcription_result
            }
        
        command_type = await self._classify_voice_command(transcription_result.text, language)
        
        return {
            "success": True,
            "transcription": transcription_result,
            "command_type": command_type,
            "processed_text": transcription_result.text
        }

    async def _classify_voice_command(self, text: str, language: str) -> str:
        text_lower = text.lower()
        
        health_keywords = {
            "en": ["pain", "fever", "headache", "stomach", "chest", "breathing", "dizzy"],
            "hi": ["दर्द", "बुखार", "सिरदर्द", "पेट", "सीने", "सांस", "चक्कर"],
            "ta": ["வலி", "காய்ச்சல்", "தலைவலி", "வயிறு", "மார்பு", "மூச்சு", "தலைசுற்றல்"],
        }
        
        emergency_keywords = {
            "en": ["emergency", "urgent", "help", "ambulance", "hospital", "doctor"],
            "hi": ["आपातकाल", "तुरंत", "मदद", "एम्बुलेंस", "अस्पताल", "डॉक्टर"],
            "ta": ["அவசரம்", "உடனடி", "உதவி", "ஆம்புலன்ஸ்", "மருத்துவமனை", "மருத்துவர்"],
        }
        
        lang_health = health_keywords.get(language, health_keywords["en"])
        lang_emergency = emergency_keywords.get(language, emergency_keywords["en"])
        
        if any(keyword in text_lower for keyword in lang_emergency):
            return "emergency"
        elif any(keyword in text_lower for keyword in lang_health):
            return "health_query"
        else:
            return "general"

    async def get_supported_languages(self) -> List[Dict[str, Any]]:
        return [
            {
                "code": code,
                "name": info["name"],
                "whisper_supported": True,
                "tts_supported": True
            }
            for code, info in self.supported_languages.items()
        ]

    async def detect_language(self, audio_data: bytes) -> str:
        try:
            transcription_en = await self.speech_to_text(audio_data, "en")
            
            if transcription_en.confidence > 0.8:
                return "en"
            
            for lang_code in ["hi", "ta", "te", "bn"]:
                transcription = await self.speech_to_text(audio_data, lang_code)
                if transcription.confidence > 0.7:
                    return lang_code
            
            return "en"
            
        except Exception as e:
            logger.error(f"Language detection failed: {e}")
            return "en"

    async def create_voice_response(self, text: str, language: str = "en") -> Dict[str, Any]:
        tts_result = await self.text_to_speech(text, language)
        
        return {
            "text": text,
            "audio": tts_result.audio_data,
            "language": language,
            "duration": tts_result.duration,
            "voice_type": tts_result.voice_type
        }
