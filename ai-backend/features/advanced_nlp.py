"""
Advanced Natural Language Processing for Medical AI
Includes medical entity extraction, sentiment analysis, clinical note processing,
and intelligent conversation understanding
"""

import re
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass
from enum import Enum
import spacy
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.chunk import ne_chunk
from nltk.tag import pos_tag
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from transformers import pipeline, AutoTokenizer, AutoModel
import torch
from collections import Counter, defaultdict
import pickle
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.download('vader_lexicon', quiet=True)
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)
    nltk.download('maxent_ne_chunker', quiet=True)
    nltk.download('words', quiet=True)
except:
    logger.warning("Some NLTK downloads failed - some features may be limited")

class EntityType(Enum):
    SYMPTOM = "symptom"
    DISEASE = "disease"
    MEDICATION = "medication"
    DOSAGE = "dosage"
    BODY_PART = "body_part"
    PROCEDURE = "procedure"
    LAB_TEST = "lab_test"
    VITAL_SIGN = "vital_sign"
    TEMPORAL = "temporal"
    SEVERITY = "severity"
    PERSON = "person"
    ORGANIZATION = "organization"

class SentimentType(Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    ANXIOUS = "anxious"
    CONCERNED = "concerned"
    HOPEFUL = "hopeful"

@dataclass
class MedicalEntity:
    text: str
    entity_type: EntityType
    start_pos: int
    end_pos: int
    confidence: float
    context: Optional[str] = None
    normalized_form: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

@dataclass
class SentimentAnalysis:
    overall_sentiment: SentimentType
    confidence: float
    emotional_indicators: List[str]
    anxiety_score: float
    concern_level: str
    key_phrases: List[str]
    sentiment_timeline: Optional[List[Dict[str, Any]]] = None

@dataclass
class ConversationContext:
    conversation_id: str
    user_id: str
    session_start: datetime
    messages: List[Dict[str, Any]]
    extracted_entities: List[MedicalEntity]
    conversation_summary: str
    topics_discussed: List[str]
    user_concerns: List[str]
    follow_up_needed: bool
    urgency_level: str

@dataclass
class ClinicalNote:
    note_id: str
    note_type: str
    timestamp: datetime
    content: str
    structured_data: Dict[str, Any]
    extracted_entities: List[MedicalEntity]
    key_findings: List[str]
    recommendations: List[str]
    icd_codes: List[str]
    confidence_score: float

class AdvancedNLP:
    """
    Advanced Natural Language Processing for Medical Applications
    """
    
    def __init__(self):
        self.sentiment_analyzer = SentimentIntensityAnalyzer()
        self.medical_entities_cache = {}
        self.conversation_contexts = {}
        
        # Initialize medical vocabularies
        self._initialize_medical_vocabularies()
        
        # Load or initialize models
        self._initialize_models()
        
        # Medical knowledge base
        self.medical_kb = self._load_medical_knowledge_base()
        
    def _initialize_medical_vocabularies(self):
        """Initialize medical vocabularies and dictionaries"""
        self.medical_vocabularies = {
            EntityType.SYMPTOM: {
                'pain', 'ache', 'fever', 'nausea', 'vomiting', 'diarrhea', 'constipation',
                'headache', 'dizziness', 'fatigue', 'weakness', 'shortness of breath',
                'chest pain', 'abdominal pain', 'back pain', 'joint pain', 'muscle pain',
                'cough', 'sore throat', 'runny nose', 'congestion', 'rash', 'itching',
                'swelling', 'bloating', 'heartburn', 'indigestion', 'loss of appetite',
                'weight loss', 'weight gain', 'insomnia', 'anxiety', 'depression',
                'confusion', 'memory loss', 'blurred vision', 'hearing loss', 'tinnitus'
            },
            EntityType.DISEASE: {
                'diabetes', 'hypertension', 'asthma', 'copd', 'pneumonia', 'bronchitis',
                'influenza', 'covid-19', 'heart disease', 'stroke', 'cancer', 'arthritis',
                'osteoporosis', 'depression', 'anxiety', 'migraine', 'epilepsy',
                'alzheimer', 'parkinson', 'kidney disease', 'liver disease', 'thyroid',
                'anemia', 'infection', 'allergy', 'eczema', 'psoriasis', 'gastritis',
                'ulcer', 'gallstones', 'appendicitis', 'hernia', 'fracture', 'sprain'
            },
            EntityType.MEDICATION: {
                'aspirin', 'ibuprofen', 'acetaminophen', 'metformin', 'insulin',
                'lisinopril', 'amlodipine', 'atorvastatin', 'simvastatin', 'omeprazole',
                'albuterol', 'prednisone', 'amoxicillin', 'azithromycin', 'ciprofloxacin',
                'levothyroxine', 'warfarin', 'clopidogrel', 'losartan', 'hydrochlorothiazide',
                'gabapentin', 'tramadol', 'oxycodone', 'morphine', 'fentanyl',
                'sertraline', 'fluoxetine', 'escitalopram', 'lorazepam', 'alprazolam'
            },
            EntityType.BODY_PART: {
                'head', 'neck', 'chest', 'abdomen', 'back', 'arm', 'leg', 'hand', 'foot',
                'heart', 'lung', 'liver', 'kidney', 'stomach', 'brain', 'eye', 'ear',
                'nose', 'throat', 'skin', 'muscle', 'bone', 'joint', 'spine', 'hip',
                'knee', 'ankle', 'shoulder', 'elbow', 'wrist', 'finger', 'toe'
            },
            EntityType.PROCEDURE: {
                'surgery', 'operation', 'biopsy', 'x-ray', 'ct scan', 'mri', 'ultrasound',
                'ecg', 'ekg', 'blood test', 'urine test', 'colonoscopy', 'endoscopy',
                'mammography', 'physical exam', 'vaccination', 'injection', 'iv',
                'catheter', 'dialysis', 'chemotherapy', 'radiation', 'transplant'
            },
            EntityType.LAB_TEST: {
                'blood glucose', 'hemoglobin', 'white blood cell', 'red blood cell',
                'platelet', 'cholesterol', 'triglyceride', 'creatinine', 'bun',
                'liver enzymes', 'thyroid function', 'psa', 'hemoglobin a1c',
                'vitamin d', 'vitamin b12', 'iron', 'ferritin', 'calcium', 'potassium'
            },
            EntityType.VITAL_SIGN: {
                'blood pressure', 'heart rate', 'pulse', 'temperature', 'respiratory rate',
                'oxygen saturation', 'weight', 'height', 'bmi', 'pulse oximetry'
            },
            EntityType.SEVERITY: {
                'mild', 'moderate', 'severe', 'critical', 'acute', 'chronic',
                'intermittent', 'constant', 'sharp', 'dull', 'throbbing', 'burning',
                'stabbing', 'cramping', 'aching', 'tender', 'sore'
            }
        }
        
        # Create combined vocabulary for faster lookup
        self.all_medical_terms = set()
        for entity_type, terms in self.medical_vocabularies.items():
            self.all_medical_terms.update(terms)
    
    def _initialize_models(self):
        """Initialize NLP models"""
        try:
            # Try to load spaCy model for medical NER
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                logger.warning("spaCy model not found. Some features may be limited.")
                self.nlp = None
            
            # Initialize transformers pipeline for medical NER
            try:
                self.medical_ner_pipeline = pipeline(
                    "ner",
                    model="d4data/biomedical-ner-all",
                    tokenizer="d4data/biomedical-ner-all",
                    aggregation_strategy="simple"
                )
            except Exception as e:
                logger.warning(f"Failed to load medical NER model: {e}")
                self.medical_ner_pipeline = None
            
            # Initialize sentiment analysis pipeline
            try:
                self.emotion_pipeline = pipeline(
                    "text-classification",
                    model="j-hartmann/emotion-english-distilroberta-base"
                )
            except Exception as e:
                logger.warning(f"Failed to load emotion model: {e}")
                self.emotion_pipeline = None
                
        except Exception as e:
            logger.error(f"Failed to initialize NLP models: {e}")
    
    def _load_medical_knowledge_base(self) -> Dict[str, Any]:
        """Load medical knowledge base for entity normalization"""
        # This would typically load from a comprehensive medical database
        # For now, we'll use a simplified version
        return {
            "symptom_synonyms": {
                "stomach ache": ["abdominal pain", "belly pain", "tummy ache"],
                "shortness of breath": ["dyspnea", "breathlessness", "difficulty breathing"],
                "chest pain": ["chest discomfort", "chest pressure", "angina"],
                "headache": ["head pain", "cephalgia", "migraine"],
                "joint pain": ["arthralgia", "joint ache", "joint stiffness"]
            },
            "disease_synonyms": {
                "high blood pressure": ["hypertension", "elevated bp"],
                "diabetes": ["diabetes mellitus", "high blood sugar"],
                "heart attack": ["myocardial infarction", "mi", "cardiac arrest"],
                "stroke": ["cerebrovascular accident", "cva", "brain attack"]
            },
            "severity_indicators": {
                "mild": ["slight", "minor", "little bit", "somewhat"],
                "moderate": ["medium", "fair", "noticeable", "considerable"],
                "severe": ["intense", "extreme", "unbearable", "excruciating", "terrible"]
            }
        }
    
    async def extract_medical_entities(
        self, 
        text: str, 
        context: Optional[str] = None
    ) -> List[MedicalEntity]:
        """
        Extract medical entities from text using multiple approaches
        """
        try:
            entities = []
            text_lower = text.lower()
            
            # Method 1: Rule-based extraction using medical vocabularies
            rule_based_entities = self._extract_entities_rule_based(text, text_lower)
            entities.extend(rule_based_entities)
            
            # Method 2: spaCy NER if available
            if self.nlp:
                spacy_entities = self._extract_entities_spacy(text)
                entities.extend(spacy_entities)
            
            # Method 3: Transformer-based medical NER if available
            if self.medical_ner_pipeline:
                transformer_entities = await self._extract_entities_transformer(text)
                entities.extend(transformer_entities)
            
            # Method 4: Pattern-based extraction for specific medical patterns
            pattern_entities = self._extract_entities_patterns(text)
            entities.extend(pattern_entities)
            
            # Deduplicate and merge overlapping entities
            entities = self._deduplicate_entities(entities)
            
            # Normalize entities using medical knowledge base
            entities = self._normalize_entities(entities)
            
            logger.info(f"Extracted {len(entities)} medical entities from text")
            return entities
            
        except Exception as e:
            logger.error(f"Failed to extract medical entities: {e}")
            return []
    
    def _extract_entities_rule_based(self, text: str, text_lower: str) -> List[MedicalEntity]:
        """Extract entities using rule-based approach with medical vocabularies"""
        entities = []
        
        for entity_type, vocabulary in self.medical_vocabularies.items():
            for term in vocabulary:
                # Find all occurrences of the term
                start_pos = 0
                while True:
                    pos = text_lower.find(term, start_pos)
                    if pos == -1:
                        break
                    
                    # Check word boundaries to avoid partial matches
                    if (pos == 0 or not text_lower[pos - 1].isalnum()) and \
                       (pos + len(term) == len(text_lower) or not text_lower[pos + len(term)].isalnum()):
                        
                        entities.append(MedicalEntity(
                            text=text[pos:pos + len(term)],
                            entity_type=entity_type,
                            start_pos=pos,
                            end_pos=pos + len(term),
                            confidence=0.8,  # Rule-based has medium confidence
                            context=self._extract_context(text, pos, pos + len(term))
                        ))
                    
                    start_pos = pos + 1
        
        return entities
    
    def _extract_entities_spacy(self, text: str) -> List[MedicalEntity]:
        """Extract entities using spaCy NER"""
        entities = []
        
        try:
            doc = self.nlp(text)
            
            for ent in doc.ents:
                # Map spaCy entity types to our medical entity types
                entity_type = self._map_spacy_entity_type(ent.label_)
                if entity_type:
                    entities.append(MedicalEntity(
                        text=ent.text,
                        entity_type=entity_type,
                        start_pos=ent.start_char,
                        end_pos=ent.end_char,
                        confidence=0.7,  # spaCy general model has medium confidence for medical
                        context=self._extract_context(text, ent.start_char, ent.end_char)
                    ))
        
        except Exception as e:
            logger.error(f"spaCy entity extraction failed: {e}")
        
        return entities
    
    async def _extract_entities_transformer(self, text: str) -> List[MedicalEntity]:
        """Extract entities using transformer-based medical NER"""
        entities = []
        
        try:
            results = self.medical_ner_pipeline(text)
            
            for result in results:
                entity_type = self._map_transformer_entity_type(result['entity_group'])
                if entity_type:
                    entities.append(MedicalEntity(
                        text=result['word'],
                        entity_type=entity_type,
                        start_pos=result['start'],
                        end_pos=result['end'],
                        confidence=result['score'],
                        context=self._extract_context(text, result['start'], result['end'])
                    ))
        
        except Exception as e:
            logger.error(f"Transformer entity extraction failed: {e}")
        
        return entities
    
    def _extract_entities_patterns(self, text: str) -> List[MedicalEntity]:
        """Extract entities using regex patterns for specific medical formats"""
        entities = []
        
        # Dosage patterns (e.g., "10mg", "5 tablets", "twice daily")
        dosage_patterns = [
            r'\b\d+\s*(mg|g|ml|tablets?|pills?|capsules?)\b',
            r'\b(once|twice|thrice|\d+\s*times?)\s+(daily|a day|per day)\b',
            r'\bevery\s+\d+\s+hours?\b'
        ]
        
        for pattern in dosage_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append(MedicalEntity(
                    text=match.group(),
                    entity_type=EntityType.DOSAGE,
                    start_pos=match.start(),
                    end_pos=match.end(),
                    confidence=0.9,  # Pattern-based has high confidence
                    context=self._extract_context(text, match.start(), match.end())
                ))
        
        # Vital signs patterns (e.g., "120/80", "98.6°F", "72 bpm")
        vital_patterns = [
            r'\b\d{2,3}/\d{2,3}\s*(mmHg)?\b',  # Blood pressure
            r'\b\d{2,3}\s*(bpm|beats per minute)\b',  # Heart rate
            r'\b\d{2,3}(\.\d)?\s*°?[FC]\b',  # Temperature
            r'\b\d{2,3}%\s*(oxygen|O2)?\b'  # Oxygen saturation
        ]
        
        for pattern in vital_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append(MedicalEntity(
                    text=match.group(),
                    entity_type=EntityType.VITAL_SIGN,
                    start_pos=match.start(),
                    end_pos=match.end(),
                    confidence=0.95,
                    context=self._extract_context(text, match.start(), match.end())
                ))
        
        # Temporal expressions (e.g., "for 3 days", "since last week")
        temporal_patterns = [
            r'\b(for|since|over|during)\s+\d+\s+(days?|weeks?|months?|years?)\b',
            r'\b(yesterday|today|tomorrow|last week|next week)\b',
            r'\b\d+\s+(days?|weeks?|months?|years?)\s+ago\b'
        ]
        
        for pattern in temporal_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append(MedicalEntity(
                    text=match.group(),
                    entity_type=EntityType.TEMPORAL,
                    start_pos=match.start(),
                    end_pos=match.end(),
                    confidence=0.85,
                    context=self._extract_context(text, match.start(), match.end())
                ))
        
        return entities
    
    def _extract_context(self, text: str, start_pos: int, end_pos: int, window: int = 50) -> str:
        """Extract context around an entity"""
        context_start = max(0, start_pos - window)
        context_end = min(len(text), end_pos + window)
        return text[context_start:context_end].strip()
    
    def _map_spacy_entity_type(self, spacy_label: str) -> Optional[EntityType]:
        """Map spaCy entity labels to our medical entity types"""
        mapping = {
            'PERSON': EntityType.PERSON,
            'ORG': EntityType.ORGANIZATION,
            'DATE': EntityType.TEMPORAL,
            'TIME': EntityType.TEMPORAL,
            'QUANTITY': EntityType.DOSAGE,
            'CARDINAL': EntityType.DOSAGE
        }
        return mapping.get(spacy_label)
    
    def _map_transformer_entity_type(self, transformer_label: str) -> Optional[EntityType]:
        """Map transformer entity labels to our medical entity types"""
        # This would depend on the specific medical NER model used
        mapping = {
            'DISEASE': EntityType.DISEASE,
            'SYMPTOM': EntityType.SYMPTOM,
            'MEDICATION': EntityType.MEDICATION,
            'ANATOMY': EntityType.BODY_PART,
            'PROCEDURE': EntityType.PROCEDURE,
            'LAB_TEST': EntityType.LAB_TEST
        }
        return mapping.get(transformer_label.upper())
    
    def _deduplicate_entities(self, entities: List[MedicalEntity]) -> List[MedicalEntity]:
        """Remove duplicate and overlapping entities"""
        if not entities:
            return entities
        
        # Sort entities by start position
        entities.sort(key=lambda x: (x.start_pos, x.end_pos))
        
        deduplicated = []
        for entity in entities:
            # Check if this entity overlaps with any existing entity
            overlaps = False
            for existing in deduplicated:
                if (entity.start_pos < existing.end_pos and 
                    entity.end_pos > existing.start_pos):
                    # Choose the entity with higher confidence
                    if entity.confidence > existing.confidence:
                        deduplicated.remove(existing)
                        deduplicated.append(entity)
                    overlaps = True
                    break
            
            if not overlaps:
                deduplicated.append(entity)
        
        return deduplicated
    
    def _normalize_entities(self, entities: List[MedicalEntity]) -> List[MedicalEntity]:
        """Normalize entities using medical knowledge base"""
        for entity in entities:
            if entity.entity_type == EntityType.SYMPTOM:
                normalized = self._normalize_symptom(entity.text.lower())
                if normalized:
                    entity.normalized_form = normalized
            elif entity.entity_type == EntityType.DISEASE:
                normalized = self._normalize_disease(entity.text.lower())
                if normalized:
                    entity.normalized_form = normalized
        
        return entities
    
    def _normalize_symptom(self, symptom: str) -> Optional[str]:
        """Normalize symptom to standard form"""
        synonyms = self.medical_kb.get("symptom_synonyms", {})
        for standard_form, synonym_list in synonyms.items():
            if symptom in synonym_list or symptom == standard_form:
                return standard_form
        return None
    
    def _normalize_disease(self, disease: str) -> Optional[str]:
        """Normalize disease to standard form"""
        synonyms = self.medical_kb.get("disease_synonyms", {})
        for standard_form, synonym_list in synonyms.items():
            if disease in synonym_list or disease == standard_form:
                return standard_form
        return None
    
    async def analyze_sentiment_and_emotion(self, text: str) -> SentimentAnalysis:
        """
        Analyze sentiment and emotional state from text
        """
        try:
            # Basic sentiment analysis using VADER
            vader_scores = self.sentiment_analyzer.polarity_scores(text)
            
            # Determine overall sentiment
            if vader_scores['compound'] >= 0.05:
                overall_sentiment = SentimentType.POSITIVE
            elif vader_scores['compound'] <= -0.05:
                overall_sentiment = SentimentType.NEGATIVE
            else:
                overall_sentiment = SentimentType.NEUTRAL
            
            # Analyze emotional indicators
            emotional_indicators = self._extract_emotional_indicators(text)
            
            # Calculate anxiety score
            anxiety_score = self._calculate_anxiety_score(text, emotional_indicators)
            
            # Determine concern level
            concern_level = self._determine_concern_level(text, anxiety_score)
            
            # Extract key phrases that indicate sentiment
            key_phrases = self._extract_sentiment_phrases(text)
            
            # Advanced emotion analysis using transformer if available
            if self.emotion_pipeline:
                try:
                    emotion_results = self.emotion_pipeline(text)
                    if emotion_results:
                        # Update sentiment based on emotion detection
                        emotion = emotion_results[0]['label'].lower()
                        if emotion in ['fear', 'sadness', 'anger']:
                            if overall_sentiment == SentimentType.NEUTRAL:
                                overall_sentiment = SentimentType.NEGATIVE
                        elif emotion in ['joy', 'surprise']:
                            if overall_sentiment == SentimentType.NEUTRAL:
                                overall_sentiment = SentimentType.POSITIVE
                except Exception as e:
                    logger.warning(f"Emotion pipeline failed: {e}")
            
            return SentimentAnalysis(
                overall_sentiment=overall_sentiment,
                confidence=abs(vader_scores['compound']),
                emotional_indicators=emotional_indicators,
                anxiety_score=anxiety_score,
                concern_level=concern_level,
                key_phrases=key_phrases
            )
            
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return SentimentAnalysis(
                overall_sentiment=SentimentType.NEUTRAL,
                confidence=0.0,
                emotional_indicators=[],
                anxiety_score=0.0,
                concern_level="unknown",
                key_phrases=[]
            )
    
    def _extract_emotional_indicators(self, text: str) -> List[str]:
        """Extract words and phrases that indicate emotional state"""
        emotional_words = {
            'anxiety': ['worried', 'anxious', 'nervous', 'scared', 'frightened', 'panic', 'stress'],
            'pain': ['hurt', 'ache', 'pain', 'sore', 'tender', 'burning', 'stabbing'],
            'concern': ['concerned', 'bothered', 'troubled', 'disturbed', 'upset'],
            'hope': ['hope', 'optimistic', 'confident', 'positive', 'better', 'improving'],
            'fear': ['afraid', 'terrified', 'fearful', 'dread', 'phobia']
        }
        
        indicators = []
        text_lower = text.lower()
        
        for category, words in emotional_words.items():
            for word in words:
                if word in text_lower:
                    indicators.append(f"{category}:{word}")
        
        return indicators
    
    def _calculate_anxiety_score(self, text: str, emotional_indicators: List[str]) -> float:
        """Calculate anxiety score based on text content"""
        anxiety_keywords = [
            'worried', 'anxious', 'nervous', 'scared', 'panic', 'stress',
            'can\'t sleep', 'restless', 'on edge', 'tense', 'overwhelmed'
        ]
        
        text_lower = text.lower()
        anxiety_count = sum(1 for keyword in anxiety_keywords if keyword in text_lower)
        
        # Normalize to 0-1 scale
        max_keywords = len(anxiety_keywords)
        base_score = min(anxiety_count / max_keywords, 1.0)
        
        # Boost score if multiple anxiety indicators present
        anxiety_indicators_count = len([ind for ind in emotional_indicators if 'anxiety' in ind])
        if anxiety_indicators_count > 1:
            base_score = min(base_score * 1.5, 1.0)
        
        return base_score
    
    def _determine_concern_level(self, text: str, anxiety_score: float) -> str:
        """Determine the level of concern based on text analysis"""
        if anxiety_score > 0.7:
            return "high"
        elif anxiety_score > 0.4:
            return "moderate"
        elif anxiety_score > 0.1:
            return "low"
        else:
            return "minimal"
    
    def _extract_sentiment_phrases(self, text: str) -> List[str]:
        """Extract key phrases that contribute to sentiment"""
        # Simple implementation - could be enhanced with more sophisticated phrase extraction
        sentences = sent_tokenize(text)
        key_phrases = []
        
        sentiment_words = [
            'feel', 'feeling', 'worried', 'concerned', 'happy', 'sad', 'angry',
            'frustrated', 'hopeful', 'optimistic', 'pessimistic', 'anxious'
        ]
        
        for sentence in sentences:
            if any(word in sentence.lower() for word in sentiment_words):
                key_phrases.append(sentence.strip())
        
        return key_phrases[:5]  # Return top 5 phrases
    
    async def process_clinical_note(
        self, 
        note_content: str, 
        note_type: str = "general"
    ) -> ClinicalNote:
        """
        Process clinical notes and extract structured information
        """
        try:
            note_id = f"note_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Extract medical entities
            entities = await self.extract_medical_entities(note_content)
            
            # Analyze sentiment
            sentiment = await self.analyze_sentiment_and_emotion(note_content)
            
            # Extract key findings
            key_findings = self._extract_key_findings(note_content, entities)
            
            # Generate recommendations
            recommendations = self._generate_clinical_recommendations(entities, key_findings)
            
            # Extract ICD codes (simplified - would use proper medical coding in production)
            icd_codes = self._extract_icd_codes(entities)
            
            # Create structured data
            structured_data = {
                "entities_by_type": self._group_entities_by_type(entities),
                "sentiment_analysis": {
                    "overall_sentiment": sentiment.overall_sentiment.value,
                    "anxiety_score": sentiment.anxiety_score,
                    "concern_level": sentiment.concern_level
                },
                "key_metrics": self._extract_clinical_metrics(note_content),
                "temporal_information": self._extract_temporal_info(entities)
            }
            
            # Calculate confidence score
            confidence_score = self._calculate_note_confidence(entities, key_findings)
            
            return ClinicalNote(
                note_id=note_id,
                note_type=note_type,
                timestamp=datetime.now(),
                content=note_content,
                structured_data=structured_data,
                extracted_entities=entities,
                key_findings=key_findings,
                recommendations=recommendations,
                icd_codes=icd_codes,
                confidence_score=confidence_score
            )
            
        except Exception as e:
            logger.error(f"Clinical note processing failed: {e}")
            raise
    
    def _extract_key_findings(self, text: str, entities: List[MedicalEntity]) -> List[str]:
        """Extract key clinical findings from text and entities"""
        findings = []
        
        # Look for sentences with high medical entity density
        sentences = sent_tokenize(text)
        
        for sentence in sentences:
            entity_count = sum(1 for entity in entities 
                             if entity.start_pos >= text.find(sentence) and 
                                entity.end_pos <= text.find(sentence) + len(sentence))
            
            # If sentence has multiple medical entities, it's likely a key finding
            if entity_count >= 2:
                findings.append(sentence.strip())
            
            # Look for specific clinical patterns
            clinical_patterns = [
                r'patient (presents|complains|reports)',
                r'examination (reveals|shows)',
                r'diagnosis:?\s*',
                r'impression:?\s*',
                r'assessment:?\s*',
                r'plan:?\s*'
            ]
            
            for pattern in clinical_patterns:
                if re.search(pattern, sentence, re.IGNORECASE):
                    findings.append(sentence.strip())
                    break
        
        return list(set(findings))  # Remove duplicates
    
    def _generate_clinical_recommendations(
        self, 
        entities: List[MedicalEntity], 
        key_findings: List[str]
    ) -> List[str]:
        """Generate clinical recommendations based on extracted information"""
        recommendations = []
        
        # Analyze symptoms and suggest follow-up
        symptoms = [e for e in entities if e.entity_type == EntityType.SYMPTOM]
        if len(symptoms) >= 3:
            recommendations.append("Multiple symptoms present - consider comprehensive evaluation")
        
        # Check for medication interactions
        medications = [e for e in entities if e.entity_type == EntityType.MEDICATION]
        if len(medications) >= 2:
            recommendations.append("Review medication interactions and contraindications")
        
        # Suggest lab tests based on symptoms
        pain_symptoms = [e for e in symptoms if 'pain' in e.text.lower()]
        if pain_symptoms:
            recommendations.append("Consider pain assessment and management strategies")
        
        # Temporal recommendations
        temporal_entities = [e for e in entities if e.entity_type == EntityType.TEMPORAL]
        chronic_indicators = [e for e in temporal_entities if any(word in e.text.lower() 
                             for word in ['months', 'years', 'chronic', 'ongoing'])]
        if chronic_indicators:
            recommendations.append("Long-term management plan may be needed")
        
        return recommendations
    
    def _extract_icd_codes(self, entities: List[MedicalEntity]) -> List[str]:
        """Extract relevant ICD codes based on entities (simplified implementation)"""
        # In production, this would use a comprehensive ICD-10 database
        icd_mapping = {
            'diabetes': ['E11.9'],
            'hypertension': ['I10'],
            'chest pain': ['R06.02'],
            'headache': ['R51'],
            'fever': ['R50.9'],
            'cough': ['R05'],
            'nausea': ['R11.10']
        }
        
        icd_codes = []
        for entity in entities:
            if entity.entity_type in [EntityType.SYMPTOM, EntityType.DISEASE]:
                entity_text = entity.normalized_form or entity.text.lower()
                if entity_text in icd_mapping:
                    icd_codes.extend(icd_mapping[entity_text])
        
        return list(set(icd_codes))  # Remove duplicates
    
    def _group_entities_by_type(self, entities: List[MedicalEntity]) -> Dict[str, List[Dict[str, Any]]]:
        """Group entities by type for structured output"""
        grouped = defaultdict(list)
        
        for entity in entities:
            grouped[entity.entity_type.value].append({
                "text": entity.text,
                "confidence": entity.confidence,
                "normalized_form": entity.normalized_form,
                "context": entity.context
            })
        
        return dict(grouped)
    
    def _extract_clinical_metrics(self, text: str) -> Dict[str, Any]:
        """Extract clinical metrics like vital signs, lab values, etc."""
        metrics = {}
        
        # Blood pressure
        bp_pattern = r'\b(\d{2,3})/(\d{2,3})\s*(mmHg)?\b'
        bp_match = re.search(bp_pattern, text, re.IGNORECASE)
        if bp_match:
            metrics['blood_pressure'] = {
                'systolic': int(bp_match.group(1)),
                'diastolic': int(bp_match.group(2))
            }
        
        # Heart rate
        hr_pattern = r'\b(\d{2,3})\s*(bpm|beats per minute)\b'
        hr_match = re.search(hr_pattern, text, re.IGNORECASE)
        if hr_match:
            metrics['heart_rate'] = int(hr_match.group(1))
        
        # Temperature
        temp_pattern = r'\b(\d{2,3}(?:\.\d)?)\s*°?[FC]\b'
        temp_match = re.search(temp_pattern, text, re.IGNORECASE)
        if temp_match:
            metrics['temperature'] = float(temp_match.group(1))
        
        return metrics
    
    def _extract_temporal_info(self, entities: List[MedicalEntity]) -> List[Dict[str, Any]]:
        """Extract temporal information from entities"""
        temporal_info = []
        
        for entity in entities:
            if entity.entity_type == EntityType.TEMPORAL:
                temporal_info.append({
                    "text": entity.text,
                    "context": entity.context,
                    "confidence": entity.confidence
                })
        
        return temporal_info
    
    def _calculate_note_confidence(
        self, 
        entities: List[MedicalEntity], 
        key_findings: List[str]
    ) -> float:
        """Calculate confidence score for clinical note processing"""
        # Base confidence on entity extraction quality
        if not entities:
            return 0.3
        
        avg_entity_confidence = np.mean([e.confidence for e in entities])
        
        # Boost confidence if key findings are present
        findings_bonus = min(len(key_findings) * 0.1, 0.3)
        
        # Boost confidence if multiple entity types are present
        entity_types = set(e.entity_type for e in entities)
        diversity_bonus = min(len(entity_types) * 0.05, 0.2)
        
        total_confidence = min(avg_entity_confidence + findings_bonus + diversity_bonus, 1.0)
        return round(total_confidence, 2)
    
    async def analyze_conversation_context(
        self, 
        conversation_id: str,
        messages: List[Dict[str, Any]],
        user_id: str
    ) -> ConversationContext:
        """
        Analyze conversation context for better understanding and response generation
        """
        try:
            # Combine all messages into a single text for analysis
            combined_text = " ".join([msg.get('content', '') for msg in messages])
            
            # Extract entities from the entire conversation
            entities = await self.extract_medical_entities(combined_text)
            
            # Analyze sentiment evolution throughout conversation
            sentiment_timeline = []
            for i, message in enumerate(messages):
                if message.get('role') == 'user':
                    sentiment = await self.analyze_sentiment_and_emotion(message.get('content', ''))
                    sentiment_timeline.append({
                        "message_index": i,
                        "sentiment": sentiment.overall_sentiment.value,
                        "anxiety_score": sentiment.anxiety_score,
                        "confidence": sentiment.confidence
                    })
            
            # Extract topics discussed
            topics = self._extract_conversation_topics(entities)
            
            # Identify user concerns
            concerns = self._identify_user_concerns(messages, entities)
            
            # Generate conversation summary
            summary = self._generate_conversation_summary(messages, entities, topics)
            
            # Determine if follow-up is needed
            follow_up_needed = self._assess_follow_up_need(entities, concerns, sentiment_timeline)
            
            # Assess urgency level
            urgency_level = self._assess_urgency(entities, concerns, sentiment_timeline)
            
            context = ConversationContext(
                conversation_id=conversation_id,
                user_id=user_id,
                session_start=datetime.now(),  # Would be actual session start in production
                messages=messages,
                extracted_entities=entities,
                conversation_summary=summary,
                topics_discussed=topics,
                user_concerns=concerns,
                follow_up_needed=follow_up_needed,
                urgency_level=urgency_level
            )
            
            # Cache the context for future use
            self.conversation_contexts[conversation_id] = context
            
            return context
            
        except Exception as e:
            logger.error(f"Conversation context analysis failed: {e}")
            raise
    
    def _extract_conversation_topics(self, entities: List[MedicalEntity]) -> List[str]:
        """Extract main topics from conversation based on entities"""
        topics = []
        
        # Group entities by type and count frequency
        entity_counts = defaultdict(int)
        for entity in entities:
            if entity.entity_type in [EntityType.SYMPTOM, EntityType.DISEASE, EntityType.BODY_PART]:
                normalized_text = entity.normalized_form or entity.text.lower()
                entity_counts[normalized_text] += 1
        
        # Select most frequent entities as topics
        sorted_entities = sorted(entity_counts.items(), key=lambda x: x[1], reverse=True)
        topics = [entity for entity, count in sorted_entities[:5] if count > 1]
        
        return topics
    
    def _identify_user_concerns(
        self, 
        messages: List[Dict[str, Any]], 
        entities: List[MedicalEntity]
    ) -> List[str]:
        """Identify specific user concerns from the conversation"""
        concerns = []
        
        concern_patterns = [
            r"i'm (worried|concerned|afraid|scared) about",
            r"what if",
            r"is it (serious|dangerous|bad)",
            r"should i be (worried|concerned)",
            r"could this be"
        ]
        
        for message in messages:
            if message.get('role') == 'user':
                content = message.get('content', '').lower()
                for pattern in concern_patterns:
                    matches = re.finditer(pattern, content, re.IGNORECASE)
                    for match in matches:
                        # Extract the concern context
                        start = max(0, match.start() - 20)
                        end = min(len(content), match.end() + 50)
                        concern_text = content[start:end].strip()
                        concerns.append(concern_text)
        
        return concerns[:5]  # Return top 5 concerns
    
    def _generate_conversation_summary(
        self, 
        messages: List[Dict[str, Any]], 
        entities: List[MedicalEntity], 
        topics: List[str]
    ) -> str:
        """Generate a summary of the conversation"""
        user_messages = [msg for msg in messages if msg.get('role') == 'user']
        
        if not user_messages:
            return "No user messages in conversation"
        
        # Create summary based on topics and entities
        symptoms = [e.text for e in entities if e.entity_type == EntityType.SYMPTOM]
        diseases = [e.text for e in entities if e.entity_type == EntityType.DISEASE]
        
        summary_parts = []
        
        if symptoms:
            summary_parts.append(f"User reported symptoms: {', '.join(symptoms[:3])}")
        
        if diseases:
            summary_parts.append(f"Conditions discussed: {', '.join(diseases[:2])}")
        
        if topics:
            summary_parts.append(f"Main topics: {', '.join(topics[:3])}")
        
        summary_parts.append(f"Total messages: {len(user_messages)}")
        
        return ". ".join(summary_parts)
    
    def _assess_follow_up_need(
        self, 
        entities: List[MedicalEntity], 
        concerns: List[str], 
        sentiment_timeline: List[Dict[str, Any]]
    ) -> bool:
        """Assess if follow-up is needed based on conversation analysis"""
        # Check for serious symptoms
        serious_symptoms = ['chest pain', 'shortness of breath', 'severe headache', 'high fever']
        has_serious_symptoms = any(
            any(symptom in entity.text.lower() for symptom in serious_symptoms)
            for entity in entities if entity.entity_type == EntityType.SYMPTOM
        )
        
        # Check anxiety levels
        high_anxiety = any(timeline['anxiety_score'] > 0.7 for timeline in sentiment_timeline)
        
        # Check number of concerns
        many_concerns = len(concerns) > 3
        
        return has_serious_symptoms or high_anxiety or many_concerns
    
    def _assess_urgency(
        self, 
        entities: List[MedicalEntity], 
        concerns: List[str], 
        sentiment_timeline: List[Dict[str, Any]]
    ) -> str:
        """Assess urgency level of the conversation"""
        # Critical symptoms that require immediate attention
        critical_symptoms = ['chest pain', 'difficulty breathing', 'severe bleeding', 'loss of consciousness']
        has_critical = any(
            any(symptom in entity.text.lower() for symptom in critical_symptoms)
            for entity in entities if entity.entity_type == EntityType.SYMPTOM
        )
        
        if has_critical:
            return "critical"
        
        # High anxiety or multiple serious concerns
        high_anxiety = any(timeline['anxiety_score'] > 0.8 for timeline in sentiment_timeline)
        if high_anxiety or len(concerns) > 5:
            return "high"
        
        # Moderate symptoms or concerns
        moderate_symptoms = ['fever', 'pain', 'nausea', 'headache']
        has_moderate = any(
            any(symptom in entity.text.lower() for symptom in moderate_symptoms)
            for entity in entities if entity.entity_type == EntityType.SYMPTOM
        )
        
        if has_moderate or len(concerns) > 2:
            return "moderate"
        
        return "low" 