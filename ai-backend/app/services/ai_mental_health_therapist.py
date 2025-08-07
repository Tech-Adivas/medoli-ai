"""
AI Mental Health Therapist Service
Evidence-based therapy sessions, crisis detection, and comprehensive mental health support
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
import numpy as np

logger = logging.getLogger(__name__)

class TherapyType(Enum):
    """Types of therapy approaches"""
    COGNITIVE_BEHAVIORAL = "cognitive_behavioral"
    DIALECTICAL_BEHAVIORAL = "dialectical_behavioral"
    MINDFULNESS_BASED = "mindfulness_based"
    ACCEPTANCE_COMMITMENT = "acceptance_commitment"
    PSYCHODYNAMIC = "psychodynamic"
    SOLUTION_FOCUSED = "solution_focused"
    TRAUMA_INFORMED = "trauma_informed"

class MentalHealthCondition(Enum):
    """Mental health conditions"""
    DEPRESSION = "depression"
    ANXIETY = "anxiety"
    PANIC_DISORDER = "panic_disorder"
    PTSD = "ptsd"
    BIPOLAR = "bipolar"
    OCD = "ocd"
    ADHD = "adhd"
    EATING_DISORDER = "eating_disorder"
    SUBSTANCE_USE = "substance_use"
    GRIEF = "grief"
    RELATIONSHIP_ISSUES = "relationship_issues"

class CrisisLevel(Enum):
    """Crisis severity levels"""
    NO_RISK = "no_risk"
    LOW_RISK = "low_risk"
    MODERATE_RISK = "moderate_risk"
    HIGH_RISK = "high_risk"
    IMMINENT_DANGER = "imminent_danger"
    EMERGENCY = "emergency"

class SessionType(Enum):
    """Types of therapy sessions"""
    INITIAL_ASSESSMENT = "initial_assessment"
    REGULAR_SESSION = "regular_session"
    CRISIS_INTERVENTION = "crisis_intervention"
    CHECK_IN = "check_in"
    FOLLOW_UP = "follow_up"
    EMERGENCY = "emergency"

@dataclass
class MentalHealthAssessment:
    """Comprehensive mental health assessment"""
    assessment_id: str
    patient_id: str
    timestamp: datetime
    
    # Mood and emotion metrics
    mood_rating: int  # 1-10 scale
    anxiety_level: int  # 1-10 scale
    depression_score: float  # PHQ-9 equivalent
    stress_level: int  # 1-10 scale
    
    # Behavioral indicators
    sleep_quality: int  # 1-10 scale
    appetite_changes: str  # increased/decreased/normal
    social_engagement: int  # 1-10 scale
    work_functioning: int  # 1-10 scale
    
    # Risk factors
    suicidal_ideation: bool
    self_harm_thoughts: bool
    substance_use: bool
    social_isolation: bool
    
    # Protective factors
    social_support: int  # 1-10 scale
    coping_skills: int  # 1-10 scale
    treatment_engagement: int  # 1-10 scale
    
    # AI analysis
    crisis_risk_level: CrisisLevel
    recommended_interventions: List[str]
    follow_up_timeline: str

@dataclass
class TherapySession:
    """Individual therapy session record"""
    session_id: str
    patient_id: str
    session_type: SessionType
    therapy_approach: TherapyType
    start_time: datetime
    end_time: Optional[datetime]
    
    # Session content
    patient_concerns: List[str]
    therapeutic_goals: List[str]
    interventions_used: List[str]
    homework_assigned: List[str]
    
    # Progress tracking
    session_mood_start: int
    session_mood_end: int
    engagement_level: int
    breakthrough_moments: List[str]
    
    # AI analysis
    session_notes: str
    progress_assessment: str
    next_session_plan: str
    red_flags_identified: List[str]

class CognitiveDistortion(Enum):
    """Common cognitive distortions"""
    ALL_OR_NOTHING = "all_or_nothing"
    OVERGENERALIZATION = "overgeneralization"
    MENTAL_FILTER = "mental_filter"
    DISQUALIFYING_POSITIVE = "disqualifying_positive"
    JUMPING_CONCLUSIONS = "jumping_conclusions"
    MAGNIFICATION = "magnification"
    EMOTIONAL_REASONING = "emotional_reasoning"
    SHOULD_STATEMENTS = "should_statements"
    LABELING = "labeling"
    PERSONALIZATION = "personalization"

class AIMentalHealthTherapist:
    """AI-powered mental health therapist with evidence-based approaches"""
    
    def __init__(self):
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.patient_profiles: Dict[str, Dict[str, Any]] = {}
        self.therapy_techniques = self._initialize_therapy_techniques()
        self.crisis_protocols = self._initialize_crisis_protocols()
        self.assessment_tools = self._initialize_assessment_tools()
        
        # AI models for different aspects
        self.sentiment_analyzer = None  # Would load pre-trained model
        self.crisis_detector = None     # Would load specialized crisis detection model
        self.cognitive_distortion_detector = None
        
    def _initialize_therapy_techniques(self) -> Dict[TherapyType, Dict[str, Any]]:
        """Initialize evidence-based therapy techniques"""
        return {
            TherapyType.COGNITIVE_BEHAVIORAL: {
                "core_principles": [
                    "Thoughts, feelings, and behaviors are interconnected",
                    "Identify and challenge negative thought patterns",
                    "Develop healthy coping strategies",
                    "Practice behavioral activation"
                ],
                "techniques": [
                    "thought_record", "behavioral_activation", "exposure_therapy",
                    "cognitive_restructuring", "problem_solving", "mindfulness"
                ],
                "homework_activities": [
                    "Daily mood tracking", "Thought challenging worksheets",
                    "Behavioral experiments", "Pleasant activity scheduling"
                ]
            },
            TherapyType.DIALECTICAL_BEHAVIORAL: {
                "core_principles": [
                    "Mindfulness and acceptance",
                    "Distress tolerance skills",
                    "Emotion regulation",
                    "Interpersonal effectiveness"
                ],
                "techniques": [
                    "wise_mind", "distress_tolerance", "emotion_regulation",
                    "interpersonal_skills", "mindfulness_practice"
                ],
                "homework_activities": [
                    "Mindfulness exercises", "Distress tolerance practice",
                    "Emotion diary", "DEAR MAN communication practice"
                ]
            },
            TherapyType.TRAUMA_INFORMED: {
                "core_principles": [
                    "Safety and trustworthiness",
                    "Peer support and collaboration",
                    "Empowerment and choice",
                    "Cultural and gender responsiveness"
                ],
                "techniques": [
                    "grounding_techniques", "narrative_therapy", "emdr_elements",
                    "somatic_approaches", "strength_based_interventions"
                ],
                "homework_activities": [
                    "Grounding practice", "Self-care activities",
                    "Strength identification", "Safety planning"
                ]
            }
        }
    
    def _initialize_crisis_protocols(self) -> Dict[CrisisLevel, Dict[str, Any]]:
        """Initialize crisis intervention protocols"""
        return {
            CrisisLevel.NO_RISK: {
                "actions": ["Continue regular therapy", "Maintain current treatment plan"],
                "monitoring": "Standard check-ins",
                "escalation": False
            },
            CrisisLevel.LOW_RISK: {
                "actions": [
                    "Increase session frequency",
                    "Develop coping strategies",
                    "Strengthen support network"
                ],
                "monitoring": "Weekly check-ins",
                "escalation": False
            },
            CrisisLevel.MODERATE_RISK: {
                "actions": [
                    "Daily check-ins required",
                    "Safety planning",
                    "Consider medication evaluation",
                    "Involve support system"
                ],
                "monitoring": "Daily contact",
                "escalation": "Clinical team notification"
            },
            CrisisLevel.HIGH_RISK: {
                "actions": [
                    "Immediate safety assessment",
                    "Crisis intervention session",
                    "Emergency contact activation",
                    "Consider hospitalization"
                ],
                "monitoring": "Continuous monitoring",
                "escalation": "Emergency services standby"
            },
            CrisisLevel.IMMINENT_DANGER: {
                "actions": [
                    "EMERGENCY PROTOCOL ACTIVATION",
                    "Immediate emergency services contact",
                    "Safety plan implementation",
                    "Family/caregiver notification"
                ],
                "monitoring": "Immediate intervention required",
                "escalation": "911/Emergency services"
            }
        }
    
    def _initialize_assessment_tools(self) -> Dict[str, Dict[str, Any]]:
        """Initialize standardized assessment tools"""
        return {
            "PHQ9": {
                "name": "Patient Health Questionnaire-9",
                "purpose": "Depression screening",
                "questions": [
                    "Little interest or pleasure in doing things",
                    "Feeling down, depressed, or hopeless",
                    "Trouble falling/staying asleep or sleeping too much",
                    "Feeling tired or having little energy",
                    "Poor appetite or overeating",
                    "Feeling bad about yourself",
                    "Trouble concentrating",
                    "Moving/speaking slowly or being fidgety",
                    "Thoughts of self-harm"
                ],
                "scoring": {
                    "0-4": "Minimal depression",
                    "5-9": "Mild depression", 
                    "10-14": "Moderate depression",
                    "15-19": "Moderately severe depression",
                    "20-27": "Severe depression"
                }
            },
            "GAD7": {
                "name": "Generalized Anxiety Disorder-7",
                "purpose": "Anxiety screening",
                "questions": [
                    "Feeling nervous, anxious, or on edge",
                    "Not being able to stop or control worrying",
                    "Worrying too much about different things",
                    "Trouble relaxing",
                    "Being so restless it's hard to sit still",
                    "Becoming easily annoyed or irritable",
                    "Feeling afraid something awful might happen"
                ],
                "scoring": {
                    "0-4": "Minimal anxiety",
                    "5-9": "Mild anxiety",
                    "10-14": "Moderate anxiety", 
                    "15-21": "Severe anxiety"
                }
            }
        }
    
    async def conduct_initial_assessment(
        self, 
        patient_id: str,
        patient_responses: Dict[str, Any],
        session_context: Optional[Dict[str, Any]] = None
    ) -> MentalHealthAssessment:
        """Conduct comprehensive initial mental health assessment"""
        try:
            assessment_id = str(uuid4())
            
            # Analyze responses
            depression_score = await self._calculate_depression_score(patient_responses)
            anxiety_score = await self._calculate_anxiety_score(patient_responses)
            crisis_risk = await self._assess_crisis_risk(patient_responses)
            
            # Create assessment
            assessment = MentalHealthAssessment(
                assessment_id=assessment_id,
                patient_id=patient_id,
                timestamp=datetime.utcnow(),
                mood_rating=patient_responses.get('mood_rating', 5),
                anxiety_level=patient_responses.get('anxiety_level', 5),
                depression_score=depression_score,
                stress_level=patient_responses.get('stress_level', 5),
                sleep_quality=patient_responses.get('sleep_quality', 5),
                appetite_changes=patient_responses.get('appetite_changes', 'normal'),
                social_engagement=patient_responses.get('social_engagement', 5),
                work_functioning=patient_responses.get('work_functioning', 5),
                suicidal_ideation=patient_responses.get('suicidal_thoughts', False),
                self_harm_thoughts=patient_responses.get('self_harm_thoughts', False),
                substance_use=patient_responses.get('substance_use', False),
                social_isolation=patient_responses.get('social_isolation', False),
                social_support=patient_responses.get('social_support', 5),
                coping_skills=patient_responses.get('coping_skills', 5),
                treatment_engagement=patient_responses.get('treatment_readiness', 8),
                crisis_risk_level=crisis_risk,
                recommended_interventions=await self._generate_treatment_recommendations(
                    depression_score, anxiety_score, crisis_risk
                ),
                follow_up_timeline=self._determine_follow_up_timeline(crisis_risk)
            )
            
            # Store patient profile
            self.patient_profiles[patient_id] = {
                "latest_assessment": assessment,
                "treatment_history": [],
                "session_history": [],
                "crisis_episodes": [],
                "progress_metrics": {}
            }
            
            logger.info(f"Initial mental health assessment completed for patient {patient_id}")
            return assessment
            
        except Exception as e:
            logger.error(f"Initial assessment failed: {e}")
            raise
    
    async def conduct_therapy_session(
        self,
        patient_id: str,
        session_type: SessionType,
        therapy_approach: TherapyType,
        patient_input: str,
        session_goals: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Conduct AI-powered therapy session"""
        try:
            session_id = str(uuid4())
            start_time = datetime.utcnow()
            
            # Get patient context
            patient_profile = self.patient_profiles.get(patient_id, {})
            latest_assessment = patient_profile.get('latest_assessment')
            
            # Initialize session
            session_data = {
                "session_id": session_id,
                "patient_id": patient_id,
                "session_type": session_type,
                "therapy_approach": therapy_approach,
                "start_time": start_time,
                "conversation_log": [],
                "interventions_applied": [],
                "progress_notes": []
            }
            
            # Analyze current emotional state
            current_mood = await self._analyze_current_mood(patient_input)
            session_data["initial_mood"] = current_mood
            
            # Detect cognitive distortions
            distortions = await self._detect_cognitive_distortions(patient_input)
            if distortions:
                session_data["cognitive_distortions"] = distortions
            
            # Generate therapeutic response based on approach
            response = await self._generate_therapeutic_response(
                therapy_approach, patient_input, patient_profile, distortions
            )
            
            session_data["conversation_log"].append({
                "timestamp": datetime.utcnow(),
                "speaker": "patient",
                "content": patient_input,
                "mood_analysis": current_mood,
                "distortions_detected": distortions
            })
            
            session_data["conversation_log"].append({
                "timestamp": datetime.utcnow(),
                "speaker": "ai_therapist",
                "content": response["therapeutic_response"],
                "intervention_type": response["intervention_type"],
                "technique_used": response["technique_used"]
            })
            
            # Check for crisis indicators
            crisis_indicators = await self._check_crisis_indicators(patient_input, patient_profile)
            if crisis_indicators["risk_level"] != CrisisLevel.NO_RISK:
                crisis_response = await self._handle_crisis_situation(
                    patient_id, crisis_indicators, session_data
                )
                session_data["crisis_intervention"] = crisis_response
            
            # Generate session homework/activities
            homework = await self._generate_therapeutic_homework(
                therapy_approach, session_data, patient_profile
            )
            session_data["homework_assigned"] = homework
            
            # Store session
            self.active_sessions[session_id] = session_data
            
            # Update patient profile
            if patient_id in self.patient_profiles:
                self.patient_profiles[patient_id]["session_history"].append(session_data)
            
            return {
                "session_id": session_id,
                "therapeutic_response": response["therapeutic_response"],
                "intervention_summary": response["intervention_type"],
                "cognitive_insights": distortions,
                "homework_activities": homework,
                "crisis_assessment": crisis_indicators,
                "next_steps": response.get("next_steps", []),
                "session_progress": current_mood
            }
            
        except Exception as e:
            logger.error(f"Therapy session failed: {e}")
            raise
    
    async def _calculate_depression_score(self, responses: Dict[str, Any]) -> float:
        """Calculate depression score using PHQ-9 equivalent"""
        phq9_responses = responses.get('phq9_responses', [])
        if not phq9_responses:
            # Use general indicators
            mood = responses.get('mood_rating', 5)
            sleep = responses.get('sleep_quality', 5)
            energy = responses.get('energy_level', 5)
            
            # Simple scoring (would be more sophisticated in reality)
            score = (10 - mood) + (10 - sleep) + (10 - energy)
            return min(27, score)
        
        return sum(phq9_responses)
    
    async def _calculate_anxiety_score(self, responses: Dict[str, Any]) -> float:
        """Calculate anxiety score using GAD-7 equivalent"""
        gad7_responses = responses.get('gad7_responses', [])
        if not gad7_responses:
            anxiety = responses.get('anxiety_level', 5)
            worry = responses.get('worry_level', 5)
            restlessness = responses.get('restlessness', 5)
            
            score = anxiety + worry + restlessness
            return min(21, score)
        
        return sum(gad7_responses)
    
    async def _assess_crisis_risk(self, responses: Dict[str, Any]) -> CrisisLevel:
        """Assess crisis risk level based on responses"""
        risk_factors = 0
        
        # High-risk indicators
        if responses.get('suicidal_thoughts', False):
            risk_factors += 3
        if responses.get('self_harm_thoughts', False):
            risk_factors += 2
        if responses.get('social_isolation', True):
            risk_factors += 1
        if responses.get('substance_use', False):
            risk_factors += 2
        if responses.get('mood_rating', 5) <= 2:
            risk_factors += 2
        if responses.get('sleep_quality', 5) <= 2:
            risk_factors += 1
        
        # Protective factors (reduce risk)
        if responses.get('social_support', 5) >= 8:
            risk_factors -= 1
        if responses.get('treatment_readiness', 5) >= 8:
            risk_factors -= 1
        if responses.get('coping_skills', 5) >= 7:
            risk_factors -= 1
        
        # Determine risk level
        if risk_factors >= 7:
            return CrisisLevel.IMMINENT_DANGER
        elif risk_factors >= 5:
            return CrisisLevel.HIGH_RISK
        elif risk_factors >= 3:
            return CrisisLevel.MODERATE_RISK
        elif risk_factors >= 1:
            return CrisisLevel.LOW_RISK
        else:
            return CrisisLevel.NO_RISK
    
    async def _generate_treatment_recommendations(
        self, depression_score: float, anxiety_score: float, crisis_risk: CrisisLevel
    ) -> List[str]:
        """Generate evidence-based treatment recommendations"""
        recommendations = []
        
        # Depression-specific recommendations
        if depression_score >= 15:
            recommendations.extend([
                "Cognitive Behavioral Therapy (CBT) for depression",
                "Consider psychiatric evaluation for medication",
                "Behavioral activation interventions",
                "Social support enhancement"
            ])
        elif depression_score >= 10:
            recommendations.extend([
                "CBT or mindfulness-based therapy",
                "Lifestyle modifications (exercise, sleep hygiene)",
                "Social connection building"
            ])
        
        # Anxiety-specific recommendations
        if anxiety_score >= 15:
            recommendations.extend([
                "Anxiety-focused CBT",
                "Exposure therapy for specific phobias",
                "Relaxation and grounding techniques",
                "Consider anti-anxiety medication evaluation"
            ])
        elif anxiety_score >= 10:
            recommendations.extend([
                "Mindfulness-based stress reduction",
                "Cognitive restructuring for worry",
                "Progressive muscle relaxation"
            ])
        
        # Crisis-specific recommendations
        if crisis_risk in [CrisisLevel.HIGH_RISK, CrisisLevel.IMMINENT_DANGER]:
            recommendations.insert(0, "URGENT: Immediate crisis intervention required")
            recommendations.extend([
                "Safety planning and crisis management",
                "Emergency contact system activation",
                "Intensive outpatient support"
            ])
        
        return recommendations
    
    def _determine_follow_up_timeline(self, crisis_risk: CrisisLevel) -> str:
        """Determine appropriate follow-up timeline based on risk"""
        timelines = {
            CrisisLevel.NO_RISK: "2-4 weeks",
            CrisisLevel.LOW_RISK: "1-2 weeks", 
            CrisisLevel.MODERATE_RISK: "3-7 days",
            CrisisLevel.HIGH_RISK: "24-48 hours",
            CrisisLevel.IMMINENT_DANGER: "Immediate - within hours"
        }
        return timelines.get(crisis_risk, "1-2 weeks")
    
    async def _analyze_current_mood(self, patient_input: str) -> Dict[str, Any]:
        """Analyze current emotional state from patient input"""
        # Emotion detection keywords (simplified - would use NLP model in reality)
        emotion_keywords = {
            "anxious": ["anxious", "worried", "nervous", "stressed", "panic"],
            "depressed": ["sad", "hopeless", "empty", "worthless", "down"],
            "angry": ["angry", "frustrated", "irritated", "mad", "furious"],
            "happy": ["happy", "good", "better", "positive", "hopeful"],
            "fearful": ["scared", "afraid", "terrified", "frightened"],
            "overwhelmed": ["overwhelmed", "too much", "can't cope", "drowning"]
        }
        
        detected_emotions = []
        text_lower = patient_input.lower()
        
        for emotion, keywords in emotion_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                detected_emotions.append(emotion)
        
        # Estimate mood rating
        if "hopeless" in text_lower or "worthless" in text_lower:
            mood_rating = 2
        elif any(word in text_lower for word in ["sad", "down", "depressed"]):
            mood_rating = 3
        elif any(word in text_lower for word in ["anxious", "worried", "stressed"]):
            mood_rating = 4
        elif any(word in text_lower for word in ["okay", "fine", "stable"]):
            mood_rating = 5
        elif any(word in text_lower for word in ["good", "better", "positive"]):
            mood_rating = 7
        else:
            mood_rating = 5  # Neutral default
        
        return {
            "detected_emotions": detected_emotions,
            "mood_rating": mood_rating,
            "emotional_intensity": len(detected_emotions),
            "primary_emotion": detected_emotions[0] if detected_emotions else "neutral"
        }
    
    async def _detect_cognitive_distortions(self, patient_input: str) -> List[Dict[str, Any]]:
        """Detect cognitive distortions in patient statements"""
        distortions = []
        text_lower = patient_input.lower()
        
        # All-or-nothing thinking
        if any(word in text_lower for word in ["always", "never", "everyone", "nobody", "everything", "nothing"]):
            distortions.append({
                "type": CognitiveDistortion.ALL_OR_NOTHING,
                "evidence": "Use of absolute terms",
                "challenge": "Are there any exceptions to this? What would be a more balanced way to think about this?"
            })
        
        # Catastrophizing
        if any(phrase in text_lower for phrase in ["worst thing", "disaster", "terrible", "awful", "catastrophe"]):
            distortions.append({
                "type": CognitiveDistortion.MAGNIFICATION,
                "evidence": "Catastrophic language",
                "challenge": "What's the most realistic outcome? How likely is the worst-case scenario?"
            })
        
        # Mind reading
        if any(phrase in text_lower for phrase in ["they think", "he thinks", "she thinks", "they hate me"]):
            distortions.append({
                "type": CognitiveDistortion.JUMPING_CONCLUSIONS,
                "evidence": "Assuming others' thoughts",
                "challenge": "What evidence do you have for this? Could there be other explanations?"
            })
        
        # Should statements
        if any(word in text_lower for word in ["should", "must", "have to", "ought to"]):
            distortions.append({
                "type": CognitiveDistortion.SHOULD_STATEMENTS,
                "evidence": "Rigid expectations",
                "challenge": "What would be more flexible? What would you tell a friend in this situation?"
            })
        
        return distortions
    
    async def _generate_therapeutic_response(
        self,
        therapy_approach: TherapyType,
        patient_input: str,
        patient_profile: Dict[str, Any],
        distortions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate therapeutic response based on chosen approach"""
        
        if therapy_approach == TherapyType.COGNITIVE_BEHAVIORAL:
            return await self._generate_cbt_response(patient_input, patient_profile, distortions)
        elif therapy_approach == TherapyType.DIALECTICAL_BEHAVIORAL:
            return await self._generate_dbt_response(patient_input, patient_profile)
        elif therapy_approach == TherapyType.MINDFULNESS_BASED:
            return await self._generate_mindfulness_response(patient_input, patient_profile)
        else:
            return await self._generate_general_therapeutic_response(patient_input, patient_profile)
    
    async def _generate_cbt_response(
        self, patient_input: str, patient_profile: Dict[str, Any], distortions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate CBT-focused therapeutic response"""
        
        responses = []
        
        # Validate emotions first
        responses.append("I hear that you're going through a difficult time right now, and your feelings are completely valid.")
        
        # Address cognitive distortions if present
        if distortions:
            distortion = distortions[0]  # Focus on first one
            responses.append(f"I notice some thoughts that might be contributing to your distress. {distortion['challenge']}")
        
        # Explore thoughts-feelings connection
        responses.append("Let's explore the connection between your thoughts and feelings. What thoughts were going through your mind when you felt this way?")
        
        # Provide coping strategy
        responses.append("One technique that might help is the 'thought record' - writing down the situation, your automatic thoughts, emotions, and then challenging those thoughts with evidence.")
        
        therapeutic_response = " ".join(responses)
        
        return {
            "therapeutic_response": therapeutic_response,
            "intervention_type": "Cognitive Restructuring",
            "technique_used": "Thought challenging and validation",
            "next_steps": [
                "Complete a thought record for this situation",
                "Practice identifying thoughts vs. facts",
                "Notice patterns in thinking styles"
            ]
        }
    
    async def _generate_dbt_response(
        self, patient_input: str, patient_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate DBT-focused therapeutic response"""
        
        responses = []
        
        # Validation
        responses.append("Your feelings make complete sense given what you're experiencing. Thank you for sharing this with me.")
        
        # Wise mind approach
        responses.append("Let's try to access your 'wise mind' - the place where your emotional mind and rational mind meet. What does your wise mind tell you about this situation?")
        
        # Distress tolerance
        if "overwhelming" in patient_input.lower() or "can't handle" in patient_input.lower():
            responses.append("When emotions feel overwhelming, we can use distress tolerance skills. Try the TIPP technique: Temperature (cold water on face), Intense exercise, Paced breathing, or Progressive muscle relaxation.")
        
        therapeutic_response = " ".join(responses)
        
        return {
            "therapeutic_response": therapeutic_response,
            "intervention_type": "Dialectical Behavior Therapy",
            "technique_used": "Validation and distress tolerance",
            "next_steps": [
                "Practice wise mind meditation",
                "Use TIPP technique when distressed",
                "Keep an emotion diary"
            ]
        }
    
    async def _generate_mindfulness_response(
        self, patient_input: str, patient_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate mindfulness-based therapeutic response"""
        
        responses = []
        
        # Present moment awareness
        responses.append("Let's bring our attention to this present moment. Notice that right now, in this conversation, you are safe.")
        
        # Mindful observation
        responses.append("Can you observe these difficult thoughts and feelings with curiosity rather than judgment? They're like clouds passing through the sky of your awareness.")
        
        # Breathing exercise
        responses.append("Try this: Take three slow, deep breaths with me. Breathe in for 4 counts, hold for 4, breathe out for 6. This activates your body's relaxation response.")
        
        therapeutic_response = " ".join(responses)
        
        return {
            "therapeutic_response": therapeutic_response,
            "intervention_type": "Mindfulness-Based Intervention",
            "technique_used": "Present moment awareness and breathing",
            "next_steps": [
                "Practice daily mindfulness meditation (5-10 minutes)",
                "Use mindful breathing during stress",
                "Try body scan relaxation"
            ]
        }
    
    async def _generate_general_therapeutic_response(
        self, patient_input: str, patient_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate general supportive therapeutic response"""
        
        responses = []
        
        # Empathetic reflection
        responses.append("It sounds like you're dealing with some really challenging feelings right now. That takes courage to share.")
        
        # Explore and clarify
        responses.append("Can you tell me more about what this experience has been like for you?")
        
        # Strength-based approach
        responses.append("I'm curious about times when you've faced difficulties before - what helped you get through those situations?")
        
        therapeutic_response = " ".join(responses)
        
        return {
            "therapeutic_response": therapeutic_response,
            "intervention_type": "Supportive Therapy",
            "technique_used": "Empathetic reflection and strength exploration",
            "next_steps": [
                "Reflect on personal strengths and resources",
                "Consider support systems available",
                "Practice self-compassion"
            ]
        }
    
    async def _check_crisis_indicators(
        self, patient_input: str, patient_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Check for crisis indicators in patient input"""
        
        crisis_indicators = {
            "suicidal_ideation": False,
            "self_harm": False,
            "substance_abuse": False,
            "psychosis": False,
            "severe_depression": False,
            "risk_level": CrisisLevel.NO_RISK,
            "immediate_action_required": False
        }
        
        text_lower = patient_input.lower()
        
        # Suicidal ideation keywords
        suicide_keywords = [
            "kill myself", "end my life", "don't want to live", "better off dead",
            "suicide", "suicidal", "ending it all", "can't go on"
        ]
        
        if any(keyword in text_lower for keyword in suicide_keywords):
            crisis_indicators["suicidal_ideation"] = True
            crisis_indicators["risk_level"] = CrisisLevel.HIGH_RISK
            crisis_indicators["immediate_action_required"] = True
        
        # Self-harm keywords
        self_harm_keywords = [
            "hurt myself", "cut myself", "self harm", "self-harm", "cutting"
        ]
        
        if any(keyword in text_lower for keyword in self_harm_keywords):
            crisis_indicators["self_harm"] = True
            crisis_indicators["risk_level"] = CrisisLevel.MODERATE_RISK
        
        # Severe distress indicators
        severe_distress = [
            "can't take it anymore", "losing my mind", "going crazy",
            "completely hopeless", "no point in living"
        ]
        
        if any(phrase in text_lower for phrase in severe_distress):
            crisis_indicators["severe_depression"] = True
            if crisis_indicators["risk_level"] == CrisisLevel.NO_RISK:
                crisis_indicators["risk_level"] = CrisisLevel.MODERATE_RISK
        
        return crisis_indicators
    
    async def _handle_crisis_situation(
        self, patient_id: str, crisis_indicators: Dict[str, Any], session_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Handle crisis situation with appropriate interventions"""
        
        crisis_response = {
            "crisis_level": crisis_indicators["risk_level"],
            "interventions_applied": [],
            "safety_plan_activated": False,
            "emergency_contacts_notified": False,
            "follow_up_scheduled": None
        }
        
        risk_level = crisis_indicators["risk_level"]
        
        if risk_level in [CrisisLevel.HIGH_RISK, CrisisLevel.IMMINENT_DANGER]:
            # Immediate safety assessment
            crisis_response["interventions_applied"].extend([
                "Immediate safety assessment",
                "Suicide risk evaluation",
                "Crisis intervention dialogue",
                "Safety planning"
            ])
            
            # Safety plan activation
            crisis_response["safety_plan_activated"] = True
            
            # Emergency protocols
            if risk_level == CrisisLevel.IMMINENT_DANGER:
                crisis_response["emergency_contacts_notified"] = True
                crisis_response["interventions_applied"].append("Emergency services notification")
            
            # Immediate follow-up
            crisis_response["follow_up_scheduled"] = "Within 24 hours"
            
        elif risk_level == CrisisLevel.MODERATE_RISK:
            crisis_response["interventions_applied"].extend([
                "Enhanced safety planning",
                "Increased monitoring",
                "Coping skills reinforcement"
            ])
            crisis_response["follow_up_scheduled"] = "Within 48-72 hours"
        
        # Log crisis episode
        if patient_id in self.patient_profiles:
            self.patient_profiles[patient_id]["crisis_episodes"].append({
                "timestamp": datetime.utcnow(),
                "crisis_level": risk_level,
                "indicators": crisis_indicators,
                "response": crisis_response
            })
        
        logger.warning(
            f"Crisis situation detected",
            patient_id=patient_id,
            crisis_level=risk_level.value,
            immediate_action=crisis_indicators["immediate_action_required"]
        )
        
        return crisis_response
    
    async def _generate_therapeutic_homework(
        self,
        therapy_approach: TherapyType,
        session_data: Dict[str, Any],
        patient_profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate therapeutic homework assignments"""
        
        homework = []
        
        if therapy_approach == TherapyType.COGNITIVE_BEHAVIORAL:
            homework.extend([
                {
                    "activity": "Daily Thought Record",
                    "description": "Track situations, thoughts, emotions, and behaviors daily",
                    "frequency": "Daily for 1 week",
                    "materials": "Thought record worksheet"
                },
                {
                    "activity": "Behavioral Activation",
                    "description": "Schedule and complete 2 pleasant activities",
                    "frequency": "2x this week",
                    "materials": "Activity scheduling sheet"
                }
            ])
        
        elif therapy_approach == TherapyType.DIALECTICAL_BEHAVIORAL:
            homework.extend([
                {
                    "activity": "Mindfulness Practice",
                    "description": "10-minute daily mindfulness meditation",
                    "frequency": "Daily",
                    "materials": "Meditation app or guided audio"
                },
                {
                    "activity": "Distress Tolerance Skills",
                    "description": "Practice TIPP technique when stressed",
                    "frequency": "As needed",
                    "materials": "Skill reminder card"
                }
            ])
        
        elif therapy_approach == TherapyType.MINDFULNESS_BASED:
            homework.extend([
                {
                    "activity": "Body Scan Meditation",
                    "description": "20-minute body scan practice",
                    "frequency": "3x this week",
                    "materials": "Guided body scan recording"
                },
                {
                    "activity": "Mindful Daily Activities",
                    "description": "Choose one daily activity to do mindfully",
                    "frequency": "Daily",
                    "materials": "None required"
                }
            ])
        
        return homework

# Global service instance
ai_mental_health_therapist = AIMentalHealthTherapist() 