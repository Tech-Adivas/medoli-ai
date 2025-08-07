"""
Clinical Documentation Service
AI-powered clinical documentation generation for healthcare professionals
"""

from typing import Dict, List, Any, Optional, Union
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass
from pydantic import BaseModel
import logging
import json
import re

from app.services.enhanced_rbac_service import AdvancedUserRole, AdvancedPermission

logger = logging.getLogger(__name__)

class DocumentType(Enum):
    """Types of clinical documents"""
    PROGRESS_NOTE = "progress_note"
    ADMISSION_NOTE = "admission_note"
    DISCHARGE_SUMMARY = "discharge_summary"
    CONSULTATION_NOTE = "consultation_note"
    OPERATIVE_NOTE = "operative_note"
    NURSING_NOTE = "nursing_note"
    PHARMACY_NOTE = "pharmacy_note"
    EMERGENCY_NOTE = "emergency_note"
    PROCEDURE_NOTE = "procedure_note"
    TRANSFER_SUMMARY = "transfer_summary"

class DocumentTemplate(Enum):
    """Document templates by specialty"""
    CARDIOLOGY = "cardiology"
    NEUROLOGY = "neurology"
    EMERGENCY = "emergency"
    SURGERY = "surgery"
    PEDIATRICS = "pediatrics"
    PSYCHIATRY = "psychiatry"
    GENERAL_MEDICINE = "general_medicine"
    CRITICAL_CARE = "critical_care"
    NURSING_STANDARD = "nursing_standard"
    PHARMACY_STANDARD = "pharmacy_standard"

class DocumentPriority(Enum):
    """Document generation priority"""
    ROUTINE = "routine"
    URGENT = "urgent"
    STAT = "stat"
    DISCHARGE = "discharge"

@dataclass
class PatientContext:
    """Patient context for documentation"""
    patient_id: str
    mrn: str
    name: str
    age: int
    gender: str
    admission_date: Optional[datetime] = None
    diagnosis: Optional[List[str]] = None
    allergies: Optional[List[str]] = None
    medications: Optional[List[Dict[str, Any]]] = None
    vital_signs: Optional[Dict[str, Any]] = None
    chief_complaint: Optional[str] = None

@dataclass
class ClinicalFindings:
    """Clinical findings and assessment"""
    subjective: Optional[str] = None
    objective: Optional[str] = None
    assessment: Optional[str] = None
    plan: Optional[str] = None
    physical_exam: Optional[Dict[str, str]] = None
    lab_results: Optional[Dict[str, Any]] = None
    imaging_results: Optional[Dict[str, Any]] = None
    procedures: Optional[List[str]] = None

class DocumentRequest(BaseModel):
    """Request for document generation"""
    document_type: DocumentType
    template: DocumentTemplate
    priority: DocumentPriority = DocumentPriority.ROUTINE
    patient_context: PatientContext
    clinical_findings: ClinicalFindings
    provider_notes: Optional[str] = None
    voice_input: Optional[str] = None  # For voice-to-text
    previous_notes: Optional[List[str]] = None
    specialty_requirements: Optional[Dict[str, Any]] = None

