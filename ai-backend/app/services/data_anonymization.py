"""
Data Anonymization Service for HIPAA/DPDP/GDPR Compliance
Handles PII/PHI anonymization before AI processing
"""

import re
import hashlib
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime
import structlog

logger = structlog.get_logger()

class DataAnonymizationService:
    """Service for anonymizing PII/PHI data"""
    
    def __init__(self):
        # PII patterns
        self.pii_patterns = {
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "phone": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
            "credit_card": r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b',
            "ip_address": r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
            "date_of_birth": r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            "address": r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Drive|Dr)\b',
            "medical_record_number": r'\bMRN[:\s]*\d+\b',
            "patient_id": r'\bPID[:\s]*[A-Z0-9]+\b'
        }
        
        # PHI patterns
        self.phi_patterns = {
            "patient_name": r'\b(?:Patient|Name|Pt)[:\s]*[A-Za-z\s]+\b',
            "diagnosis": r'\b(?:Diagnosis|Dx)[:\s]*[A-Za-z\s]+\b',
            "medication": r'\b(?:Medication|Rx|Prescription)[:\s]*[A-Za-z\s]+\b',
            "symptoms": r'\b(?:Symptoms|Sx)[:\s]*[A-Za-z\s]+\b',
            "lab_results": r'\b(?:Lab|Test|Result)[:\s]*[A-Za-z0-9\s]+\b'
        }
    
    def anonymize_text(self, text: str, user_id: str, preserve_context: bool = True) -> str:
        """Anonymize PII/PHI in text while preserving medical context"""
        try:
            anonymized_text = text
            
            # Anonymize PII
            for pii_type, pattern in self.pii_patterns.items():
                anonymized_text = self._replace_with_hash(
                    anonymized_text, pattern, f"[{pii_type.upper()}_HASH]", user_id
                )
            
            # Anonymize PHI with medical context preservation
            for phi_type, pattern in self.phi_patterns.items():
                if preserve_context:
                    anonymized_text = self._replace_with_contextual_placeholder(
                        anonymized_text, pattern, phi_type, user_id
                    )
                else:
                    anonymized_text = self._replace_with_hash(
                        anonymized_text, pattern, f"[{phi_type.upper()}_HASH]", user_id
                    )
            
            logger.info("Text anonymized successfully", 
                       user_id=user_id, 
                       original_length=len(text),
                       anonymized_length=len(anonymized_text))
            
            return anonymized_text
            
        except Exception as e:
            logger.error("Text anonymization failed", 
                        user_id=user_id, 
                        error=str(e))
            return text  # Return original if anonymization fails
    
    def _replace_with_hash(self, text: str, pattern: str, placeholder: str, user_id: str) -> str:
        """Replace matched patterns with hashed values"""
        try:
            def hash_replacement(match):
                # Create deterministic hash based on user_id and matched text
                hash_input = f"{user_id}:{match.group()}"
                hash_value = hashlib.sha256(hash_input.encode()).hexdigest()[:8]
                return f"{placeholder}_{hash_value}"
            
            return re.sub(pattern, hash_replacement, text, flags=re.IGNORECASE)
            
        except Exception as e:
            logger.error("Hash replacement failed", error=str(e))
            return text
    
    def _replace_with_contextual_placeholder(self, text: str, pattern: str, phi_type: str, user_id: str) -> str:
        """Replace PHI with contextual placeholders that preserve medical meaning"""
        try:
            contextual_placeholders = {
                "patient_name": "[PATIENT_NAME]",
                "diagnosis": "[DIAGNOSIS_PRESENT]",
                "medication": "[MEDICATION_LISTED]",
                "symptoms": "[SYMPTOMS_DESCRIBED]",
                "lab_results": "[LAB_RESULTS_AVAILABLE]"
            }
            
            placeholder = contextual_placeholders.get(phi_type, f"[{phi_type.upper()}]")
            
            def contextual_replacement(match):
                # Add hash for uniqueness while preserving context
                hash_value = hashlib.sha256(f"{user_id}:{match.group()}".encode()).hexdigest()[:4]
                return f"{placeholder}_{hash_value}"
            
            return re.sub(pattern, contextual_replacement, text, flags=re.IGNORECASE)
            
        except Exception as e:
            logger.error("Contextual replacement failed", error=str(e))
            return text
    
    def anonymize_medical_record(self, record: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Anonymize a medical record"""
        try:
            anonymized_record = record.copy()
            
            # Fields to anonymize
            sensitive_fields = [
                "patient_name", "date_of_birth", "address", "phone", "email",
                "emergency_contact", "insurance_number", "medical_history"
            ]
            
            for field in sensitive_fields:
                if field in anonymized_record and anonymized_record[field]:
                    if isinstance(anonymized_record[field], str):
                        anonymized_record[field] = self.anonymize_text(
                            str(anonymized_record[field]), user_id
                        )
            
            logger.info("Medical record anonymized", user_id=user_id)
            return anonymized_record
            
        except Exception as e:
            logger.error("Medical record anonymization failed", 
                        user_id=user_id, 
                        error=str(e))
            return record
    
    def deanonymize_text(self, anonymized_text: str, user_id: str, mapping: Dict[str, str]) -> str:
        """Deanonymize text using provided mapping (for authorized access)"""
        try:
            deanonymized_text = anonymized_text
            
            # Replace placeholders with original values
            for placeholder, original_value in mapping.items():
                deanonymized_text = deanonymized_text.replace(placeholder, original_value)
            
            logger.info("Text deanonymized successfully", user_id=user_id)
            return deanonymized_text
            
        except Exception as e:
            logger.error("Text deanonymization failed", 
                        user_id=user_id, 
                        error=str(e))
            return anonymized_text
    
    def create_anonymization_mapping(self, original_text: str, user_id: str) -> Dict[str, str]:
        """Create mapping between original values and anonymized placeholders"""
        try:
            mapping = {}
            
            # Find all PII/PHI patterns
            all_patterns = {**self.pii_patterns, **self.phi_patterns}
            
            for pattern_type, pattern in all_patterns.items():
                matches = re.finditer(pattern, original_text, flags=re.IGNORECASE)
                
                for match in matches:
                    original_value = match.group()
                    hash_input = f"{user_id}:{original_value}"
                    hash_value = hashlib.sha256(hash_input.encode()).hexdigest()[:8]
                    placeholder = f"[{pattern_type.upper()}_HASH_{hash_value}]"
                    
                    mapping[placeholder] = original_value
            
            logger.info("Anonymization mapping created", 
                       user_id=user_id, 
                       mapping_size=len(mapping))
            
            return mapping
            
        except Exception as e:
            logger.error("Failed to create anonymization mapping", 
                        user_id=user_id, 
                        error=str(e))
            return {}
    
    def validate_anonymization(self, text: str) -> Dict[str, Any]:
        """Validate that text is properly anonymized"""
        try:
            validation_result = {
                "is_anonymized": True,
                "remaining_pii": [],
                "remaining_phi": [],
                "anonymization_score": 100.0
            }
            
            # Check for remaining PII
            for pii_type, pattern in self.pii_patterns.items():
                matches = re.findall(pattern, text, flags=re.IGNORECASE)
                if matches:
                    validation_result["remaining_pii"].extend(matches)
                    validation_result["is_anonymized"] = False
            
            # Check for remaining PHI
            for phi_type, pattern in self.phi_patterns.items():
                matches = re.findall(pattern, text, flags=re.IGNORECASE)
                if matches:
                    validation_result["remaining_phi"].extend(matches)
                    validation_result["is_anonymized"] = False
            
            # Calculate anonymization score
            total_sensitive_patterns = len(self.pii_patterns) + len(self.phi_patterns)
            remaining_patterns = len(validation_result["remaining_pii"]) + len(validation_result["remaining_phi"])
            
            if total_sensitive_patterns > 0:
                validation_result["anonymization_score"] = max(0, 100 - (remaining_patterns / total_sensitive_patterns) * 100)
            
            logger.info("Anonymization validation completed", 
                       is_anonymized=validation_result["is_anonymized"],
                       score=validation_result["anonymization_score"])
            
            return validation_result
            
        except Exception as e:
            logger.error("Anonymization validation failed", error=str(e))
            return {"is_anonymized": False, "error": str(e)} 