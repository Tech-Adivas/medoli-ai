"""
Ambient Clinical Intelligence Service
Always-listening AI for automatic documentation and clinical workflow optimization
"""

from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field
import asyncio
import logging
import json
import re
from uuid import uuid4
import speech_recognition as sr
from pydub import AudioSegment
import numpy as np

logger = logging.getLogger(__name__)

class ConversationType(Enum):
    """Types of clinical conversations"""
    DOCTOR_PATIENT = "doctor_patient"
    NURSE_PATIENT = "nurse_patient"
    DOCTOR_NURSE = "doctor_nurse"
    MULTIDISCIPLINARY = "multidisciplinary"
    PATIENT_FAMILY = "patient_family"
    HANDOFF = "handoff"
    EMERGENCY = "emergency"

class DocumentationType(Enum):
    """Types of auto-generated documentation"""
    PROGRESS_NOTE = "progress_note"
    NURSING_NOTE = "nursing_note"
    DISCHARGE_SUMMARY = "discharge_summary"
    PROCEDURE_NOTE = "procedure_note"
    CONSULTATION_NOTE = "consultation_note"
    HANDOFF_NOTE = "handoff_note"

class ConversationStatus(Enum):
    """Status of conversation processing"""
    LISTENING = "listening"
    PROCESSING = "processing"
    DOCUMENTED = "documented"
    REVIEWED = "reviewed"
    COMPLETED = "completed"
    ERROR = "error"

@dataclass
class Speaker:
    """Speaker identification and profile"""
    speaker_id: str
    name: str
    role: str  # doctor, nurse, patient, family
    confidence: float
    voice_pattern: Optional[Dict[str, Any]] = None

@dataclass
class ConversationSegment:
    """Individual segment of conversation"""
    segment_id: str
    timestamp: datetime
    speaker: Speaker
    text: str
    confidence: float
    medical_entities: List[str] = field(default_factory=list)
    sentiment: Optional[str] = None
    clinical_significance: float = 0.0

@dataclass
class ClinicalConversation:
    """Complete clinical conversation session"""
    conversation_id: str
    room_number: str
    start_time: datetime
    end_time: Optional[datetime]
    conversation_type: ConversationType
    participants: List[Speaker]
    segments: List[ConversationSegment]
    status: ConversationStatus
    
    # Generated content
    auto_documentation: Optional[Dict[str, Any]] = None
    billing_codes: List[str] = field(default_factory=list)
    follow_up_items: List[str] = field(default_factory=list)
    quality_metrics: Optional[Dict[str, float]] = None

