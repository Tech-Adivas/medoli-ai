"""
Advanced NLP Analysis Module for Medical Text
Provides medical entity recognition, sentiment analysis, and key phrase extraction
"""

from typing import List, Dict, Any, Optional
import spacy
from transformers import pipeline
from textblob import TextBlob
import yake
import re

class MedicalNLPAnalyzer:
    def __init__(self):
        # Load medical NER model
        self.nlp = spacy.load("en_core_sci_md")
        
        # Initialize sentiment analyzer
        self.sentiment_analyzer = pipeline(
            "sentiment-analysis",
            model="distilbert-base-uncased-finetuned-sst-2-english",
            device=-1  # CPU
        )
        
        # Initialize key phrase extractor
        self.kw_extractor = yake.KeywordExtractor(
            lan="en",
            n=2,  # ngram size
            dedupLim=0.7,
            top=10,
            features=None
        )

    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Perform comprehensive medical text analysis
        
        Args:
            text: Input medical text to analyze
            
        Returns:
            Dictionary containing entities, sentiment, summary, and key phrases
        """
        # Process text with spaCy
        doc = self.nlp(text)
        
        # Extract medical entities
        entities = []
        for ent in doc.ents:
            if self._is_medical_entity(ent.label_):
                entities.append({
                    "text": ent.text,
                    "type": ent.label_,
                    "confidence": self._calculate_confidence(ent)
                })
        
        # Analyze sentiment
        sentiment_result = self.sentiment_analyzer(text)[0]
        sentiment = {
            "sentiment": "positive" if sentiment_result["label"] == "POSITIVE" else "negative",
            "score": sentiment_result["score"]
        }
        
        # Generate summary
        summary = self._generate_summary(doc)
        
        # Extract key phrases
        keywords = self.kw_extractor.extract_keywords(text)
        key_phrases = [kw[0] for kw in sorted(keywords, key=lambda x: x[1])[:10]]
        
        return {
            "entities": entities,
            "sentiment": sentiment,
            "summary": summary,
            "keyPhrases": key_phrases
        }

    def _is_medical_entity(self, label: str) -> bool:
        """Check if entity label is medical-related"""
        medical_labels = {
            "DISEASE", "CHEMICAL", "GENE", "PROCEDURE", "ANATOMY",
            "SYMPTOM", "TREATMENT", "DRUG", "TEST", "CONDITION"
        }
        return label.upper() in medical_labels

    def _calculate_confidence(self, entity: Any) -> float:
        """Calculate confidence score for entity recognition"""
        # Basic confidence calculation based on entity length and context
        base_score = 0.7  # Base confidence score
        
        # Adjust based on entity length (longer entities tend to be more reliable)
        length_factor = min(len(entity.text.split()) / 5, 1.0) * 0.15
        
        # Adjust based on context (entities with medical terms nearby are more reliable)
        context_score = self._analyze_medical_context(entity) * 0.15
        
        return min(base_score + length_factor + context_score, 1.0)

    def _analyze_medical_context(self, entity: Any) -> float:
        """Analyze surrounding context for medical terms"""
        context_window = 5  # Words to check on either side
        medical_terms_nearby = 0
        
        # Check words before and after the entity
        for token in entity.doc[max(0, entity.start - context_window):entity.start]:
            if self._is_medical_term(token.text):
                medical_terms_nearby += 1
                
        for token in entity.doc[entity.end:min(len(entity.doc), entity.end + context_window)]:
            if self._is_medical_term(token.text):
                medical_terms_nearby += 1
        
        return min(medical_terms_nearby / context_window, 1.0)

    def _is_medical_term(self, text: str) -> bool:
        """Check if a word is a medical term using basic heuristics"""
        medical_suffixes = {
            'itis', 'osis', 'oma', 'ion', 'ism', 'ary', 'ic', 'al', 'oid',
            'itis', 'opsy', 'ectomy', 'otomy', 'plasty', 'gram', 'graph'
        }
        return any(text.lower().endswith(suffix) for suffix in medical_suffixes)

    def _generate_summary(self, doc: Any) -> str:
        """Generate a concise summary of the medical text"""
        # Extract important sentences based on medical entity density
        sentences = []
        for sent in doc.sents:
            medical_entity_count = sum(1 for ent in sent.ents if self._is_medical_entity(ent.label_))
            if medical_entity_count > 0:
                sentences.append((sent.text, medical_entity_count))
        
        # Sort by entity count and select top sentences
        sentences.sort(key=lambda x: x[1], reverse=True)
        selected_sentences = [sent[0] for sent in sentences[:3]]
        
        # Join sentences and clean up
        summary = ' '.join(selected_sentences)
        summary = re.sub(r'\s+', ' ', summary).strip()
        
        return summary if summary else "No medical content found to summarize."

# Initialize global analyzer instance
medical_nlp = MedicalNLPAnalyzer() 