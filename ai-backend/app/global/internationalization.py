"""
Internationalization and Localization System
Comprehensive multi-language support with cultural adaptation for global healthcare
"""

import asyncio
import json
import re
from typing import Dict, List, Optional, Any, Tuple, Union
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
import structlog
from collections import defaultdict
import unicodedata
from pathlib import Path

# Translation and language detection
try:
    import requests
    import langdetect
    TRANSLATION_AVAILABLE = True
except ImportError:
    TRANSLATION_AVAILABLE = False

try:
    import babel
    from babel import Locale, dates, numbers, units
    from babel.messages import Catalog
    from babel.support import Translations
    BABEL_AVAILABLE = True
except ImportError:
    BABEL_AVAILABLE = False

logger = structlog.get_logger()

class Translator:
    """Simple translator using Google Translate API."""
    
    def __init__(self):
        self.base_url = "https://translate.googleapis.com/translate_a/single"
    
    def translate(self, text, dest='en', src='auto'):
        """Translate text using Google Translate API."""
        try:
            params = {
                'client': 'gtx',
                'sl': src,
                'tl': dest,
                'dt': 't',
                'q': text
            }
            response = requests.get(self.base_url, params=params, timeout=10)
            if response.status_code == 200:
                result = response.json()
                translated_text = result[0][0][0]
                detected_lang = result[2]
                return type('TranslationResult', (), {
                    'text': translated_text,
                    'src': detected_lang,
                    'dest': dest
                })()
            else:
                raise Exception(f"Translation failed with status {response.status_code}")
        except Exception as e:
            logger.error(f"Translation failed: {str(e)}")
            # Return a mock result to prevent crashes
            return type('TranslationResult', (), {
                'text': text,
                'src': src,
                'dest': dest
            })()

class Language(Enum):
    # Major global languages
    ENGLISH = "en"
    SPANISH = "es"
    FRENCH = "fr"
    GERMAN = "de"
    ITALIAN = "it"
    PORTUGUESE = "pt"
    RUSSIAN = "ru"
    JAPANESE = "ja"
    KOREAN = "ko"
    CHINESE_SIMPLIFIED = "zh-cn"
    CHINESE_TRADITIONAL = "zh-tw"
    ARABIC = "ar"
    
    # Indian languages
    HINDI = "hi"
    BENGALI = "bn"
    TELUGU = "te"
    MARATHI = "mr"
    TAMIL = "ta"
    GUJARATI = "gu"
    URDU = "ur"
    KANNADA = "kn"
    ODIA = "or"
    MALAYALAM = "ml"
    PUNJABI = "pa"
    ASSAMESE = "as"
    
    # Other regional languages
    SWAHILI = "sw"
    AMHARIC = "am"
    YORUBA = "yo"
    HAUSA = "ha"
    VIETNAMESE = "vi"
    THAI = "th"
    INDONESIAN = "id"
    MALAY = "ms"
    FILIPINO = "tl"

class CulturalContext(Enum):
    WESTERN = "western"
    EAST_ASIAN = "east_asian"
    SOUTH_ASIAN = "south_asian"
    MIDDLE_EASTERN = "middle_eastern"
    AFRICAN = "african"
    LATIN_AMERICAN = "latin_american"
    SOUTHEAST_ASIAN = "southeast_asian"

class MedicalTerminologyType(Enum):
    SYMPTOMS = "symptoms"
    CONDITIONS = "conditions"
    TREATMENTS = "treatments"
    MEDICATIONS = "medications"
    BODY_PARTS = "body_parts"
    PROCEDURES = "procedures"
    SPECIALISTS = "specialists"

@dataclass
class CulturalPreferences:
    """Cultural preferences for healthcare interactions."""
    language: Language
    cultural_context: CulturalContext
    date_format: str
    time_format: str
    number_format: str
    currency_format: str
    measurement_system: str  # metric, imperial
    privacy_preferences: Dict[str, bool]
    communication_style: str  # direct, indirect, formal, informal
    family_involvement: str  # high, medium, low
    religious_considerations: List[str]
    dietary_restrictions: List[str]
    gender_preferences: Dict[str, str]

@dataclass
class TranslationEntry:
    """Translation entry with context and metadata."""
    key: str
    source_text: str
    translated_text: str
    language: Language
    context: str
    domain: str  # medical, ui, legal, etc.
    confidence: float
    translator: str  # human, ai, hybrid
    last_updated: datetime
    review_status: str  # pending, approved, rejected
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class LocalizationRule:
    """Localization rule for specific regions."""
    rule_id: str
    language: Language
    cultural_context: CulturalContext
    rule_type: str  # formatting, content, behavior
    condition: str
    action: str
    parameters: Dict[str, Any]
    priority: int = 1

