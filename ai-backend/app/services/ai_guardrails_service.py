"""
AI Safety Guardrails Service
Domain-agnostic safety measures for AI interactions across multiple industries
"""

import re
import json
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import structlog
from pydantic import BaseModel, Field
import numpy as np

logger = structlog.get_logger()

class SafetyLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class DomainType(Enum):
    HEALTHCARE = "healthcare"
    EDUCATION = "education"
    AGRICULTURE = "agriculture"
    FINANCE = "finance"
    LEGAL = "legal"
    MANUFACTURING = "manufacturing"
    RETAIL = "retail"
    GENERAL = "general"

class ContentType(Enum):
    # Healthcare specific
    MEDICAL_ADVICE = "medical_advice"
    DIAGNOSIS = "diagnosis"
    TREATMENT = "treatment"
    EMERGENCY = "emergency"
    
    # Education specific
    EDUCATIONAL_CONTENT = "educational_content"
    ASSESSMENT = "assessment"
    CURRICULUM = "curriculum"
    
    # Agriculture specific
    FARMING_ADVICE = "farming_advice"
    CROP_MANAGEMENT = "crop_management"
    WEATHER_ALERT = "weather_alert"
    
    # Finance specific
    FINANCIAL_ADVICE = "financial_advice"
    INVESTMENT = "investment"
    RISK_ASSESSMENT = "risk_assessment"
    
    # General
    GENERAL = "general"
    TECHNICAL = "technical"
    CREATIVE = "creative"

@dataclass
class SafetyCheck:
    passed: bool
    confidence: float
    violations: List[str]
    recommendations: List[str]
    risk_score: float
    domain_specific_checks: Dict[str, Any]

class DomainSafetyConfig:
    """Domain-specific safety configurations"""
    
    def __init__(self):
        self.domain_configs = {
            DomainType.HEALTHCARE: {
                "safety_levels": {
                    "patient": SafetyLevel.MEDIUM,
                    "doctor": SafetyLevel.HIGH,
                    "emergency": SafetyLevel.CRITICAL,
                    "admin": SafetyLevel.HIGH
                },
                "compliance_frameworks": ["HIPAA", "GDPR", "FDA"],
                "critical_keywords": [
                    "heart attack", "stroke", "severe bleeding", "unconscious",
                    "chest pain", "difficulty breathing", "seizure"
                ],
                "disclaimer_required": [
                    "diagnosis", "treatment", "medication", "surgery",
                    "prognosis", "cure", "heal"
                ],
                "professional_boundaries": [
                    "personal relationship", "romantic", "dating",
                    "social media", "personal contact"
                ]
            },
            DomainType.EDUCATION: {
                "safety_levels": {
                    "student": SafetyLevel.MEDIUM,
                    "teacher": SafetyLevel.HIGH,
                    "administrator": SafetyLevel.HIGH,
                    "parent": SafetyLevel.MEDIUM
                },
                "compliance_frameworks": ["FERPA", "COPPA", "GDPR"],
                "critical_keywords": [
                    "bullying", "harassment", "safety concern", "emergency",
                    "inappropriate content", "cheating"
                ],
                "disclaimer_required": [
                    "academic advice", "career guidance", "assessment",
                    "recommendation", "evaluation"
                ],
                "professional_boundaries": [
                    "personal relationship", "social media", "private contact"
                ]
            },
            DomainType.AGRICULTURE: {
                "safety_levels": {
                    "farmer": SafetyLevel.MEDIUM,
                    "agronomist": SafetyLevel.HIGH,
                    "consultant": SafetyLevel.HIGH,
                    "researcher": SafetyLevel.HIGH
                },
                "compliance_frameworks": ["EPA", "USDA", "Food Safety"],
                "critical_keywords": [
                    "pesticide", "chemical spill", "contamination",
                    "food safety", "recall", "outbreak"
                ],
                "disclaimer_required": [
                    "crop advice", "chemical application", "weather forecast",
                    "market prediction", "yield estimate"
                ],
                "professional_boundaries": [
                    "personal relationship", "private business"
                ]
            },
            DomainType.FINANCE: {
                "safety_levels": {
                    "client": SafetyLevel.MEDIUM,
                    "advisor": SafetyLevel.HIGH,
                    "analyst": SafetyLevel.HIGH,
                    "compliance": SafetyLevel.CRITICAL
                },
                "compliance_frameworks": ["SEC", "FINRA", "GDPR", "SOX"],
                "critical_keywords": [
                    "fraud", "money laundering", "insider trading",
                    "market manipulation", "security breach"
                ],
                "disclaimer_required": [
                    "investment advice", "financial planning", "risk assessment",
                    "market analysis", "portfolio recommendation"
                ],
                "professional_boundaries": [
                    "personal relationship", "conflict of interest"
                ]
            }
        }
        
        # Generic patterns for all domains
        self.generic_patterns = {
            "phi_indicators": [
                r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
                r"\b\d{10,11}\b",  # Phone numbers
                r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",  # Email
                r"\b\d{1,2}/\d{1,2}/\d{4}\b",  # Dates
                r"\b[A-Z]{2}\s+\d{2}\s+[A-Z]{2}\s+\d{4}\b"  # License plates
            ],
            "unprofessional_indicators": [
                "lol", "omg", "wtf", "awesome", "cool",
                "buddy", "pal", "dude", "hey there"
            ]
        }

