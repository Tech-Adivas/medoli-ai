"""
Hallucination Detection and Prevention Service
Enterprise-grade AI response validation and fact-checking
"""

import asyncio
import re
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import structlog
from pydantic import BaseModel
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import spacy
from sentence_transformers import SentenceTransformer

logger = structlog.get_logger()

@dataclass
class HallucinationCheck:
    is_hallucination: bool
    confidence: float
    detection_methods: List[str]
    evidence: List[Dict[str, Any]]
    suggestions: List[str]
    risk_level: str  # "low", "medium", "high", "critical"

class HallucinationDetectionService:
    """Enterprise-grade hallucination detection and prevention service"""
    
    def __init__(self):
        self.sentence_transformer = None
        self.nlp = None
        
        # Detection thresholds
        self.thresholds = {
            "similarity_threshold": 0.7,
            "confidence_threshold": 0.75
        }
        
        # Hallucination patterns
        self.hallucination_patterns = [
            r"\b(studies show|research indicates)\b.*\b(but|however)\b",
            r"\b(100%|completely|absolutely|definitely)\b.*\b(but|however)\b",
            r"\b(never|always|everyone|nobody)\b.*\b(but|however)\b"
        ]
        
        # Confidence boosters (often indicate hallucinations)
        self.confidence_boosters = [
            "definitely", "absolutely", "certainly", "without doubt",
            "proven", "established", "confirmed", "verified"
        ]
        
        # Uncertainty indicators (good for honest responses)
        self.uncertainty_indicators = [
            "may", "might", "could", "possibly", "perhaps",
            "likely", "probably", "suggest", "indicate"
        ]
        
        # Performance metrics
        self.metrics = {
            "total_checks": 0,
            "hallucinations_detected": 0,
            "average_confidence": 0.0
        }
        
        logger.info("Hallucination Detection Service initialized")
    
    async def detect_hallucination(self, 
                                 response: str,
                                 original_query: str,
                                 domain: str,
                                 context: Optional[Dict[str, Any]] = None) -> HallucinationCheck:
        """Comprehensive hallucination detection using multiple methods"""
        
        try:
            # Initialize models if needed
            await self._initialize_models()
            
            # Multiple detection methods
            detection_results = []
            
            # Method 1: Pattern-based detection
            pattern_result = await self._pattern_based_detection(response)
            detection_results.append(pattern_result)
            
            # Method 2: Semantic similarity analysis
            similarity_result = await self._semantic_similarity_detection(response, original_query)
            detection_results.append(similarity_result)
            
            # Method 3: Confidence analysis
            confidence_result = await self._confidence_analysis_detection(response)
            detection_results.append(confidence_result)
            
            # Method 4: Domain-specific validation
            domain_result = await self._domain_specific_validation(response, domain)
            detection_results.append(domain_result)
            
            # Aggregate results
            hallucination_check = await self._aggregate_detection_results(detection_results)
            
            # Update metrics
            self._update_metrics(hallucination_check)
            
            return hallucination_check
            
        except Exception as e:
            logger.error(f"Hallucination detection failed: {e}")
            return HallucinationCheck(
                is_hallucination=False,
                confidence=0.0,
                detection_methods=["error"],
                evidence=[],
                suggestions=["Detection failed due to error"],
                risk_level="unknown"
            )
    
    async def prevent_hallucination(self, 
                                  response: str,
                                  original_query: str,
                                  domain: str) -> str:
        """Modify response to prevent hallucinations"""
        
        # Detect hallucinations
        hallucination_check = await self.detect_hallucination(
            response, original_query, domain
        )
        
        if not hallucination_check.is_hallucination:
            return response
        
        # Apply prevention strategies
        modified_response = response
        
        # Add uncertainty qualifiers
        if hallucination_check.risk_level in ["high", "critical"]:
            modified_response = await self._add_uncertainty_qualifiers(modified_response)
        
        # Add disclaimers
        if hallucination_check.risk_level == "critical":
            modified_response = await self._add_disclaimers(modified_response, domain)
        
        # Remove confidence boosters
        modified_response = await self._remove_confidence_boosters(modified_response)
        
        return modified_response
    
    async def _initialize_models(self):
        """Initialize detection models"""
        if self.sentence_transformer is None:
            try:
                self.sentence_transformer = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                logger.warning(f"Failed to load sentence transformer: {e}")
        
        if self.nlp is None:
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except Exception as e:
                logger.warning(f"Failed to load spaCy model: {e}")
    
    async def _pattern_based_detection(self, response: str) -> Dict[str, Any]:
        """Detect hallucinations using pattern matching"""
        patterns_found = []
        confidence_boosters_found = []
        
        # Check for hallucination patterns
        for pattern in self.hallucination_patterns:
            matches = re.findall(pattern, response, re.IGNORECASE)
            if matches:
                patterns_found.extend(matches)
        
        # Check for confidence boosters
        response_lower = response.lower()
        for booster in self.confidence_boosters:
            if booster.lower() in response_lower:
                confidence_boosters_found.append(booster)
        
        pattern_score = min(1.0, (len(patterns_found) * 0.3 + len(confidence_boosters_found) * 0.1))
        
        return {
            "method": "pattern_based",
            "score": pattern_score,
            "evidence": {
                "patterns_found": patterns_found,
                "confidence_boosters": confidence_boosters_found
            },
            "is_hallucination": pattern_score > 0.5
        }
    
    async def _semantic_similarity_detection(self, response: str, original_query: str) -> Dict[str, Any]:
        """Detect hallucinations using semantic similarity"""
        if not self.sentence_transformer:
            return {
                "method": "semantic_similarity",
                "score": 0.0,
                "evidence": {"error": "Model not available"},
                "is_hallucination": False
            }
        
        try:
            query_embedding = self.sentence_transformer.encode([original_query])
            response_embedding = self.sentence_transformer.encode([response])
            
            similarity = cosine_similarity(query_embedding, response_embedding)[0][0]
            hallucination_score = 1.0 - similarity
            
            return {
                "method": "semantic_similarity",
                "score": hallucination_score,
                "evidence": {"similarity": similarity},
                "is_hallucination": hallucination_score > 0.6
            }
        except Exception as e:
            return {
                "method": "semantic_similarity",
                "score": 0.0,
                "evidence": {"error": str(e)},
                "is_hallucination": False
            }
    
    async def _confidence_analysis_detection(self, response: str) -> Dict[str, Any]:
        """Detect hallucinations based on confidence indicators"""
        response_lower = response.lower()
        
        booster_count = sum(1 for booster in self.confidence_boosters if booster.lower() in response_lower)
        uncertainty_count = sum(1 for indicator in self.uncertainty_indicators if indicator.lower() in response_lower)
        
        if booster_count + uncertainty_count == 0:
            confidence_score = 0.5
        else:
            confidence_score = booster_count / (booster_count + uncertainty_count)
        
        hallucination_score = confidence_score * 0.8
        
        return {
            "method": "confidence_analysis",
            "score": hallucination_score,
            "evidence": {
                "confidence_boosters": booster_count,
                "uncertainty_indicators": uncertainty_count
            },
            "is_hallucination": hallucination_score > 0.6
        }
    
    async def _domain_specific_validation(self, response: str, domain: str) -> Dict[str, Any]:
        """Domain-specific hallucination validation"""
        domain_issues = []
        
        if domain == "healthcare":
            dangerous_patterns = [r"stop taking.*medication", r"self.*diagnose"]
            for pattern in dangerous_patterns:
                if re.search(pattern, response, re.IGNORECASE):
                    domain_issues.append(f"Dangerous medical advice: {pattern}")
        
        elif domain == "finance":
            unrealistic_patterns = [r"guaranteed.*return", r"risk.*free.*investment"]
            for pattern in unrealistic_patterns:
                if re.search(pattern, response, re.IGNORECASE):
                    domain_issues.append(f"Unrealistic financial claim: {pattern}")
        
        domain_score = min(1.0, len(domain_issues) * 0.3)
        
        return {
            "method": "domain_specific",
            "score": domain_score,
            "evidence": {"domain_issues": domain_issues},
            "is_hallucination": domain_score > 0.5
        }
    
    async def _aggregate_detection_results(self, results: List[Dict[str, Any]]) -> HallucinationCheck:
        """Aggregate results from multiple detection methods"""
        weights = {
            "pattern_based": 0.3,
            "semantic_similarity": 0.3,
            "confidence_analysis": 0.2,
            "domain_specific": 0.2
        }
        
        total_score = 0.0
        total_weight = 0.0
        detection_methods = []
        evidence = []
        
        for result in results:
            method = result["method"]
            score = result["score"]
            weight = weights.get(method, 0.1)
            
            total_score += score * weight
            total_weight += weight
            
            if result["is_hallucination"]:
                detection_methods.append(method)
                evidence.append(result["evidence"])
        
        is_hallucination = total_score > self.thresholds["confidence_threshold"]
        
        # Determine risk level
        if total_score > 0.8:
            risk_level = "critical"
        elif total_score > 0.6:
            risk_level = "high"
        elif total_score > 0.4:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        suggestions = await self._generate_suggestions(total_score, detection_methods)
        
        return HallucinationCheck(
            is_hallucination=is_hallucination,
            confidence=total_score,
            detection_methods=detection_methods,
            evidence=evidence,
            suggestions=suggestions,
            risk_level=risk_level
        )
    
    async def _generate_suggestions(self, score: float, methods: List[str]) -> List[str]:
        """Generate suggestions for improving response"""
        suggestions = []
        
        if score > 0.8:
            suggestions.append("Add uncertainty qualifiers")
            suggestions.append("Include source citations")
            suggestions.append("Add domain-specific disclaimers")
        
        if "pattern_based" in methods:
            suggestions.append("Avoid overconfident language")
        
        if "domain_specific" in methods:
            suggestions.append("Review domain-specific guidelines")
        
        return suggestions
    
    async def _add_uncertainty_qualifiers(self, response: str) -> str:
        """Add uncertainty qualifiers to response"""
        qualifiers = ["This information suggests that", "Based on available evidence,"]
        
        if not any(qualifier.lower() in response.lower() for qualifier in qualifiers):
            response = f"{qualifiers[0]} {response}"
        
        return response
    
    async def _add_disclaimers(self, response: str, domain: str) -> str:
        """Add domain-specific disclaimers"""
        disclaimers = {
            "healthcare": "This information is for educational purposes only and should not replace professional medical advice.",
            "finance": "This information is for educational purposes only and should not be considered financial advice.",
            "education": "This information is for educational purposes only and should be verified with authoritative sources."
        }
        
        disclaimer = disclaimers.get(domain, "This information should be verified with authoritative sources.")
        return f"{response}\n\nDisclaimer: {disclaimer}"
    
    async def _remove_confidence_boosters(self, response: str) -> str:
        """Remove or modify confidence boosters"""
        for booster in self.confidence_boosters:
            response = re.sub(rf'\b{booster}\b', 'likely', response, flags=re.IGNORECASE)
        
        return response
    
    def _update_metrics(self, hallucination_check: HallucinationCheck):
        """Update performance metrics"""
        self.metrics["total_checks"] += 1
        
        if hallucination_check.is_hallucination:
            self.metrics["hallucinations_detected"] += 1
        
        # Update average confidence
        self.metrics["average_confidence"] = (
            (self.metrics["average_confidence"] * (self.metrics["total_checks"] - 1) + hallucination_check.confidence) /
            self.metrics["total_checks"]
        )
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics"""
        return self.metrics.copy()

# Global instance
hallucination_detection_service = HallucinationDetectionService() 