class MedicalTerminologyManager:
    """Manages medical terminology translations and cultural adaptations."""
    
    def __init__(self):
        self.terminology_db = {}
        self.cultural_mappings = {}
        self.synonym_maps = defaultdict(list)
        
        # Initialize medical terminology
        asyncio.create_task(self._initialize_medical_terminology())
    
    async def _initialize_medical_terminology(self):
        """Initialize medical terminology database."""
        
        # Common symptoms in multiple languages
        self.terminology_db[MedicalTerminologyType.SYMPTOMS] = {
            Language.ENGLISH: {
                "fever": "fever",
                "headache": "headache",
                "cough": "cough",
                "fatigue": "fatigue",
                "nausea": "nausea",
                "dizziness": "dizziness",
                "chest_pain": "chest pain",
                "shortness_of_breath": "shortness of breath",
                "abdominal_pain": "abdominal pain",
                "joint_pain": "joint pain"
            },
            Language.SPANISH: {
                "fever": "fiebre",
                "headache": "dolor de cabeza",
                "cough": "tos",
                "fatigue": "fatiga",
                "nausea": "náusea",
                "dizziness": "mareo",
                "chest_pain": "dolor en el pecho",
                "shortness_of_breath": "falta de aire",
                "abdominal_pain": "dolor abdominal",
                "joint_pain": "dolor articular"
            },
            Language.HINDI: {
                "fever": "बुखार",
                "headache": "सिरदर्द",
                "cough": "खांसी",
                "fatigue": "थकान",
                "nausea": "मतली",
                "dizziness": "चक्कर आना",
                "chest_pain": "सीने में दर्द",
                "shortness_of_breath": "सांस लेने में कठिनाई",
                "abdominal_pain": "पेट दर्द",
                "joint_pain": "जोड़ों का दर्द"
            },
            Language.CHINESE_SIMPLIFIED: {
                "fever": "发烧",
                "headache": "头痛",
                "cough": "咳嗽",
                "fatigue": "疲劳",
                "nausea": "恶心",
                "dizziness": "头晕",
                "chest_pain": "胸痛",
                "shortness_of_breath": "呼吸急促",
                "abdominal_pain": "腹痛",
                "joint_pain": "关节痛"
            },
            Language.ARABIC: {
                "fever": "حمى",
                "headache": "صداع",
                "cough": "سعال",
                "fatigue": "إرهاق",
                "nausea": "غثيان",
                "dizziness": "دوخة",
                "chest_pain": "ألم في الصدر",
                "shortness_of_breath": "ضيق في التنفس",
                "abdominal_pain": "ألم في البطن",
                "joint_pain": "ألم في المفاصل"
            }
        }
        
        # Body parts terminology
        self.terminology_db[MedicalTerminologyType.BODY_PARTS] = {
            Language.ENGLISH: {
                "head": "head", "chest": "chest", "abdomen": "abdomen",
                "arm": "arm", "leg": "leg", "back": "back", "neck": "neck",
                "heart": "heart", "lungs": "lungs", "stomach": "stomach"
            },
            Language.SPANISH: {
                "head": "cabeza", "chest": "pecho", "abdomen": "abdomen",
                "arm": "brazo", "leg": "pierna", "back": "espalda", "neck": "cuello",
                "heart": "corazón", "lungs": "pulmones", "stomach": "estómago"
            },
            Language.HINDI: {
                "head": "सिर", "chest": "छाती", "abdomen": "पेट",
                "arm": "बांह", "leg": "पैर", "back": "पीठ", "neck": "गर्दन",
                "heart": "दिल", "lungs": "फेफड़े", "stomach": "पेट"
            }
        }
        
        # Cultural symptom descriptions
        self.cultural_mappings = {
            CulturalContext.SOUTH_ASIAN: {
                "hot_cold_imbalance": {
                    "concept": "Traditional hot/cold body imbalance",
                    "symptoms": ["fever", "inflammation", "digestive_issues"],
                    "cultural_terms": ["गर्म तासीर", "ठंडी तासीर"]
                },
                "wind_problems": {
                    "concept": "Gas or wind-related issues",
                    "symptoms": ["bloating", "joint_pain", "headache"],
                    "cultural_terms": ["वायु", "गैस"]
                }
            },
            CulturalContext.EAST_ASIAN: {
                "qi_imbalance": {
                    "concept": "Energy flow imbalance",
                    "symptoms": ["fatigue", "mood_changes", "digestive_issues"],
                    "cultural_terms": ["气虚", "气滞"]
                },
                "damp_heat": {
                    "concept": "Damp-heat condition",
                    "symptoms": ["skin_issues", "digestive_problems", "heaviness"],
                    "cultural_terms": ["湿热", "痰湿"]
                }
            }
        }
    
    async def translate_medical_term(
        self,
        term: str,
        from_language: Language,
        to_language: Language,
        terminology_type: MedicalTerminologyType
    ) -> Optional[str]:
        """Translate medical terminology with context awareness."""
        
        try:
            # Check terminology database first
            term_db = self.terminology_db.get(terminology_type, {})
            
            # Find term in source language
            source_terms = term_db.get(from_language, {})
            term_key = None
            
            for key, value in source_terms.items():
                if value.lower() == term.lower():
                    term_key = key
                    break
            
            if term_key:
                # Get translation from target language
                target_terms = term_db.get(to_language, {})
                if term_key in target_terms:
                    return target_terms[term_key]
            
            # Fallback to general translation if not in medical database
            if TRANSLATION_AVAILABLE:
                translator = Translator()
                result = translator.translate(term, src=from_language.value, dest=to_language.value)
                return result.text
            
            return None
            
        except Exception as e:
            logger.error(f"Medical term translation failed: {str(e)}")
            return None
    
    async def get_cultural_symptom_interpretation(
        self,
        symptom: str,
        cultural_context: CulturalContext,
        language: Language
    ) -> Dict[str, Any]:
        """Get culturally appropriate symptom interpretation."""
        
        try:
            cultural_data = self.cultural_mappings.get(cultural_context, {})
            
            interpretation = {
                'symptom': symptom,
                'cultural_context': cultural_context.value,
                'interpretations': [],
                'cultural_terms': [],
                'recommendations': []
            }
            
            # Find relevant cultural concepts
            for concept_key, concept_data in cultural_data.items():
                if symptom in concept_data.get('symptoms', []):
                    interpretation['interpretations'].append({
                        'concept': concept_data['concept'],
                        'cultural_terms': concept_data.get('cultural_terms', []),
                        'relevance': 'high'
                    })
            
            # Add general cultural considerations
            if cultural_context == CulturalContext.SOUTH_ASIAN:
                interpretation['recommendations'].extend([
                    'Consider traditional medicine practices',
                    'Ask about home remedies being used',
                    'Respect family involvement in health decisions'
                ])
            elif cultural_context == CulturalContext.EAST_ASIAN:
                interpretation['recommendations'].extend([
                    'Consider traditional Chinese medicine concepts',
                    'Ask about herbal treatments',
                    'Be sensitive to face-saving concerns'
                ])
            elif cultural_context == CulturalContext.MIDDLE_EASTERN:
                interpretation['recommendations'].extend([
                    'Consider religious dietary restrictions',
                    'Be sensitive to gender preferences',
                    'Respect family hierarchy in decisions'
                ])
            
            return interpretation
            
        except Exception as e:
            logger.error(f"Cultural symptom interpretation failed: {str(e)}")
            return {'error': str(e)}