class AmbientClinicalIntelligence:
    """Ambient clinical intelligence for healthcare environments"""
    
    def __init__(self):
        self.active_conversations: Dict[str, ClinicalConversation] = {}
        self.speech_recognizer = sr.Recognizer()
        self.voice_patterns = {}
        self.medical_vocabulary = self._load_medical_vocabulary()
        self.documentation_templates = self._load_documentation_templates()
        
    def _load_medical_vocabulary(self) -> Dict[str, List[str]]:
        """Load medical vocabulary for entity recognition"""
        return {
            "symptoms": [
                "chest pain", "shortness of breath", "nausea", "vomiting", "fever",
                "headache", "dizziness", "fatigue", "abdominal pain", "back pain"
            ],
            "procedures": [
                "ecg", "chest x-ray", "blood work", "ct scan", "mri", "ultrasound",
                "biopsy", "surgery", "catheterization", "endoscopy"
            ],
            "medications": [
                "aspirin", "lisinopril", "metformin", "warfarin", "insulin",
                "morphine", "antibiotics", "steroids", "chemotherapy"
            ],
            "assessments": [
                "stable", "improving", "worsening", "critical", "guarded",
                "satisfactory", "concerning", "urgent", "emergent"
            ]
        }
    
    def _load_documentation_templates(self) -> Dict[DocumentationType, str]:
        """Load templates for different document types"""
        return {
            DocumentationType.PROGRESS_NOTE: """
SUBJECTIVE:
{subjective_findings}

OBJECTIVE:
{objective_findings}

ASSESSMENT:
{assessment}

PLAN:
{plan}
""",
            DocumentationType.NURSING_NOTE: """
PATIENT ASSESSMENT:
{patient_assessment}

INTERVENTIONS PROVIDED:
{interventions}

PATIENT RESPONSE:
{patient_response}

PLAN OF CARE:
{plan_of_care}
""",
            DocumentationType.DISCHARGE_SUMMARY: """
REASON FOR HOSPITALIZATION:
{admission_reason}

HOSPITAL COURSE:
{hospital_course}

DISCHARGE CONDITION:
{discharge_condition}

DISCHARGE INSTRUCTIONS:
{discharge_instructions}

FOLLOW-UP CARE:
{follow_up}
"""
        }
    
    async def start_room_monitoring(
        self, 
        room_number: str,
        expected_participants: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """Start monitoring a patient room for conversations"""
        try:
            conversation_id = f"conv_{room_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Initialize conversation
            conversation = ClinicalConversation(
                conversation_id=conversation_id,
                room_number=room_number,
                start_time=datetime.utcnow(),
                end_time=None,
                conversation_type=ConversationType.DOCTOR_PATIENT,  # Default, will be detected
                participants=[],
                segments=[],
                status=ConversationStatus.LISTENING
            )
            
            # Add expected participants if provided
            if expected_participants:
                for participant in expected_participants:
                    speaker = Speaker(
                        speaker_id=participant.get('id', str(uuid4())),
                        name=participant.get('name', 'Unknown'),
                        role=participant.get('role', 'unknown'),
                        confidence=1.0
                    )
                    conversation.participants.append(speaker)
            
            self.active_conversations[conversation_id] = conversation
            
            logger.info(f"Started ambient monitoring for room {room_number}")
            return conversation_id
            
        except Exception as e:
            logger.error(f"Failed to start room monitoring: {e}")
            raise
    
    async def process_audio_stream(
        self, 
        conversation_id: str,
        audio_data: bytes,
        timestamp: datetime
    ) -> Optional[ConversationSegment]:
        """Process real-time audio stream and extract speech"""
        try:
            conversation = self.active_conversations.get(conversation_id)
            if not conversation:
                raise ValueError(f"Conversation {conversation_id} not found")
            
            # Convert audio data to text using speech recognition
            text = await self._speech_to_text(audio_data)
            if not text or len(text.strip()) < 3:
                return None
            
            # Identify speaker
            speaker = await self._identify_speaker(audio_data, conversation.participants)
            if not speaker:
                # Create unknown speaker
                speaker = Speaker(
                    speaker_id=str(uuid4()),
                    name="Unknown Speaker",
                    role="unknown",
                    confidence=0.5
                )
            
            # Create conversation segment
            segment = ConversationSegment(
                segment_id=str(uuid4()),
                timestamp=timestamp,
                speaker=speaker,
                text=text,
                confidence=0.85,  # Would be calculated from speech recognition
                medical_entities=await self._extract_medical_entities(text),
                sentiment=await self._analyze_sentiment(text),
                clinical_significance=await self._assess_clinical_significance(text)
            )
            
            # Add to conversation
            conversation.segments.append(segment)
            
            # Real-time processing for urgent content
            if segment.clinical_significance > 0.8:
                await self._handle_urgent_content(conversation, segment)
            
            logger.debug(f"Processed audio segment: {text[:50]}...")
            return segment
            
        except Exception as e:
            logger.error(f"Failed to process audio stream: {e}")
            return None
    
    async def _speech_to_text(self, audio_data: bytes) -> str:
        """Convert audio to text using speech recognition"""
        try:
            # In a real implementation, this would use advanced speech recognition
            # For now, we'll simulate the process
            await asyncio.sleep(0.1)  # Simulate processing time
            
            # Mock speech recognition result
            mock_texts = [
                "The patient reports chest pain that started this morning",
                "I'd like to order an ECG and chest X-ray",
                "His blood pressure is 150 over 90",
                "Let's increase the Lisinopril to 15 milligrams daily",
                "Patient understands the discharge instructions"
            ]
            
            # Return random mock text for demo purposes
            import random
            return random.choice(mock_texts)
            
        except Exception as e:
            logger.error(f"Speech to text conversion failed: {e}")
            return ""
    
    async def _identify_speaker(
        self, 
        audio_data: bytes, 
        known_participants: List[Speaker]
    ) -> Optional[Speaker]:
        """Identify speaker using voice pattern matching"""
        try:
            # Extract voice features (pitch, formants, etc.)
            voice_features = await self._extract_voice_features(audio_data)
            
            # Compare with known participants
            best_match = None
            highest_confidence = 0.0
            
            for participant in known_participants:
                if participant.voice_pattern:
                    similarity = await self._compare_voice_patterns(
                        voice_features, 
                        participant.voice_pattern
                    )
                    if similarity > highest_confidence:
                        highest_confidence = similarity
                        best_match = participant
            
            # Return match if confidence is high enough
            if best_match and highest_confidence > 0.7:
                best_match.confidence = highest_confidence
                return best_match
            
            return None
            
        except Exception as e:
            logger.error(f"Speaker identification failed: {e}")
            return None
    
    async def _extract_voice_features(self, audio_data: bytes) -> Dict[str, float]:
        """Extract voice characteristics for speaker identification"""
        # In a real implementation, this would extract:
        # - Fundamental frequency (pitch)
        # - Formant frequencies
        # - Spectral characteristics
        # - Speaking rate and rhythm
        
        return {
            "fundamental_frequency": 150.0,
            "formant_f1": 800.0,
            "formant_f2": 1200.0,
            "speaking_rate": 150.0,  # words per minute
            "voice_quality": 0.8
        }
    
    async def _compare_voice_patterns(
        self, 
        features1: Dict[str, float], 
        features2: Dict[str, float]
    ) -> float:
        """Compare voice patterns and return similarity score"""
        # Simple similarity calculation (would be more sophisticated in reality)
        similarities = []
        
        for feature in features1:
            if feature in features2:
                diff = abs(features1[feature] - features2[feature])
                max_val = max(features1[feature], features2[feature])
                similarity = 1.0 - (diff / max_val) if max_val > 0 else 1.0
                similarities.append(similarity)
        
        return sum(similarities) / len(similarities) if similarities else 0.0
    
    async def _extract_medical_entities(self, text: str) -> List[str]:
        """Extract medical entities from conversation text"""
        entities = []
        text_lower = text.lower()
        
        for category, terms in self.medical_vocabulary.items():
            for term in terms:
                if term.lower() in text_lower:
                    entities.append(f"{category}:{term}")
        
        return entities
    
    async def _analyze_sentiment(self, text: str) -> str:
        """Analyze sentiment of conversation segment"""
        # Simple sentiment analysis (would use advanced NLP in reality)
        positive_words = ["better", "good", "improving", "stable", "comfortable"]
        negative_words = ["worse", "pain", "concerning", "critical", "worried"]
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"
    
    async def _assess_clinical_significance(self, text: str) -> float:
        """Assess clinical significance of conversation segment"""
        # Keywords that indicate high clinical significance
        high_significance_keywords = [
            "emergency", "urgent", "critical", "chest pain", "shortness of breath",
            "bleeding", "allergic reaction", "code blue", "stat"
        ]
        
        moderate_significance_keywords = [
            "diagnosis", "treatment plan", "medication", "surgery", "procedure",
            "discharge", "follow-up", "consultation"
        ]
        
        text_lower = text.lower()
        
        # Check for high significance keywords
        high_matches = sum(1 for keyword in high_significance_keywords if keyword in text_lower)
        if high_matches > 0:
            return min(1.0, 0.8 + (high_matches * 0.1))
        
        # Check for moderate significance keywords
        moderate_matches = sum(1 for keyword in moderate_significance_keywords if keyword in text_lower)
        if moderate_matches > 0:
            return min(0.7, 0.4 + (moderate_matches * 0.1))
        
        return 0.2  # Base significance for any clinical conversation
    
    async def _handle_urgent_content(
        self, 
        conversation: ClinicalConversation, 
        segment: ConversationSegment
    ):
        """Handle urgent clinical content in real-time"""
        logger.warning(
            f"Urgent clinical content detected",
            conversation_id=conversation.conversation_id,
            room_number=conversation.room_number,
            content=segment.text[:100],
            significance=segment.clinical_significance
        )
        
        # In a real implementation, this might:
        # - Send immediate alerts to clinical staff
        # - Trigger automated responses
        # - Escalate to charge nurse or attending physician
    
    async def generate_auto_documentation(
        self, 
        conversation_id: str,
        document_type: DocumentationType = DocumentationType.PROGRESS_NOTE
    ) -> Dict[str, Any]:
        """Generate automatic clinical documentation from conversation"""
        try:
            conversation = self.active_conversations.get(conversation_id)
            if not conversation:
                raise ValueError(f"Conversation {conversation_id} not found")
            
            conversation.status = ConversationStatus.PROCESSING
            
            # Analyze conversation segments
            subjective_info = await self._extract_subjective_information(conversation.segments)
            objective_info = await self._extract_objective_information(conversation.segments)
            assessment_info = await self._extract_assessment_information(conversation.segments)
            plan_info = await self._extract_plan_information(conversation.segments)
            
            # Generate documentation based on type
            if document_type == DocumentationType.PROGRESS_NOTE:
                documentation = self._generate_progress_note(
                    subjective_info, objective_info, assessment_info, plan_info
                )
            elif document_type == DocumentationType.NURSING_NOTE:
                documentation = self._generate_nursing_note(
                    subjective_info, objective_info, plan_info
                )
            else:
                documentation = self._generate_generic_note(
                    subjective_info, objective_info, assessment_info, plan_info
                )
            
            # Extract billing codes
            billing_codes = await self._extract_billing_codes(conversation.segments)
            
            # Generate follow-up items
            follow_up_items = await self._extract_follow_up_items(conversation.segments)
            
            # Calculate quality metrics
            quality_metrics = await self._calculate_quality_metrics(conversation)
            
            # Store generated content
            auto_doc_result = {
                "document_type": document_type.value,
                "content": documentation,
                "billing_codes": billing_codes,
                "follow_up_items": follow_up_items,
                "quality_metrics": quality_metrics,
                "generation_timestamp": datetime.utcnow(),
                "confidence": 0.89  # Would be calculated based on speech recognition confidence
            }
            
            conversation.auto_documentation = auto_doc_result
            conversation.billing_codes = billing_codes
            conversation.follow_up_items = follow_up_items
            conversation.quality_metrics = quality_metrics
            conversation.status = ConversationStatus.DOCUMENTED
            
            logger.info(f"Auto-documentation generated for conversation {conversation_id}")
            return auto_doc_result
            
        except Exception as e:
            logger.error(f"Auto-documentation generation failed: {e}")
            raise
    
    async def _extract_subjective_information(self, segments: List[ConversationSegment]) -> str:
        """Extract subjective information from conversation"""
        patient_statements = []
        
        for segment in segments:
            if segment.speaker.role == "patient":
                # Look for symptom descriptions and patient reports
                if any(entity.startswith("symptoms:") for entity in segment.medical_entities):
                    patient_statements.append(segment.text)
        
        return "\n".join(patient_statements) if patient_statements else "Patient reports feeling stable."
    
    async def _extract_objective_information(self, segments: List[ConversationSegment]) -> str:
        """Extract objective information from conversation"""
        objective_findings = []
        
        for segment in segments:
            if segment.speaker.role in ["doctor", "nurse"]:
                # Look for vital signs, test results, physical exam findings
                if any(entity.startswith("procedures:") or "vital" in segment.text.lower() for entity in segment.medical_entities):
                    objective_findings.append(segment.text)
        
        return "\n".join(objective_findings) if objective_findings else "Patient appears stable, no acute distress."
    
    async def _extract_assessment_information(self, segments: List[ConversationSegment]) -> str:
        """Extract assessment information from conversation"""
        assessments = []
        
        for segment in segments:
            if segment.speaker.role == "doctor":
                if any(entity.startswith("assessments:") for entity in segment.medical_entities):
                    assessments.append(segment.text)
        
        return "\n".join(assessments) if assessments else "Condition stable, continue current management."
    
    async def _extract_plan_information(self, segments: List[ConversationSegment]) -> str:
        """Extract plan information from conversation"""
        plan_items = []
        
        for segment in segments:
            if segment.speaker.role in ["doctor", "nurse"]:
                if any(entity.startswith("medications:") or "discharge" in segment.text.lower() for entity in segment.medical_entities):
                    plan_items.append(segment.text)
        
        return "\n".join(plan_items) if plan_items else "Continue current care plan."
    
    def _generate_progress_note(
        self, subjective: str, objective: str, assessment: str, plan: str
    ) -> str:
        """Generate SOAP progress note"""
        template = self.documentation_templates[DocumentationType.PROGRESS_NOTE]
        return template.format(
            subjective_findings=subjective,
            objective_findings=objective,
            assessment=assessment,
            plan=plan
        )
    
    def _generate_nursing_note(
        self, subjective: str, objective: str, plan: str
    ) -> str:
        """Generate nursing documentation"""
        template = self.documentation_templates[DocumentationType.NURSING_NOTE]
        return template.format(
            patient_assessment=f"{subjective}\n{objective}",
            interventions="Standard nursing interventions provided as per care plan",
            patient_response="Patient responsive to interventions",
            plan_of_care=plan
        )
    
    def _generate_generic_note(
        self, subjective: str, objective: str, assessment: str, plan: str
    ) -> str:
        """Generate generic clinical note"""
        return f"""
Clinical Note:

Patient Report: {subjective}

Clinical Findings: {objective}

Assessment: {assessment}

Plan: {plan}
"""
    
    async def _extract_billing_codes(self, segments: List[ConversationSegment]) -> List[str]:
        """Extract appropriate billing codes from conversation"""
        codes = []
        
        # Analyze conversation content for billing-relevant activities
        has_history_taking = any("history" in seg.text.lower() for seg in segments)
        has_physical_exam = any("exam" in seg.text.lower() or "assessment" in seg.text.lower() for seg in segments)
        has_medical_decision = any(seg.speaker.role == "doctor" and seg.clinical_significance > 0.5 for seg in segments)
        
        # Determine appropriate E&M code
        if has_history_taking and has_physical_exam and has_medical_decision:
            codes.append("99214 - Office visit, established patient, moderate complexity")
        elif has_history_taking and has_physical_exam:
            codes.append("99213 - Office visit, established patient, low complexity")
        else:
            codes.append("99212 - Office visit, established patient, straightforward")
        
        # Add procedure codes based on mentioned procedures
        for segment in segments:
            if "ecg" in segment.text.lower():
                codes.append("93000 - ECG interpretation")
            elif "x-ray" in segment.text.lower():
                codes.append("71020 - Chest X-ray")
        
        return codes
    
    async def _extract_follow_up_items(self, segments: List[ConversationSegment]) -> List[str]:
        """Extract follow-up items from conversation"""
        follow_ups = []
        
        for segment in segments:
            text_lower = segment.text.lower()
            
            if "follow up" in text_lower or "schedule" in text_lower:
                follow_ups.append(f"Schedule follow-up as discussed: {segment.text}")
            elif "lab" in text_lower and ("order" in text_lower or "draw" in text_lower):
                follow_ups.append(f"Laboratory studies ordered: {segment.text}")
            elif "medication" in text_lower and ("start" in text_lower or "change" in text_lower):
                follow_ups.append(f"Medication adjustment: {segment.text}")
        
        return follow_ups
    
    async def _calculate_quality_metrics(self, conversation: ClinicalConversation) -> Dict[str, float]:
        """Calculate quality metrics for the conversation"""
        total_segments = len(conversation.segments)
        if total_segments == 0:
            return {}
        
        # Communication clarity (based on speech recognition confidence)
        avg_confidence = sum(seg.confidence for seg in conversation.segments) / total_segments
        
        # Patient engagement (patient participation ratio)
        patient_segments = [seg for seg in conversation.segments if seg.speaker.role == "patient"]
        engagement_ratio = len(patient_segments) / total_segments
        
        # Clinical thoroughness (presence of key elements)
        has_history = any("history" in seg.text.lower() for seg in conversation.segments)
        has_assessment = any(seg.clinical_significance > 0.5 for seg in conversation.segments)
        has_plan = any("plan" in seg.text.lower() or "treatment" in seg.text.lower() for seg in conversation.segments)
        
        thoroughness = (has_history + has_assessment + has_plan) / 3
        
        return {
            "communication_clarity": avg_confidence * 10,  # Scale to 0-10
            "patient_engagement": engagement_ratio * 10,
            "clinical_thoroughness": thoroughness * 10,
            "overall_quality": ((avg_confidence + engagement_ratio + thoroughness) / 3) * 10
        }
    
    async def end_conversation(self, conversation_id: str) -> Dict[str, Any]:
        """End conversation monitoring and finalize documentation"""
        try:
            conversation = self.active_conversations.get(conversation_id)
            if not conversation:
                raise ValueError(f"Conversation {conversation_id} not found")
            
            conversation.end_time = datetime.utcnow()
            conversation.status = ConversationStatus.COMPLETED
            
            # Generate final documentation if not already done
            if not conversation.auto_documentation:
                await self.generate_auto_documentation(conversation_id)
            
            # Calculate final metrics
            duration_minutes = (conversation.end_time - conversation.start_time).total_seconds() / 60
            
            summary = {
                "conversation_id": conversation_id,
                "room_number": conversation.room_number,
                "duration_minutes": duration_minutes,
                "total_segments": len(conversation.segments),
                "participants": len(conversation.participants),
                "documentation_generated": conversation.auto_documentation is not None,
                "billing_codes_count": len(conversation.billing_codes),
                "follow_up_items_count": len(conversation.follow_up_items),
                "quality_score": conversation.quality_metrics.get("overall_quality", 0) if conversation.quality_metrics else 0
            }
            
            logger.info(f"Conversation {conversation_id} ended successfully")
            return summary
            
        except Exception as e:
            logger.error(f"Failed to end conversation: {e}")
            raise

# Global service instance
ambient_intelligence_service = AmbientClinicalIntelligence() 