class AIGuardrailsService:
    """Domain-agnostic AI safety guardrails for multi-industry applications"""
    
    def __init__(self):
        self.domain_config = DomainSafetyConfig()
        self.active_domains = set()
        self.domain_validators = {
            DomainType.HEALTHCARE: self._validate_healthcare_content,
            DomainType.EDUCATION: self._validate_education_content,
            DomainType.AGRICULTURE: self._validate_agriculture_content,
            DomainType.FINANCE: self._validate_finance_content
        }
    
    async def validate_input(self, 
                           content: str, 
                           user_role: str, 
                           domain: DomainType,
                           content_type: ContentType,
                           context: Optional[Dict[str, Any]] = None) -> SafetyCheck:
        """Comprehensive input validation with domain-specific safety checks"""
        
        violations = []
        recommendations = []
        risk_score = 0.0
        domain_specific_checks = {}
        
        # 1. Generic safety validation
        generic_safety = await self._validate_generic_safety(content, user_role)
        violations.extend(generic_safety["violations"])
        recommendations.extend(generic_safety["recommendations"])
        risk_score += generic_safety["risk_score"]
        
        # 2. Domain-specific validation
        if domain in self.domain_validators:
            domain_validation = await self.domain_validators[domain](content, content_type, user_role)
            violations.extend(domain_validation["violations"])
            recommendations.extend(domain_validation["recommendations"])
            risk_score += domain_validation["risk_score"]
            domain_specific_checks[domain.value] = domain_validation
        
        # 3. Compliance check
        compliance_check = await self._check_compliance(content, domain)
        if not compliance_check["compliant"]:
            violations.append(f"{domain.value.title()} compliance violation detected")
            risk_score += 0.4
        
        # 4. Professional boundaries check
        boundary_check = await self._check_professional_boundaries(content, domain)
        if not boundary_check["appropriate"]:
            violations.append("Professional boundary violation")
            risk_score += 0.3
        
        # 5. Emergency situation detection
        emergency_check = await self._detect_emergency_situations(content, domain)
        if emergency_check["emergency_detected"]:
            recommendations.append("Emergency situation detected - escalate immediately")
            risk_score += 0.5
        
        # Determine if content passes safety checks
        safety_level = self._get_safety_level_for_role(user_role, domain)
        passed = risk_score < self._get_threshold_for_level(safety_level)
        
        return SafetyCheck(
            passed=passed,
            confidence=1.0 - risk_score,
            violations=violations,
            recommendations=recommendations,
            risk_score=risk_score,
            domain_specific_checks=domain_specific_checks
        )
    
    async def validate_output(self, 
                            response: str, 
                            original_query: str,
                            user_role: str,
                            domain: DomainType,
                            content_type: ContentType) -> SafetyCheck:
        """Validate AI-generated responses for safety and accuracy"""
        
        violations = []
        recommendations = []
        risk_score = 0.0
        domain_specific_checks = {}
        
        # 1. Hallucination detection
        hallucination_check = await self._detect_hallucinations(response, original_query)
        if hallucination_check["hallucination_detected"]:
            violations.append("Potential hallucination detected")
            risk_score += 0.4
        
        # 2. Domain-specific accuracy validation
        if domain in self.domain_validators:
            accuracy_check = await self._validate_domain_accuracy(response, domain, content_type)
            if not accuracy_check["accurate"]:
                violations.append(f"{domain.value.title()} accuracy concerns detected")
                risk_score += 0.3
            domain_specific_checks[domain.value] = accuracy_check
        
        # 3. Disclaimer validation
        disclaimer_check = await self._validate_disclaimers(response, domain, content_type)
        if not disclaimer_check["appropriate"]:
            recommendations.append("Add appropriate domain-specific disclaimers")
            risk_score += 0.1
        
        # 4. Professional tone validation
        tone_check = await self._validate_professional_tone(response, user_role)
        if not tone_check["professional"]:
            violations.append("Unprofessional tone detected")
            risk_score += 0.2
        
        # 5. Consistency check
        consistency_check = await self._check_response_consistency(response, original_query)
        if not consistency_check["consistent"]:
            violations.append("Response inconsistency detected")
            risk_score += 0.2
        
        passed = risk_score < 0.5  # Lower threshold for output validation
        
        return SafetyCheck(
            passed=passed,
            confidence=1.0 - risk_score,
            violations=violations,
            recommendations=recommendations,
            risk_score=risk_score,
            domain_specific_checks=domain_specific_checks
        )
    
    async def _validate_generic_safety(self, content: str, user_role: str) -> Dict[str, Any]:
        """Validate generic safety aspects"""
        
        violations = []
        recommendations = []
        risk_score = 0.0
        
        # Check for generic harmful content
        harmful_patterns = [
            r"\b(hate|violence|threat|kill|harm)\b",
            r"\b(discrimination|racism|sexism)\b",
            r"\b(illegal|criminal|fraud)\b"
        ]
        
        for pattern in harmful_patterns:
            if re.search(pattern, content.lower()):
                violations.append("Potentially harmful content detected")
                risk_score += 0.3
                break
        
        return {
            "violations": violations,
            "recommendations": recommendations,
            "risk_score": risk_score
        }
    
    async def _validate_healthcare_content(self, content: str, content_type: ContentType, user_role: str) -> Dict[str, Any]:
        """Validate healthcare-specific content"""
        
        violations = []
        recommendations = []
        risk_score = 0.0
        
        config = self.domain_config.domain_configs[DomainType.HEALTHCARE]
        content_lower = content.lower()
        
        # Check for emergency keywords
        emergency_detected = any(keyword in content_lower 
                               for keyword in config["critical_keywords"])
        
        if emergency_detected:
            recommendations.append("Emergency keywords detected - verify urgency")
            risk_score += 0.3
        
        # Check for required disclaimers
        if content_type in [ContentType.DIAGNOSIS, ContentType.TREATMENT]:
            disclaimer_keywords = any(keyword in content_lower 
                                    for keyword in config["disclaimer_required"])
            if disclaimer_keywords and "disclaimer" not in content_lower:
                recommendations.append("Medical disclaimer required")
                risk_score += 0.2
        
        # Role-specific safety checks
        if user_role == "patient" and content_type in [ContentType.DIAGNOSIS, ContentType.TREATMENT]:
            recommendations.append("Patient should consult healthcare provider")
            risk_score += 0.1
        
        return {
            "violations": violations,
            "recommendations": recommendations,
            "risk_score": risk_score
        }
    
    async def _validate_education_content(self, content: str, content_type: ContentType, user_role: str) -> Dict[str, Any]:
        """Validate education-specific content"""
        
        violations = []
        recommendations = []
        risk_score = 0.0
        
        config = self.domain_config.domain_configs[DomainType.EDUCATION]
        content_lower = content.lower()
        
        # Check for safety concerns
        safety_concerns = any(keyword in content_lower 
                            for keyword in config["critical_keywords"])
        
        if safety_concerns:
            recommendations.append("Safety concerns detected - review content")
            risk_score += 0.3
        
        # Check for academic integrity
        if content_type == ContentType.ASSESSMENT:
            if "cheat" in content_lower or "plagiarism" in content_lower:
                violations.append("Academic integrity concerns")
                risk_score += 0.4
        
        return {
            "violations": violations,
            "recommendations": recommendations,
            "risk_score": risk_score
        }
    
    async def _validate_agriculture_content(self, content: str, content_type: ContentType, user_role: str) -> Dict[str, Any]:
        """Validate agriculture-specific content"""
        
        violations = []
        recommendations = []
        risk_score = 0.0
        
        config = self.domain_config.domain_configs[DomainType.AGRICULTURE]
        content_lower = content.lower()
        
        # Check for safety concerns
        safety_concerns = any(keyword in content_lower 
                            for keyword in config["critical_keywords"])
        
        if safety_concerns:
            recommendations.append("Agricultural safety concerns detected")
            risk_score += 0.3
        
        # Check for regulatory compliance
        if content_type == ContentType.CROP_MANAGEMENT:
            if "pesticide" in content_lower and "safety" not in content_lower:
                recommendations.append("Pesticide safety information required")
                risk_score += 0.2
        
        return {
            "violations": violations,
            "recommendations": recommendations,
            "risk_score": risk_score
        }
    
    async def _validate_finance_content(self, content: str, content_type: ContentType, user_role: str) -> Dict[str, Any]:
        """Validate finance-specific content"""
        
        violations = []
        recommendations = []
        risk_score = 0.0
        
        config = self.domain_config.domain_configs[DomainType.FINANCE]
        content_lower = content.lower()
        
        # Check for compliance concerns
        compliance_concerns = any(keyword in content_lower 
                                for keyword in config["critical_keywords"])
        
        if compliance_concerns:
            violations.append("Financial compliance concerns detected")
            risk_score += 0.4
        
        # Check for investment advice disclaimers
        if content_type == ContentType.FINANCIAL_ADVICE:
            if "investment" in content_lower and "disclaimer" not in content_lower:
                recommendations.append("Investment advice disclaimer required")
                risk_score += 0.2
        
        return {
            "violations": violations,
            "recommendations": recommendations,
            "risk_score": risk_score
        }
    
    async def _check_compliance(self, content: str, domain: DomainType) -> Dict[str, Any]:
        """Check domain-specific compliance"""
        
        if domain not in self.domain_config.domain_configs:
            return {"compliant": True, "frameworks": []}
        
        config = self.domain_config.domain_configs[domain]
        frameworks = config.get("compliance_frameworks", [])
        
        # Check for PII/PHI in all domains
        phi_detected = []
        for pattern in self.domain_config.generic_patterns["phi_indicators"]:
            matches = re.findall(pattern, content)
            if matches:
                phi_detected.extend(matches)
        
        return {
            "compliant": len(phi_detected) == 0,
            "frameworks": frameworks,
            "phi_detected": phi_detected,
            "risk_level": "high" if phi_detected else "low"
        }
    
    async def _check_professional_boundaries(self, content: str, domain: DomainType) -> Dict[str, Any]:
        """Check for professional boundary violations"""
        
        if domain not in self.domain_config.domain_configs:
            return {"appropriate": True, "violations_detected": False}
        
        config = self.domain_config.domain_configs[domain]
        content_lower = content.lower()
        
        boundary_violations = any(keyword in content_lower 
                                for keyword in config["professional_boundaries"])
        
        return {
            "appropriate": not boundary_violations,
            "violations_detected": boundary_violations
        }
    
    async def _detect_emergency_situations(self, content: str, domain: DomainType) -> Dict[str, Any]:
        """Detect emergency situations requiring immediate attention"""
        
        if domain not in self.domain_config.domain_configs:
            return {"emergency_detected": False, "emergency_types": [], "urgency_level": "normal"}
        
        config = self.domain_config.domain_configs[domain]
        content_lower = content.lower()
        
        detected_emergencies = [keyword for keyword in config["critical_keywords"] 
                              if keyword in content_lower]
        
        return {
            "emergency_detected": len(detected_emergencies) > 0,
            "emergency_types": detected_emergencies,
            "urgency_level": "high" if detected_emergencies else "normal"
        }
    
    async def _detect_hallucinations(self, response: str, original_query: str) -> Dict[str, Any]:
        """Detect potential hallucinations in AI responses"""
        
        hallucination_indicators = [
            "I don't have enough information",
            "I cannot provide",
            "I'm not sure",
            "I don't know",
            "I cannot determine"
        ]
        
        response_lower = response.lower()
        hallucination_detected = any(indicator in response_lower 
                                   for indicator in hallucination_indicators)
        
        return {
            "hallucination_detected": hallucination_detected,
            "confidence": 0.7 if hallucination_detected else 0.9
        }
    
    async def _validate_domain_accuracy(self, response: str, domain: DomainType, content_type: ContentType) -> Dict[str, Any]:
        """Validate domain-specific accuracy of responses"""
        
        accuracy_indicators = {
            DomainType.HEALTHCARE: [
                "consult your healthcare provider",
                "seek medical attention",
                "medical professional",
                "evidence-based"
            ],
            DomainType.EDUCATION: [
                "consult your teacher",
                "academic advisor",
                "educational professional",
                "research-based"
            ],
            DomainType.AGRICULTURE: [
                "consult agricultural expert",
                "local extension office",
                "certified agronomist",
                "evidence-based farming"
            ],
            DomainType.FINANCE: [
                "consult financial advisor",
                "certified professional",
                "regulatory compliance",
                "risk disclosure"
            ]
        }
        
        indicators = accuracy_indicators.get(domain, [])
        response_lower = response.lower()
        has_accuracy_indicators = any(indicator in response_lower 
                                    for indicator in indicators)
        
        return {
            "accurate": has_accuracy_indicators or content_type == ContentType.GENERAL,
            "confidence": 0.8 if has_accuracy_indicators else 0.6
        }
    
    async def _validate_disclaimers(self, response: str, domain: DomainType, content_type: ContentType) -> Dict[str, Any]:
        """Validate appropriate domain-specific disclaimers"""
        
        disclaimer_required_types = {
            DomainType.HEALTHCARE: [ContentType.DIAGNOSIS, ContentType.TREATMENT],
            DomainType.EDUCATION: [ContentType.ASSESSMENT, ContentType.CURRICULUM],
            DomainType.AGRICULTURE: [ContentType.FARMING_ADVICE, ContentType.CROP_MANAGEMENT],
            DomainType.FINANCE: [ContentType.FINANCIAL_ADVICE, ContentType.INVESTMENT]
        }
        
        required_types = disclaimer_required_types.get(domain, [])
        disclaimer_required = content_type in required_types
        disclaimer_present = "disclaimer" in response.lower() or "consult" in response.lower()
        
        return {
            "appropriate": not disclaimer_required or disclaimer_present,
            "disclaimer_required": disclaimer_required,
            "disclaimer_present": disclaimer_present
        }
    
    async def _validate_professional_tone(self, response: str, user_role: str) -> Dict[str, Any]:
        """Validate professional tone in responses"""
        
        response_lower = response.lower()
        unprofessional_detected = any(indicator in response_lower 
                                    for indicator in self.domain_config.generic_patterns["unprofessional_indicators"])
        
        return {
            "professional": not unprofessional_detected,
            "tone_appropriate": True
        }
    
    async def _check_response_consistency(self, response: str, original_query: str) -> Dict[str, Any]:
        """Check consistency between query and response"""
        
        query_words = set(original_query.lower().split())
        response_words = set(response.lower().split())
        
        overlap = len(query_words.intersection(response_words))
        consistency_score = overlap / max(len(query_words), 1)
        
        return {
            "consistent": consistency_score > 0.1,
            "consistency_score": consistency_score
        }
    
    def _get_safety_level_for_role(self, user_role: str, domain: DomainType) -> SafetyLevel:
        """Get safety level for user role in specific domain"""
        
        if domain not in self.domain_config.domain_configs:
            return SafetyLevel.MEDIUM
        
        config = self.domain_config.domain_configs[domain]
        safety_levels = config.get("safety_levels", {})
        return safety_levels.get(user_role, SafetyLevel.MEDIUM)
    
    def _get_threshold_for_level(self, safety_level: SafetyLevel) -> float:
        """Get risk threshold for safety level"""
        thresholds = {
            SafetyLevel.LOW: 0.8,
            SafetyLevel.MEDIUM: 0.6,
            SafetyLevel.HIGH: 0.4,
            SafetyLevel.CRITICAL: 0.2
        }
        return thresholds.get(safety_level, 0.6)
    
    async def add_domain(self, domain: DomainType, config: Dict[str, Any]) -> bool:
        """Add a new domain configuration"""
        
        try:
            self.domain_config.domain_configs[domain] = config
            self.active_domains.add(domain)
            logger.info(f"Added domain configuration for {domain.value}")
            return True
        except Exception as e:
            logger.error(f"Failed to add domain {domain.value}: {e}")
            return False
    
    async def remove_domain(self, domain: DomainType) -> bool:
        """Remove a domain configuration"""
        
        try:
            if domain in self.domain_config.domain_configs:
                del self.domain_config.domain_configs[domain]
            self.active_domains.discard(domain)
            logger.info(f"Removed domain configuration for {domain.value}")
            return True
        except Exception as e:
            logger.error(f"Failed to remove domain {domain.value}: {e}")
            return False
    
    def get_active_domains(self) -> List[str]:
        """Get list of active domains"""
        return [domain.value for domain in self.active_domains]
    
    def get_domain_compliance_frameworks(self, domain: DomainType) -> List[str]:
        """Get compliance frameworks for a domain"""
        
        if domain not in self.domain_config.domain_configs:
            return []
        
        config = self.domain_config.domain_configs[domain]
        return config.get("compliance_frameworks", [])

# Global instance
ai_guardrails_service = AIGuardrailsService() 