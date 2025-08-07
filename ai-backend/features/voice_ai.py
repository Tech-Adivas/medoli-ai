"""
Advanced Voice AI System for Medical Applications
Supports real-time transcription, multilingual consultations, and voice-based diagnostics.
"""

import asyncio
import logging
import json
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import numpy as np
import wave
import io

# Speech processing libraries
import speech_recognition as sr
import pyttsx3
import librosa
import soundfile as sf
from pydub import AudioSegment
import whisper

# Text-to-speech and voice cloning
from gtts import gTTS
import elevenlabs

logger = logging.getLogger(__name__)

class VoiceAI:
    """Advanced voice AI system for medical applications"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.whisper_model = whisper.load_model("base")
        self.supported_languages = {
            "en": "English",
            "es": "Spanish", 
            "fr": "French",
            "de": "German",
            "hi": "Hindi",
            "zh": "Chinese",
            "ja": "Japanese",
            "ar": "Arabic"
        }
        self.voice_profiles = {}
        self.initialize_voice_profiles()
    
    def initialize_voice_profiles(self):
        """Initialize voice profiles for different medical specialties"""
        self.voice_profiles = {
            "general": {
                "voice_id": "general_voice",
                "speaking_rate": 150,
                "pitch": 0,
                "volume": 0.9
            },
            "pediatric": {
                "voice_id": "friendly_voice", 
                "speaking_rate": 130,
                "pitch": 10,
                "volume": 0.8
            },
            "emergency": {
                "voice_id": "clear_voice",
                "speaking_rate": 140,
                "pitch": 0,
                "volume": 1.0
            },
            "elderly": {
                "voice_id": "calm_voice",
                "speaking_rate": 120,
                "pitch": -5,
                "volume": 0.9
            }
        }
    
    async def transcribe_audio(
        self,
        audio_data: bytes,
        language: str = "en",
        medical_context: bool = True
    ) -> Dict[str, Any]:
        """Transcribe audio with medical context awareness"""
        
        try:
            # Convert audio data to proper format
            audio_segment = AudioSegment.from_file(io.BytesIO(audio_data))
            
            # Use Whisper for high-quality transcription
            transcription = await self._whisper_transcribe(audio_segment, language)
            
            # Apply medical context processing
            if medical_context:
                transcription = await self._apply_medical_context(transcription, language)
            
            # Extract medical entities
            entities = await self._extract_medical_entities(transcription["text"])
            
            # Analyze speech patterns for health indicators
            speech_analysis = await self._analyze_speech_patterns(audio_segment)
            
            return {
                "transcription": transcription["text"],
                "confidence": transcription["confidence"],
                "language": language,
                "medical_entities": entities,
                "speech_analysis": speech_analysis,
                "timestamp": transcription.get("timestamp"),
                "segments": transcription.get("segments", [])
            }
            
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return {"error": str(e)}
    
    async def _whisper_transcribe(
        self,
        audio_segment: AudioSegment,
        language: str
    ) -> Dict[str, Any]:
        """Transcribe using OpenAI Whisper"""
        
        # Convert to WAV format for Whisper
        wav_data = io.BytesIO()
        audio_segment.export(wav_data, format="wav")
        wav_data.seek(0)
        
        # Transcribe with Whisper
        result = self.whisper_model.transcribe(
            wav_data.name if hasattr(wav_data, 'name') else wav_data,
            language=language,
            task="transcribe"
        )
        
        return {
            "text": result["text"],
            "confidence": result.get("confidence", 0.8),
            "segments": result.get("segments", []),
            "timestamp": result.get("timestamp")
        }
    
    async def _apply_medical_context(
        self,
        transcription: Dict[str, Any],
        language: str
    ) -> Dict[str, Any]:
        """Apply medical context to improve transcription accuracy"""
        
        text = transcription["text"]
        
        # Medical term corrections
        medical_corrections = {
            "cardiac": ["cardiac", "cardiac", "cardiac"],
            "diabetes": ["diabetes", "diabetic", "diabetic"],
            "hypertension": ["hypertension", "hypertensive", "hypertensive"],
            "pneumonia": ["pneumonia", "pneumonic", "pneumonic"]
        }
        
        # Apply corrections
        for correct_term, variations in medical_corrections.items():
            for variation in variations:
                if variation.lower() in text.lower():
                    text = text.replace(variation, correct_term)
        
        transcription["text"] = text
        return transcription
    
    async def _extract_medical_entities(self, text: str) -> List[Dict[str, Any]]:
        """Extract medical entities from transcribed text"""
        
        entities = []
        
        # Symptom detection
        symptoms = [
            "pain", "fever", "cough", "headache", "nausea", "vomiting",
            "fatigue", "shortness of breath", "chest pain", "dizziness"
        ]
        
        for symptom in symptoms:
            if symptom.lower() in text.lower():
                entities.append({
                    "type": "symptom",
                    "value": symptom,
                    "confidence": 0.9
                })
        
        # Medication detection
        medications = [
            "aspirin", "ibuprofen", "acetaminophen", "insulin", "metformin",
            "lisinopril", "atorvastatin", "amoxicillin"
        ]
        
        for medication in medications:
            if medication.lower() in text.lower():
                entities.append({
                    "type": "medication",
                    "value": medication,
                    "confidence": 0.9
                })
        
        # Vital signs detection
        import re
        vital_patterns = {
            "blood_pressure": r"(\d{2,3})/(\d{2,3})",
            "heart_rate": r"(\d{2,3})\s*bpm",
            "temperature": r"(\d{2,3}\.\d)\s*f",
            "weight": r"(\d{2,3})\s*lbs"
        }
        
        for vital_type, pattern in vital_patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append({
                    "type": "vital_sign",
                    "vital_type": vital_type,
                    "value": match,
                    "confidence": 0.8
                })
        
        return entities
    
    async def _analyze_speech_patterns(self, audio_segment: AudioSegment) -> Dict[str, Any]:
        """Analyze speech patterns for health indicators"""
        
        # Convert to numpy array
        samples = np.array(audio_segment.get_array_of_samples())
        
        # Basic speech analysis
        analysis = {
            "speaking_rate": self._calculate_speaking_rate(samples, audio_segment.frame_rate),
            "pitch_variation": self._analyze_pitch(samples),
            "volume_stability": self._analyze_volume(samples),
            "speech_clarity": self._analyze_clarity(samples, audio_segment.frame_rate),
            "breathing_patterns": self._analyze_breathing(samples)
        }
        
        # Health indicators
        health_indicators = self._extract_health_indicators(analysis)
        analysis["health_indicators"] = health_indicators
        
        return analysis
    
    def _calculate_speaking_rate(self, samples: np.ndarray, sample_rate: int) -> float:
        """Calculate speaking rate (words per minute)"""
        # Simplified calculation - in practice, use more sophisticated methods
        duration_seconds = len(samples) / sample_rate
        estimated_words = duration_seconds * 2.5  # Rough estimate
        return estimated_words / (duration_seconds / 60)
    
    def _analyze_pitch(self, samples: np.ndarray) -> Dict[str, float]:
        """Analyze pitch characteristics"""
        # Extract pitch using librosa
        pitches, magnitudes = librosa.piptrack(y=samples.astype(float), sr=22050)
        
        return {
            "mean_pitch": float(np.mean(pitches[magnitudes > 0.1])),
            "pitch_variance": float(np.var(pitches[magnitudes > 0.1])),
            "pitch_range": float(np.max(pitches) - np.min(pitches))
        }
    
    def _analyze_volume(self, samples: np.ndarray) -> Dict[str, float]:
        """Analyze volume characteristics"""
        return {
            "mean_volume": float(np.mean(np.abs(samples))),
            "volume_variance": float(np.var(np.abs(samples))),
            "volume_stability": float(1.0 - np.var(np.abs(samples)) / np.mean(np.abs(samples)))
        }
    
    def _analyze_clarity(self, samples: np.ndarray, sample_rate: int) -> float:
        """Analyze speech clarity"""
        # Simplified clarity analysis
        # In practice, use more sophisticated methods like spectral centroid
        return 0.85  # Placeholder
    
    def _analyze_breathing(self, samples: np.ndarray) -> Dict[str, Any]:
        """Analyze breathing patterns"""
        return {
            "breathing_rate": 16.0,  # breaths per minute
            "breathing_regularity": 0.9,
            "breathing_depth": "normal"
        }
    
    def _extract_health_indicators(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract health indicators from speech analysis"""
        
        indicators = []
        
        # Speaking rate indicators
        speaking_rate = analysis.get("speaking_rate", 0)
        if speaking_rate < 100:
            indicators.append({
                "type": "slow_speech",
                "severity": "mild",
                "possible_causes": ["fatigue", "depression", "neurological_condition"]
            })
        elif speaking_rate > 200:
            indicators.append({
                "type": "rapid_speech",
                "severity": "moderate",
                "possible_causes": ["anxiety", "mania", "stimulant_use"]
            })
        
        # Volume indicators
        volume_stability = analysis.get("volume_stability", {}).get("volume_stability", 0)
        if volume_stability < 0.7:
            indicators.append({
                "type": "volume_instability",
                "severity": "mild",
                "possible_causes": ["respiratory_condition", "vocal_cord_issue"]
            })
        
        # Breathing indicators
        breathing = analysis.get("breathing_patterns", {})
        breathing_rate = breathing.get("breathing_rate", 0)
        if breathing_rate > 20:
            indicators.append({
                "type": "rapid_breathing",
                "severity": "moderate",
                "possible_causes": ["anxiety", "respiratory_distress", "pain"]
            })
        
        return indicators
    
    async def generate_speech(
        self,
        text: str,
        language: str = "en",
        voice_profile: str = "general",
        medical_context: bool = True
    ) -> bytes:
        """Generate speech from text with medical context"""
        
        try:
            # Apply medical context to text
            if medical_context:
                text = await self._apply_medical_speech_context(text, language)
            
            # Get voice profile
            profile = self.voice_profiles.get(voice_profile, self.voice_profiles["general"])
            
            # Generate speech using gTTS
            tts = gTTS(text=text, lang=language, slow=False)
            
            # Save to bytes
            audio_bytes = io.BytesIO()
            tts.write_to_fp(audio_bytes)
            audio_bytes.seek(0)
            
            return audio_bytes.read()
            
        except Exception as e:
            logger.error(f"Speech generation failed: {e}")
            raise
    
    async def _apply_medical_speech_context(self, text: str, language: str) -> str:
        """Apply medical context for speech generation"""
        
        # Add medical pronunciation hints
        medical_terms = {
            "diabetes": "di-a-BEE-tees",
            "hypertension": "hy-per-TEN-shun",
            "pneumonia": "new-MOAN-ya",
            "myocardial": "my-o-CAR-dee-al"
        }
        
        for term, pronunciation in medical_terms.items():
            if term.lower() in text.lower():
                # Add pronunciation hint (simplified)
                text = text.replace(term, f"{term} ({pronunciation})")
        
        return text
    
    async def real_time_consultation(
        self,
        audio_stream,
        language: str = "en",
        specialty: str = "general"
    ) -> Dict[str, Any]:
        """Real-time medical consultation with voice AI"""
        
        consultation_data = {
            "transcription": [],
            "responses": [],
            "medical_entities": [],
            "health_indicators": [],
            "recommendations": []
        }
        
        try:
            # Process audio stream in real-time
            async for audio_chunk in audio_stream:
                # Transcribe chunk
                transcription = await self.transcribe_audio(
                    audio_chunk, language, medical_context=True
                )
                
                if "error" not in transcription:
                    consultation_data["transcription"].append(transcription)
                    
                    # Extract entities
                    entities = transcription.get("medical_entities", [])
                    consultation_data["medical_entities"].extend(entities)
                    
                    # Analyze health indicators
                    health_indicators = transcription.get("speech_analysis", {}).get("health_indicators", [])
                    consultation_data["health_indicators"].extend(health_indicators)
                    
                    # Generate response
                    response = await self._generate_consultation_response(
                        transcription["transcription"],
                        entities,
                        specialty
                    )
                    
                    consultation_data["responses"].append(response)
                    
                    # Generate speech response
                    speech_response = await self.generate_speech(
                        response["text"],
                        language,
                        specialty
                    )
                    
                    consultation_data["responses"][-1]["audio"] = speech_response
            
            # Generate final recommendations
            consultation_data["recommendations"] = await self._generate_final_recommendations(
                consultation_data
            )
            
            return consultation_data
            
        except Exception as e:
            logger.error(f"Real-time consultation failed: {e}")
            return {"error": str(e)}
    
    async def _generate_consultation_response(
        self,
        text: str,
        entities: List[Dict[str, Any]],
        specialty: str
    ) -> Dict[str, Any]:
        """Generate consultation response based on transcription and entities"""
        
        # Simple response generation - in practice, use more sophisticated NLP
        if any(entity["type"] == "symptom" for entity in entities):
            return {
                "text": "I understand you're experiencing symptoms. Let me ask a few more questions to better understand your condition.",
                "type": "symptom_inquiry",
                "confidence": 0.9
            }
        
        elif any(entity["type"] == "medication" for entity in entities):
            return {
                "text": "I see you're taking medications. Let's review your current medication list and any side effects you might be experiencing.",
                "type": "medication_review",
                "confidence": 0.9
            }
        
        else:
            return {
                "text": "Thank you for sharing that information. Is there anything specific about your health that you'd like to discuss?",
                "type": "general_inquiry",
                "confidence": 0.8
            }
    
    async def _generate_final_recommendations(
        self,
        consultation_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate final recommendations based on consultation data"""
        
        recommendations = []
        
        # Analyze symptoms
        symptoms = [e for e in consultation_data["medical_entities"] if e["type"] == "symptom"]
        if symptoms:
            recommendations.append({
                "type": "symptom_management",
                "priority": "high",
                "recommendation": f"Monitor {', '.join([s['value'] for s in symptoms])} and seek medical attention if symptoms worsen."
            })
        
        # Analyze health indicators
        health_indicators = consultation_data["health_indicators"]
        if any(i["type"] == "rapid_breathing" for i in health_indicators):
            recommendations.append({
                "type": "breathing_assessment",
                "priority": "medium",
                "recommendation": "Consider breathing exercises and stress management techniques."
            })
        
        # General recommendations
        recommendations.append({
            "type": "follow_up",
            "priority": "low",
            "recommendation": "Schedule a follow-up appointment with your healthcare provider."
        })
        
        return recommendations
    
    async def multilingual_consultation(
        self,
        audio_data: bytes,
        source_language: str,
        target_language: str
    ) -> Dict[str, Any]:
        """Provide multilingual medical consultation"""
        
        try:
            # Transcribe in source language
            transcription = await self.transcribe_audio(
                audio_data, source_language, medical_context=True
            )
            
            # Translate medical content
            translation = await self._translate_medical_content(
                transcription["transcription"],
                source_language,
                target_language
            )
            
            # Generate response in target language
            response = await self.generate_speech(
                translation["translated_text"],
                target_language,
                "general"
            )
            
            return {
                "original_transcription": transcription,
                "translation": translation,
                "response_audio": response,
                "languages": {
                    "source": source_language,
                    "target": target_language
                }
            }
            
        except Exception as e:
            logger.error(f"Multilingual consultation failed: {e}")
            return {"error": str(e)}
    
    async def _translate_medical_content(
        self,
        text: str,
        source_language: str,
        target_language: str
    ) -> Dict[str, Any]:
        """Translate medical content with context preservation"""
        
        # In practice, use a medical translation service
        # This is a simplified implementation
        return {
            "original_text": text,
            "translated_text": f"[Translated to {target_language}]: {text}",
            "confidence": 0.8,
            "medical_terms_preserved": True
        } 