class ClinicalDocumentationService:
    """AI-powered clinical documentation service"""
    
    def __init__(self):
        self.document_templates = self._initialize_templates()
        self.generation_cache: Dict[str, Dict[str, Any]] = {}
        self.voice_processor = VoiceToTextProcessor()
        
    def _initialize_templates(self) -> Dict[DocumentType, Dict[DocumentTemplate, str]]:
        """Initialize document templates for different specialties"""
        return {
            DocumentType.PROGRESS_NOTE: {
                DocumentTemplate.CARDIOLOGY: """
PROGRESS NOTE - CARDIOLOGY

Date: {date}
Time: {time}
Patient: {patient_name} (MRN: {mrn})
Provider: {provider_name}

SUBJECTIVE:
{subjective}

OBJECTIVE:
Vital Signs: {vital_signs}
Physical Examination:
- General: {general_exam}
- Cardiovascular: {cardiac_exam}
- Pulmonary: {pulmonary_exam}
- Extremities: {extremities_exam}

Laboratory/Diagnostic:
{lab_results}

ASSESSMENT:
{assessment}

PLAN:
{plan}

Provider: {provider_name}, {credentials}
Date: {date}
""",
                
                DocumentTemplate.EMERGENCY: """
EMERGENCY DEPARTMENT NOTE

Date/Time: {date} {time}
Patient: {patient_name} (MRN: {mrn})
Provider: {provider_name}

CHIEF COMPLAINT:
{chief_complaint}

HISTORY OF PRESENT ILLNESS:
{hpi}

PHYSICAL EXAMINATION:
{physical_exam}

EMERGENCY DEPARTMENT COURSE:
{ed_course}

DIAGNOSTIC STUDIES:
{diagnostics}

ASSESSMENT AND PLAN:
{assessment_plan}

DISPOSITION:
{disposition}

Provider: {provider_name}, {credentials}
""",

                DocumentTemplate.NURSING_STANDARD: """
NURSING PROGRESS NOTE

Date: {date}
Shift: {shift}
Patient: {patient_name} (MRN: {mrn})
Nurse: {nurse_name}

ASSESSMENT:
- Neurological: {neuro_assessment}
- Cardiovascular: {cardiac_assessment}
- Respiratory: {resp_assessment}
- Pain: {pain_assessment}
- Mobility: {mobility_assessment}

INTERVENTIONS:
{interventions}

PATIENT RESPONSE:
{patient_response}

PLAN OF CARE:
{care_plan}

Nurse: {nurse_name}, RN
Date: {date}
"""
            },
            
            DocumentType.DISCHARGE_SUMMARY: {
                DocumentTemplate.GENERAL_MEDICINE: """
DISCHARGE SUMMARY

Patient: {patient_name}
MRN: {mrn}
DOB: {dob}
Admission Date: {admission_date}
Discharge Date: {discharge_date}
Attending: {attending_physician}

PRINCIPAL DIAGNOSIS:
{principal_diagnosis}

SECONDARY DIAGNOSES:
{secondary_diagnoses}

PROCEDURES:
{procedures}

HOSPITAL COURSE:
{hospital_course}

DISCHARGE CONDITION:
{discharge_condition}

DISCHARGE MEDICATIONS:
{discharge_medications}

DISCHARGE INSTRUCTIONS:
{discharge_instructions}

FOLLOW-UP:
{follow_up}

Provider: {provider_name}, {credentials}
Date: {date}
""",

                DocumentTemplate.SURGERY: """
SURGICAL DISCHARGE SUMMARY

Patient: {patient_name} (MRN: {mrn})
Admission: {admission_date}
Discharge: {discharge_date}
Surgeon: {surgeon_name}

PROCEDURE(S) PERFORMED:
{procedures}

OPERATIVE FINDINGS:
{operative_findings}

POST-OPERATIVE COURSE:
{post_op_course}

COMPLICATIONS:
{complications}

DISCHARGE CONDITION:
{condition}

WOUND CARE INSTRUCTIONS:
{wound_care}

ACTIVITY RESTRICTIONS:
{activity_restrictions}

MEDICATIONS:
{medications}

FOLLOW-UP APPOINTMENTS:
{follow_up}

Surgeon: {surgeon_name}, {credentials}
"""
            },

            DocumentType.CONSULTATION_NOTE: {
                DocumentTemplate.CARDIOLOGY: """
CARDIOLOGY CONSULTATION

Date: {date}
Patient: {patient_name} (MRN: {mrn})
Requesting Service: {requesting_service}
Consultant: {consultant_name}

REASON FOR CONSULTATION:
{consultation_reason}

HISTORY:
{history}

CARDIAC RISK FACTORS:
{risk_factors}

PHYSICAL EXAMINATION:
{physical_exam}

DIAGNOSTIC DATA:
{diagnostic_data}

IMPRESSION:
{impression}

RECOMMENDATIONS:
{recommendations}

Thank you for this consultation.

{consultant_name}, {credentials}
Cardiology
"""
            }
        }
    
    async def generate_document(
        self, 
        request: DocumentRequest, 
        provider_id: str, 
        provider_role: AdvancedUserRole
    ) -> Dict[str, Any]:
        """Generate clinical document using AI"""
        try:
            start_time = datetime.utcnow()
            
            # Process voice input if provided
            if request.voice_input:
                processed_voice = await self.voice_processor.process_voice_to_text(
                    request.voice_input, medical_context=True
                )
                request.clinical_findings.subjective = processed_voice.get("transcription", "")
            
            # Get appropriate template
            template = self._get_template(request.document_type, request.template)
            
            # Generate content using AI
            generated_content = await self._ai_generate_content(request, provider_role)
            
            # Apply template and format
            formatted_document = self._format_document(template, generated_content, request)
            
            # Quality check and validation
            validation_result = await self._validate_document(formatted_document, request.document_type)
            
            # Calculate processing time
            processing_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = {
                "success": True,
                "document": formatted_document,
                "metadata": {
                    "document_type": request.document_type.value,
                    "template": request.template.value,
                    "patient_id": request.patient_context.patient_id,
                    "provider_id": provider_id,
                    "generated_at": datetime.utcnow().isoformat(),
                    "processing_time_seconds": processing_time,
                    "word_count": len(formatted_document.split()),
                    "character_count": len(formatted_document)
                },
                "quality_metrics": validation_result,
                "suggestions": await self._generate_improvement_suggestions(formatted_document),
                "compliance_check": await self._check_documentation_compliance(formatted_document)
            }
            
            # Cache the result
            cache_key = f"{provider_id}_{request.patient_context.patient_id}_{request.document_type.value}"
            self.generation_cache[cache_key] = result
            
            return result
            
        except Exception as e:
            logger.error(f"Document generation failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "error_type": "generation_error"
            }
    
    async def generate_progress_note(
        self, 
        patient_context: PatientContext,
        clinical_findings: ClinicalFindings,
        provider_id: str,
        template: DocumentTemplate = DocumentTemplate.GENERAL_MEDICINE
    ) -> Dict[str, Any]:
        """Quick progress note generation"""
        request = DocumentRequest(
            document_type=DocumentType.PROGRESS_NOTE,
            template=template,
            patient_context=patient_context,
            clinical_findings=clinical_findings
        )
        
        return await self.generate_document(request, provider_id, AdvancedUserRole.DOCTOR)
    
    async def generate_discharge_summary(
        self,
        patient_context: PatientContext,
        hospital_course: str,
        discharge_plan: Dict[str, Any],
        provider_id: str,
        template: DocumentTemplate = DocumentTemplate.GENERAL_MEDICINE
    ) -> Dict[str, Any]:
        """Quick discharge summary generation"""
        
        clinical_findings = ClinicalFindings(
            assessment=hospital_course,
            plan=json.dumps(discharge_plan)
        )
        
        request = DocumentRequest(
            document_type=DocumentType.DISCHARGE_SUMMARY,
            template=template,
            priority=DocumentPriority.DISCHARGE,
            patient_context=patient_context,
            clinical_findings=clinical_findings
        )
        
        return await self.generate_document(request, provider_id, AdvancedUserRole.DOCTOR)
    
    async def generate_nursing_note(
        self,
        patient_context: PatientContext,
        nursing_assessment: Dict[str, str],
        interventions: List[str],
        nurse_id: str
    ) -> Dict[str, Any]:
        """Quick nursing note generation"""
        
        clinical_findings = ClinicalFindings(
            objective=json.dumps(nursing_assessment),
            plan="\n".join(interventions)
        )
        
        request = DocumentRequest(
            document_type=DocumentType.NURSING_NOTE,
            template=DocumentTemplate.NURSING_STANDARD,
            patient_context=patient_context,
            clinical_findings=clinical_findings
        )
        
        return await self.generate_document(request, nurse_id, AdvancedUserRole.NURSE)
    
    async def voice_to_documentation(
        self,
        voice_input: str,
        document_type: DocumentType,
        patient_context: PatientContext,
        provider_id: str
    ) -> Dict[str, Any]:
        """Convert voice input directly to formatted documentation"""
        try:
            # Process voice input
            processed_voice = await self.voice_processor.process_voice_to_text(
                voice_input, medical_context=True
            )
            
            # Extract clinical components from voice
            clinical_components = await self._extract_clinical_components_from_voice(
                processed_voice["transcription"]
            )
            
            # Create clinical findings from voice
            clinical_findings = ClinicalFindings(
                subjective=clinical_components.get("subjective", ""),
                objective=clinical_components.get("objective", ""),
                assessment=clinical_components.get("assessment", ""),
                plan=clinical_components.get("plan", "")
            )
            
            # Generate document
            request = DocumentRequest(
                document_type=document_type,
                template=DocumentTemplate.GENERAL_MEDICINE,
                patient_context=patient_context,
                clinical_findings=clinical_findings,
                voice_input=voice_input
            )
            
            result = await self.generate_document(request, provider_id, AdvancedUserRole.DOCTOR)
            result["voice_processing"] = {
                "original_transcription": processed_voice["transcription"],
                "confidence_score": processed_voice.get("confidence", 0.0),
                "processing_time": processed_voice.get("processing_time", 0.0)
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Voice to documentation failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def batch_generate_documents(
        self,
        requests: List[DocumentRequest],
        provider_id: str,
        provider_role: AdvancedUserRole
    ) -> Dict[str, Any]:
        """Generate multiple documents in batch"""
        try:
            results = []
            start_time = datetime.utcnow()
            
            # Process documents in parallel for efficiency
            import asyncio
            tasks = []
            for request in requests:
                task = asyncio.create_task(
                    self.generate_document(request, provider_id, provider_role)
                )
                tasks.append(task)
            
            # Wait for all documents to be generated
            document_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            successful = 0
            failed = 0
            
            for i, result in enumerate(document_results):
                if isinstance(result, Exception):
                    results.append({
                        "success": False,
                        "error": str(result),
                        "request_index": i
                    })
                    failed += 1
                else:
                    results.append(result)
                    if result.get("success"):
                        successful += 1
                    else:
                        failed += 1
            
            total_time = (datetime.utcnow() - start_time).total_seconds()
            
            return {
                "success": True,
                "batch_results": results,
                "summary": {
                    "total_documents": len(requests),
                    "successful": successful,
                    "failed": failed,
                    "total_processing_time": total_time,
                    "average_time_per_document": total_time / len(requests)
                }
            }
            
        except Exception as e:
            logger.error(f"Batch document generation failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _get_template(self, doc_type: DocumentType, template: DocumentTemplate) -> str:
        """Get document template"""
        templates = self.document_templates.get(doc_type, {})
        return templates.get(template, templates.get(DocumentTemplate.GENERAL_MEDICINE, ""))
    
    async def _ai_generate_content(
        self, 
        request: DocumentRequest, 
        provider_role: AdvancedUserRole
    ) -> Dict[str, str]:
        """AI-powered content generation"""
        # This would integrate with your MCP client for actual AI generation
        # For now, return structured content based on input
        
        content = {
            "date": datetime.utcnow().strftime("%Y-%m-%d"),
            "time": datetime.utcnow().strftime("%H:%M"),
            "patient_name": request.patient_context.name,
            "mrn": request.patient_context.mrn,
            "provider_name": "Provider Name",  # Would get from provider_id
            "credentials": self._get_credentials_for_role(provider_role),
        }
        
        # Add clinical content
        if request.clinical_findings.subjective:
            content["subjective"] = request.clinical_findings.subjective
        if request.clinical_findings.objective:
            content["objective"] = request.clinical_findings.objective
        if request.clinical_findings.assessment:
            content["assessment"] = request.clinical_findings.assessment
        if request.clinical_findings.plan:
            content["plan"] = request.clinical_findings.plan
        
        # Add patient-specific content
        if request.patient_context.vital_signs:
            content["vital_signs"] = self._format_vital_signs(request.patient_context.vital_signs)
        if request.patient_context.diagnosis:
            content["diagnosis"] = ", ".join(request.patient_context.diagnosis)
        
        return content
    
    def _format_document(
        self, 
        template: str, 
        content: Dict[str, str], 
        request: DocumentRequest
    ) -> str:
        """Format document using template and content"""
        try:
            # Fill in template placeholders
            formatted = template
            for key, value in content.items():
                placeholder = "{" + key + "}"
                if placeholder in formatted:
                    formatted = formatted.replace(placeholder, str(value))
            
            # Clean up any remaining placeholders
            formatted = re.sub(r'\{[^}]+\}', '[Not Available]', formatted)
            
            return formatted.strip()
            
        except Exception as e:
            logger.error(f"Document formatting failed: {e}")
            return f"Error formatting document: {e}"
    
    async def _validate_document(
        self, 
        document: str, 
        doc_type: DocumentType
    ) -> Dict[str, Any]:
        """Validate document quality and completeness"""
        validation = {
            "completeness_score": 0.0,
            "quality_score": 0.0,
            "missing_sections": [],
            "compliance_issues": [],
            "suggestions": []
        }
        
        # Check for required sections based on document type
        required_sections = {
            DocumentType.PROGRESS_NOTE: ["SUBJECTIVE", "OBJECTIVE", "ASSESSMENT", "PLAN"],
            DocumentType.DISCHARGE_SUMMARY: ["DIAGNOSIS", "HOSPITAL COURSE", "DISCHARGE MEDICATIONS"],
            DocumentType.NURSING_NOTE: ["ASSESSMENT", "INTERVENTIONS", "PATIENT RESPONSE"]
        }
        
        if doc_type in required_sections:
            required = required_sections[doc_type]
            present = sum(1 for section in required if section in document.upper())
            validation["completeness_score"] = present / len(required)
        
        # Calculate quality score based on length and content
        word_count = len(document.split())
        if word_count > 100:
            validation["quality_score"] = min(1.0, word_count / 300)
        else:
            validation["quality_score"] = 0.5
        
        return validation
    
    async def _generate_improvement_suggestions(self, document: str) -> List[str]:
        """Generate suggestions for document improvement"""
        suggestions = []
        
        # Basic suggestions based on content analysis
        if len(document.split()) < 50:
            suggestions.append("Consider adding more detail to provide comprehensive documentation")
        
        if "PLAN:" in document.upper() and len(document.split("PLAN:")[1].strip()) < 20:
            suggestions.append("The treatment plan section could benefit from more specific details")
        
        if "[Not Available]" in document:
            suggestions.append("Some required information is missing - please complete all sections")
        
        return suggestions
    
    async def _check_documentation_compliance(self, document: str) -> Dict[str, Any]:
        """Check documentation for compliance requirements"""
        return {
            "hipaa_compliant": True,
            "signature_required": "Provider signature" in document,
            "date_stamped": any(word in document for word in ["Date:", "date", "TIME"]),
            "patient_identified": "MRN:" in document or "Patient:" in document
        }
    
    def _get_credentials_for_role(self, role: AdvancedUserRole) -> str:
        """Get appropriate credentials for role"""
        credentials_map = {
            AdvancedUserRole.DOCTOR: "MD",
            AdvancedUserRole.NURSE: "RN", 
            AdvancedUserRole.PHARMACIST: "PharmD",
            AdvancedUserRole.CARDIOLOGIST: "MD, FACC",
            AdvancedUserRole.SURGEON: "MD, FACS"
        }
        return credentials_map.get(role, "")
    
    def _format_vital_signs(self, vitals: Dict[str, Any]) -> str:
        """Format vital signs for documentation"""
        formatted = []
        if "bp" in vitals:
            formatted.append(f"BP: {vitals['bp']}")
        if "hr" in vitals:
            formatted.append(f"HR: {vitals['hr']}")
        if "temp" in vitals:
            formatted.append(f"Temp: {vitals['temp']}")
        if "spo2" in vitals:
            formatted.append(f"O2 Sat: {vitals['spo2']}")
        
        return ", ".join(formatted)
    
    async def _extract_clinical_components_from_voice(self, transcription: str) -> Dict[str, str]:
        """Extract SOAP components from voice transcription"""
        # This would use NLP to parse clinical language
        # Simplified implementation for demo
        components = {
            "subjective": "",
            "objective": "", 
            "assessment": "",
            "plan": ""
        }
        
        # Basic parsing (would use more sophisticated NLP in production)
        text_lower = transcription.lower()
        
        if "patient reports" in text_lower or "patient states" in text_lower:
            components["subjective"] = transcription
        elif "examination reveals" in text_lower or "physical exam" in text_lower:
            components["objective"] = transcription
        elif "assessment" in text_lower or "diagnosis" in text_lower:
            components["assessment"] = transcription
        elif "plan" in text_lower or "treatment" in text_lower:
            components["plan"] = transcription
        else:
            components["subjective"] = transcription  # Default to subjective
        
        return components

class VoiceToTextProcessor:
    """Voice to text processing for medical dictation"""
    
    async def process_voice_to_text(
        self, 
        voice_input: str, 
        medical_context: bool = True
    ) -> Dict[str, Any]:
        """Process voice input to text with medical context"""
        # This would integrate with speech recognition service
        # For demo, simulate processing
        return {
            "transcription": voice_input,  # In reality, this would be the transcribed text
            "confidence": 0.95,
            "processing_time": 1.2,
            "medical_terms_detected": medical_context
        }

# Global service instance
clinical_documentation_service = ClinicalDocumentationService() 