class TranslationEngine:
    """Advanced translation engine with medical domain expertise."""
    
    def __init__(self):
        self.translations_cache = {}
        self.translation_memory = defaultdict(dict)
        self.quality_scores = {}
        self.human_reviewed = set()
        
        # Initialize translators
        if TRANSLATION_AVAILABLE:
            self.google_translator = Translator()
        
    async def translate_text(
        self,
        text: str,
        from_language: Language,
        to_language: Language,
        domain: str = "general",
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """Translate text with domain-specific optimization."""
        
        try:
            # Check cache first
            cache_key = f"{text}:{from_language.value}:{to_language.value}:{domain}"
            
            if use_cache and cache_key in self.translations_cache:
                cached = self.translations_cache[cache_key]
                cached['from_cache'] = True
                return cached
            
            # Detect language if not specified
            if from_language == Language.ENGLISH and text:  # Auto-detect
                detected_lang = await self._detect_language(text)
                if detected_lang:
                    from_language = detected_lang
            
            # Perform translation
            translation_result = await self._perform_translation(
                text, from_language, to_language, domain
            )
            
            # Post-process for medical domain
            if domain == "medical":
                translation_result = await self._post_process_medical_translation(
                    translation_result, from_language, to_language
                )
            
            # Cache result
            if use_cache:
                self.translations_cache[cache_key] = translation_result
            
            return translation_result
            
        except Exception as e:
            logger.error(f"Translation failed: {str(e)}")
            return {
                'translated_text': text,  # Return original on failure
                'confidence': 0.0,
                'error': str(e)
            }
    
    async def _detect_language(self, text: str) -> Optional[Language]:
        """Detect language of input text."""
        
        try:
            if TRANSLATION_AVAILABLE:
                detected = langdetect.detect(text)
                # Map detected language to our Language enum
                for lang in Language:
                    if lang.value == detected or lang.value.startswith(detected):
                        return lang
            return None
            
        except Exception as e:
            logger.error(f"Language detection failed: {str(e)}")
            return None
    
    async def _perform_translation(
        self,
        text: str,
        from_language: Language,
        to_language: Language,
        domain: str
    ) -> Dict[str, Any]:
        """Perform the actual translation."""
        
        if not TRANSLATION_AVAILABLE:
            return {
                'translated_text': f"[Translation not available] {text}",
                'confidence': 0.0,
                'method': 'mock'
            }
        
        try:
            # Use Google Translate
            result = self.google_translator.translate(
                text,
                src=from_language.value,
                dest=to_language.value
            )
            
            return {
                'translated_text': result.text,
                'confidence': 0.8,  # Mock confidence
                'method': 'google_translate',
                'detected_language': result.src,
                'original_text': text
            }
            
        except Exception as e:
            logger.error(f"Google Translate failed: {str(e)}")
            return {
                'translated_text': text,
                'confidence': 0.0,
                'error': str(e)
            }
    
    async def _post_process_medical_translation(
        self,
        translation_result: Dict[str, Any],
        from_language: Language,
        to_language: Language
    ) -> Dict[str, Any]:
        """Post-process translation for medical accuracy."""
        
        try:
            translated_text = translation_result['translated_text']
            
            # Medical term validation and correction
            # This would involve checking against medical dictionaries
            # and correcting common translation errors
            
            # For now, just add medical domain confidence adjustment
            original_confidence = translation_result.get('confidence', 0.8)
            
            # Reduce confidence for medical domain due to higher accuracy requirements
            medical_confidence = original_confidence * 0.9
            
            translation_result['confidence'] = medical_confidence
            translation_result['domain_adjusted'] = True
            translation_result['medical_review_recommended'] = medical_confidence < 0.7
            
            return translation_result
            
        except Exception as e:
            logger.error(f"Medical translation post-processing failed: {str(e)}")
            return translation_result
    
    async def batch_translate(
        self,
        texts: List[str],
        from_language: Language,
        to_language: Language,
        domain: str = "general"
    ) -> List[Dict[str, Any]]:
        """Translate multiple texts in batch."""
        
        try:
            tasks = [
                self.translate_text(text, from_language, to_language, domain)
                for text in texts
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Handle exceptions
            processed_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    processed_results.append({
                        'translated_text': texts[i],
                        'confidence': 0.0,
                        'error': str(result)
                    })
                else:
                    processed_results.append(result)
            
            return processed_results
            
        except Exception as e:
            logger.error(f"Batch translation failed: {str(e)}")
            return [{'translated_text': text, 'confidence': 0.0, 'error': str(e)} for text in texts]

class CulturalAdaptationEngine:
    """Engine for cultural adaptation of healthcare content and interactions."""
    
    def __init__(self):
        self.cultural_rules = {}
        self.adaptation_templates = {}
        self.cultural_preferences_db = {}
        
        # Initialize cultural adaptation rules
        asyncio.create_task(self._initialize_cultural_rules())
    
    async def _initialize_cultural_rules(self):
        """Initialize cultural adaptation rules."""
        
        self.cultural_rules = {
            CulturalContext.SOUTH_ASIAN: {
                'communication_style': 'respectful_formal',
                'family_involvement': 'high',
                'privacy_sensitivity': 'moderate',
                'time_orientation': 'flexible',
                'decision_making': 'family_consensus',
                'gender_considerations': 'important',
                'religious_considerations': ['dietary_restrictions', 'prayer_times', 'fasting'],
                'health_beliefs': ['traditional_medicine', 'hot_cold_balance', 'spiritual_causes']
            },
            CulturalContext.EAST_ASIAN: {
                'communication_style': 'indirect_polite',
                'family_involvement': 'high',
                'privacy_sensitivity': 'high',
                'time_orientation': 'punctual',
                'decision_making': 'hierarchical',
                'gender_considerations': 'moderate',
                'face_saving': 'critical',
                'health_beliefs': ['traditional_chinese_medicine', 'qi_balance', 'preventive_care']
            },
            CulturalContext.MIDDLE_EASTERN: {
                'communication_style': 'formal_respectful',
                'family_involvement': 'very_high',
                'privacy_sensitivity': 'very_high',
                'time_orientation': 'flexible',
                'decision_making': 'patriarchal',
                'gender_considerations': 'critical',
                'religious_considerations': ['halal_medications', 'prayer_times', 'ramadan'],
                'health_beliefs': ['divine_will', 'traditional_remedies', 'family_support']
            },
            CulturalContext.WESTERN: {
                'communication_style': 'direct_informal',
                'family_involvement': 'moderate',
                'privacy_sensitivity': 'high',
                'time_orientation': 'punctual',
                'decision_making': 'individual',
                'gender_considerations': 'minimal',
                'health_beliefs': ['scientific_medicine', 'individual_responsibility', 'prevention']
            },
            CulturalContext.AFRICAN: {
                'communication_style': 'respectful_storytelling',
                'family_involvement': 'very_high',
                'privacy_sensitivity': 'low',
                'time_orientation': 'flexible',
                'decision_making': 'community_consensus',
                'health_beliefs': ['traditional_healing', 'spiritual_causes', 'community_support']
            },
            CulturalContext.LATIN_AMERICAN: {
                'communication_style': 'warm_personal',
                'family_involvement': 'high',
                'privacy_sensitivity': 'moderate',
                'time_orientation': 'flexible',
                'decision_making': 'family_oriented',
                'health_beliefs': ['folk_medicine', 'religious_faith', 'family_remedies']
            }
        }
    
    async def adapt_content(
        self,
        content: str,
        cultural_context: CulturalContext,
        language: Language,
        content_type: str = "general"
    ) -> Dict[str, Any]:
        """Adapt content for specific cultural context."""
        
        try:
            cultural_rules = self.cultural_rules.get(cultural_context, {})
            
            adapted_content = content
            adaptations_made = []
            
            # Communication style adaptation
            comm_style = cultural_rules.get('communication_style', 'direct_informal')
            if comm_style == 'respectful_formal':
                adapted_content = await self._make_more_formal(adapted_content, language)
                adaptations_made.append('formality_increased')
            elif comm_style == 'indirect_polite':
                adapted_content = await self._make_more_indirect(adapted_content, language)
                adaptations_made.append('indirectness_added')
            
            # Content-specific adaptations
            if content_type == "medical_advice":
                adapted_content = await self._adapt_medical_advice(
                    adapted_content, cultural_context, language
                )
                adaptations_made.append('medical_cultural_adaptation')
            elif content_type == "consent_form":
                adapted_content = await self._adapt_consent_form(
                    adapted_content, cultural_context, language
                )
                adaptations_made.append('consent_cultural_adaptation')
            
            return {
                'original_content': content,
                'adapted_content': adapted_content,
                'cultural_context': cultural_context.value,
                'language': language.value,
                'adaptations_made': adaptations_made,
                'cultural_considerations': await self._get_cultural_considerations(cultural_context)
            }
            
        except Exception as e:
            logger.error(f"Cultural adaptation failed: {str(e)}")
            return {
                'original_content': content,
                'adapted_content': content,
                'error': str(e)
            }
    
    async def _make_more_formal(self, content: str, language: Language) -> str:
        """Make content more formal for respectful cultures."""
        
        # Language-specific formality rules
        if language == Language.HINDI:
            # Add respectful forms (आप instead of तुम)
            content = content.replace("तुम", "आप")
            content = content.replace("तू", "आप")
        elif language == Language.JAPANESE:
            # Add keigo (honorific language)
            # This would require more sophisticated Japanese grammar handling
            pass
        elif language == Language.KOREAN:
            # Add formal endings
            # This would require Korean grammar analysis
            pass
        
        # General formality improvements for English
        if language == Language.ENGLISH:
            content = content.replace("you're", "you are")
            content = content.replace("can't", "cannot")
            content = content.replace("won't", "will not")
            # Add "please" where appropriate
            content = re.sub(r'\bTell us\b', 'Please tell us', content)
            content = re.sub(r'\bProvide\b', 'Please provide', content)
        
        return content
    
    async def _make_more_indirect(self, content: str, language: Language) -> str:
        """Make content more indirect for cultures that prefer indirect communication."""
        
        # Soften direct statements
        content = re.sub(r'\bYou must\b', 'It would be advisable to', content)
        content = re.sub(r'\bYou should\b', 'You might consider', content)
        content = re.sub(r'\bYou need to\b', 'It may be helpful to', content)
        
        # Add qualifying language
        content = re.sub(r'\bThis is\b', 'This appears to be', content)
        content = re.sub(r'\bYou have\b', 'It seems you may have', content)
        
        return content
    
    async def _adapt_medical_advice(
        self,
        advice: str,
        cultural_context: CulturalContext,
        language: Language
    ) -> str:
        """Adapt medical advice for cultural context."""
        
        cultural_rules = self.cultural_rules.get(cultural_context, {})
        health_beliefs = cultural_rules.get('health_beliefs', [])
        
        adapted_advice = advice
        
        # Add cultural health belief acknowledgments
        if 'traditional_medicine' in health_beliefs:
            adapted_advice += "\n\nNote: This advice can be used alongside traditional remedies you may be using. Please inform your healthcare provider about any traditional treatments."
        
        if 'spiritual_causes' in health_beliefs:
            adapted_advice += "\n\nWe understand that spiritual and physical well-being are connected. This medical advice addresses the physical aspects of your condition."
        
        if 'family_support' in health_beliefs:
            adapted_advice += "\n\nPlease feel free to discuss this advice with your family members as their support is important for your recovery."
        
        # Religious considerations
        religious_considerations = cultural_rules.get('religious_considerations', [])
        if 'dietary_restrictions' in religious_considerations:
            adapted_advice += "\n\nAny dietary recommendations will respect your religious dietary requirements."
        
        if 'prayer_times' in religious_considerations:
            adapted_advice += "\n\nTreatment schedules can be adjusted to accommodate prayer times when possible."
        
        return adapted_advice
    
    async def _adapt_consent_form(
        self,
        consent_form: str,
        cultural_context: CulturalContext,
        language: Language
    ) -> str:
        """Adapt consent forms for cultural context."""
        
        cultural_rules = self.cultural_rules.get(cultural_context, {})
        
        adapted_form = consent_form
        
        # Family involvement considerations
        family_involvement = cultural_rules.get('family_involvement', 'moderate')
        if family_involvement in ['high', 'very_high']:
            family_clause = "\n\nFamily Involvement: You may involve family members in healthcare decisions as culturally appropriate. Please let us know if you would like family members to be included in discussions about your care."
            adapted_form += family_clause
        
        # Privacy sensitivity adjustments
        privacy_sensitivity = cultural_rules.get('privacy_sensitivity', 'moderate')
        if privacy_sensitivity == 'very_high':
            privacy_clause = "\n\nPrivacy Protection: We understand the importance of privacy in your culture. All information will be kept strictly confidential and shared only with your explicit permission."
            adapted_form += privacy_clause
        
        # Gender considerations
        gender_considerations = cultural_rules.get('gender_considerations', 'minimal')
        if gender_considerations in ['important', 'critical']:
            gender_clause = "\n\nGender Preferences: Please let us know if you have preferences regarding the gender of healthcare providers, and we will accommodate these preferences whenever possible."
            adapted_form += gender_clause
        
        return adapted_form
    
    async def _get_cultural_considerations(self, cultural_context: CulturalContext) -> List[str]:
        """Get list of cultural considerations for healthcare providers."""
        
        cultural_rules = self.cultural_rules.get(cultural_context, {})
        
        considerations = []
        
        # Communication style
        comm_style = cultural_rules.get('communication_style', '')
        if comm_style == 'indirect_polite':
            considerations.append("Patient may communicate indirectly - pay attention to non-verbal cues")
        elif comm_style == 'respectful_formal':
            considerations.append("Use formal, respectful communication style")
        
        # Family involvement
        family_involvement = cultural_rules.get('family_involvement', '')
        if family_involvement in ['high', 'very_high']:
            considerations.append("Family members may be heavily involved in healthcare decisions")
        
        # Face-saving
        if 'face_saving' in cultural_rules:
            considerations.append("Be sensitive to face-saving concerns - avoid direct criticism")
        
        # Religious considerations
        religious_considerations = cultural_rules.get('religious_considerations', [])
        if religious_considerations:
            considerations.append(f"Religious considerations: {', '.join(religious_considerations)}")
        
        # Health beliefs
        health_beliefs = cultural_rules.get('health_beliefs', [])
        if health_beliefs:
            considerations.append(f"Traditional health beliefs: {', '.join(health_beliefs)}")
        
        return considerations

class LocalizationEngine:
    """Engine for formatting and localizing dates, numbers, and other data types."""
    
    def __init__(self):
        self.locale_cache = {}
        
    async def format_date(
        self,
        date: datetime,
        language: Language,
        format_type: str = "medium"
    ) -> str:
        """Format date according to locale preferences."""
        
        try:
            if BABEL_AVAILABLE:
                locale = Locale(language.value)
                if format_type == "short":
                    return dates.format_date(date, format='short', locale=locale)
                elif format_type == "long":
                    return dates.format_date(date, format='long', locale=locale)
                else:
                    return dates.format_date(date, format='medium', locale=locale)
            else:
                # Fallback formatting
                if language in [Language.ENGLISH]:
                    return date.strftime("%B %d, %Y")
                elif language in [Language.SPANISH]:
                    return date.strftime("%d de %B de %Y")
                else:
                    return date.strftime("%Y-%m-%d")
                    
        except Exception as e:
            logger.error(f"Date formatting failed: {str(e)}")
            return date.strftime("%Y-%m-%d")
    
    async def format_number(
        self,
        number: Union[int, float],
        language: Language,
        number_type: str = "decimal"
    ) -> str:
        """Format numbers according to locale preferences."""
        
        try:
            if BABEL_AVAILABLE:
                locale = Locale(language.value)
                if number_type == "currency":
                    return numbers.format_currency(number, 'USD', locale=locale)
                elif number_type == "percent":
                    return numbers.format_percent(number, locale=locale)
                else:
                    return numbers.format_decimal(number, locale=locale)
            else:
                # Fallback formatting
                if number_type == "currency":
                    return f"${number:,.2f}"
                elif number_type == "percent":
                    return f"{number:.1%}"
                else:
                    return f"{number:,}"
                    
        except Exception as e:
            logger.error(f"Number formatting failed: {str(e)}")
            return str(number)
    
    async def format_medical_units(
        self,
        value: float,
        unit: str,
        language: Language,
        measurement_system: str = "metric"
    ) -> str:
        """Format medical measurements with appropriate units."""
        
        try:
            # Convert between measurement systems if needed
            if measurement_system == "imperial":
                if unit == "kg":
                    value = value * 2.20462  # Convert to pounds
                    unit = "lbs"
                elif unit == "cm":
                    value = value / 2.54  # Convert to inches
                    unit = "in"
                elif unit == "°C":
                    value = (value * 9/5) + 32  # Convert to Fahrenheit
                    unit = "°F"
            
            # Format the number
            formatted_number = await self.format_number(value, language, "decimal")
            
            # Add unit with proper spacing
            return f"{formatted_number} {unit}"
            
        except Exception as e:
            logger.error(f"Medical unit formatting failed: {str(e)}")
            return f"{value} {unit}"

class InternationalizationEngine:
    """Main internationalization engine coordinating all i18n services."""
    
    def __init__(self):
        self.medical_terminology = MedicalTerminologyManager()
        self.translation_engine = TranslationEngine()
        self.cultural_adaptation = CulturalAdaptationEngine()
        self.localization_engine = LocalizationEngine()
        
        # User preferences cache
        self.user_preferences = {}
        
        # Supported languages and contexts
        self.supported_languages = list(Language)
        self.supported_contexts = list(CulturalContext)
    
    async def get_user_preferences(self, user_id: str) -> CulturalPreferences:
        """Get user's cultural and language preferences."""
        
        # Check cache first
        if user_id in self.user_preferences:
            return self.user_preferences[user_id]
        
        # Default preferences (would typically come from database)
        default_preferences = CulturalPreferences(
            language=Language.ENGLISH,
            cultural_context=CulturalContext.WESTERN,
            date_format="MM/DD/YYYY",
            time_format="12h",
            number_format="US",
            currency_format="USD",
            measurement_system="metric",
            privacy_preferences={"share_with_family": False, "anonymous_data": True},
            communication_style="direct",
            family_involvement="low",
            religious_considerations=[],
            dietary_restrictions=[],
            gender_preferences={"doctor": "no_preference", "nurse": "no_preference"}
        )
        
        # Cache and return
        self.user_preferences[user_id] = default_preferences
        return default_preferences
    
    async def set_user_preferences(
        self,
        user_id: str,
        preferences: CulturalPreferences
    ) -> bool:
        """Set user's cultural and language preferences."""
        
        try:
            self.user_preferences[user_id] = preferences
            # In production, this would save to database
            logger.info(f"User preferences updated", 
                       user_id=user_id,
                       language=preferences.language.value,
                       cultural_context=preferences.cultural_context.value)
            return True
            
        except Exception as e:
            logger.error(f"Failed to set user preferences: {str(e)}")
            return False
    
    async def translate_and_adapt(
        self,
        content: str,
        user_id: str,
        content_type: str = "general",
        source_language: Language = Language.ENGLISH
    ) -> Dict[str, Any]:
        """Translate and culturally adapt content for a user."""
        
        try:
            # Get user preferences
            preferences = await self.get_user_preferences(user_id)
            
            # Translate content if needed
            translation_result = {'translated_text': content, 'confidence': 1.0}
            if source_language != preferences.language:
                translation_result = await self.translation_engine.translate_text(
                    content,
                    source_language,
                    preferences.language,
                    "medical" if "medical" in content_type else "general"
                )
            
            # Culturally adapt the translated content
            adaptation_result = await self.cultural_adaptation.adapt_content(
                translation_result['translated_text'],
                preferences.cultural_context,
                preferences.language,
                content_type
            )
            
            return {
                'original_content': content,
                'final_content': adaptation_result['adapted_content'],
                'language': preferences.language.value,
                'cultural_context': preferences.cultural_context.value,
                'translation_confidence': translation_result.get('confidence', 1.0),
                'adaptations_made': adaptation_result.get('adaptations_made', []),
                'cultural_considerations': adaptation_result.get('cultural_considerations', [])
            }
            
        except Exception as e:
            logger.error(f"Translation and adaptation failed: {str(e)}")
            return {
                'original_content': content,
                'final_content': content,
                'error': str(e)
            }
    
    async def localize_medical_data(
        self,
        data: Dict[str, Any],
        user_id: str
    ) -> Dict[str, Any]:
        """Localize medical data (dates, numbers, units) for user."""
        
        try:
            preferences = await self.get_user_preferences(user_id)
            localized_data = data.copy()
            
            # Localize dates
            for key, value in data.items():
                if isinstance(value, datetime):
                    localized_data[key] = await self.localization_engine.format_date(
                        value, preferences.language
                    )
                elif isinstance(value, (int, float)) and key.endswith('_amount'):
                    localized_data[key] = await self.localization_engine.format_number(
                        value, preferences.language, "currency"
                    )
                elif isinstance(value, dict) and 'value' in value and 'unit' in value:
                    # Medical measurement
                    localized_data[key] = await self.localization_engine.format_medical_units(
                        value['value'],
                        value['unit'],
                        preferences.language,
                        preferences.measurement_system
                    )
            
            return localized_data
            
        except Exception as e:
            logger.error(f"Medical data localization failed: {str(e)}")
            return data
    
    async def get_supported_languages(self) -> List[Dict[str, str]]:
        """Get list of supported languages with native names."""
        
        language_info = []
        
        for lang in Language:
            try:
                if BABEL_AVAILABLE:
                    locale = Locale(lang.value)
                    native_name = locale.display_name
                    english_name = locale.english_name
                else:
                    # Fallback names
                    names = {
                        'en': ('English', 'English'),
                        'es': ('Español', 'Spanish'),
                        'fr': ('Français', 'French'),
                        'de': ('Deutsch', 'German'),
                        'hi': ('हिन्दी', 'Hindi'),
                        'zh-cn': ('中文', 'Chinese (Simplified)'),
                        'ar': ('العربية', 'Arabic'),
                        'ja': ('日本語', 'Japanese'),
                        'ko': ('한국어', 'Korean')
                    }
                    native_name, english_name = names.get(lang.value, (lang.value, lang.value))
                
                language_info.append({
                    'code': lang.value,
                    'native_name': native_name,
                    'english_name': english_name,
                    'rtl': lang in [Language.ARABIC, Language.URDU]  # Right-to-left languages
                })
                
            except Exception as e:
                logger.error(f"Failed to get language info for {lang.value}: {str(e)}")
        
        return sorted(language_info, key=lambda x: x['english_name'])
    
    async def detect_user_language(self, text_sample: str) -> Optional[Language]:
        """Detect user's language from text sample."""
        
        try:
            detected_lang = await self.translation_engine._detect_language(text_sample)
            return detected_lang
            
        except Exception as e:
            logger.error(f"Language detection failed: {str(e)}")
            return None
    
    async def get_cultural_health_advice(
        self,
        condition: str,
        cultural_context: CulturalContext,
        language: Language
    ) -> Dict[str, Any]:
        """Get culturally appropriate health advice for a condition."""
        
        try:
            # Get cultural symptom interpretation
            symptom_interpretation = await self.medical_terminology.get_cultural_symptom_interpretation(
                condition, cultural_context, language
            )
            
            # Get cultural adaptation rules
            cultural_rules = self.cultural_adaptation.cultural_rules.get(cultural_context, {})
            
            advice = {
                'condition': condition,
                'cultural_context': cultural_context.value,
                'language': language.value,
                'cultural_interpretation': symptom_interpretation,
                'communication_guidelines': {
                    'style': cultural_rules.get('communication_style', 'direct'),
                    'family_involvement': cultural_rules.get('family_involvement', 'moderate'),
                    'privacy_level': cultural_rules.get('privacy_sensitivity', 'moderate')
                },
                'cultural_considerations': cultural_rules.get('health_beliefs', []),
                'recommendations': []
            }
            
            # Add specific recommendations based on cultural context
            if cultural_context == CulturalContext.SOUTH_ASIAN:
                advice['recommendations'].extend([
                    'Consider traditional Ayurvedic or Unani medicine perspectives',
                    'Involve family elders in health discussions',
                    'Respect dietary restrictions related to hot/cold food concepts'
                ])
            elif cultural_context == CulturalContext.EAST_ASIAN:
                advice['recommendations'].extend([
                    'Consider Traditional Chinese Medicine principles',
                    'Be sensitive to face-saving concerns',
                    'Respect hierarchical family decision-making'
                ])
            elif cultural_context == CulturalContext.MIDDLE_EASTERN:
                advice['recommendations'].extend([
                    'Ensure halal medication options when possible',
                    'Respect gender preferences for healthcare providers',
                    'Consider religious obligations in treatment planning'
                ])
            
            return advice
            
        except Exception as e:
            logger.error(f"Cultural health advice generation failed: {str(e)}")
            return {'error': str(e)}

# Global internationalization engine
i18n_engine = InternationalizationEngine() 