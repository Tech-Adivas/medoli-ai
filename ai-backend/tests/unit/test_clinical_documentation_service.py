"""
Comprehensive Test Suite for Clinical Documentation Service
Tests all implemented features including document generation, voice processing, validation, and compliance
"""

import pytest
import asyncio
import json
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, AsyncMock
from typing import Dict, List, Any

from app.services.clinical_documentation_service import (
    ClinicalDocumentationService,
    DocumentType,
    DocumentTemplate,
    DocumentPriority,
    DocumentRequest,
    PatientContext,
    ClinicalFindings,
    VoiceToTextProcessor
)
from app.services.enhanced_rbac_service import AdvancedUserRole


class TestClinicalDocumentationService:
    """Test suite for Clinical Documentation Service"""
    
    @pytest.fixture
    def service(self):
        """Initialize service instance"""
        return ClinicalDocumentationService()
    
    @pytest.fixture
    def sample_patient_context(self):
        """Sample patient context for testing"""
        return PatientContext(
            patient_id="P12345",
            mrn="MRN001",
            name="John Doe",
            age=45,
            gender="Male",
            admission_date=datetime.utcnow() - timedelta(days=3),
            diagnosis=["Hypertension", "Type 2 Diabetes"],
            allergies=["Penicillin"],
            medications=[
                {"name": "Lisinopril", "dose": "10mg", "frequency": "daily"},
                {"name": "Metformin", "dose": "500mg", "frequency": "twice daily"}
            ],
            vital_signs={"bp": "140/90", "hr": "72", "temp": "98.6", "spo2": "98"},
            chief_complaint="Chest pain and shortness of breath"
        )
    
    @pytest.fixture
    def sample_clinical_findings(self):
        """Sample clinical findings for testing"""
        return ClinicalFindings(
            subjective="Patient reports chest pain for the past 2 days, worse with exertion",
            objective="Physical examination reveals normal heart sounds, no murmurs",
            assessment="Stable angina, rule out acute coronary syndrome",
            plan="Continue current medications, schedule stress test, follow up in 1 week",
            physical_exam={
                "general": "Alert and oriented",
                "cardiovascular": "Regular rate and rhythm, no murmurs",
                "pulmonary": "Clear to auscultation bilaterally"
            },
            lab_results={"troponin": "0.01", "ck_mb": "2.1"},
            imaging_results={"chest_xray": "Normal cardiac silhouette"},
            procedures=["EKG", "Cardiac enzymes"]
        )
    
    @pytest.fixture
    def sample_document_request(self, sample_patient_context, sample_clinical_findings):
        """Sample document request for testing"""
        return DocumentRequest(
            document_type=DocumentType.PROGRESS_NOTE,
            template=DocumentTemplate.CARDIOLOGY,
            priority=DocumentPriority.ROUTINE,
            patient_context=sample_patient_context,
            clinical_findings=sample_clinical_findings,
            provider_notes="Patient appears stable, continue current management",
            voice_input=None,
            previous_notes=["Previous note from 2 days ago"],
            specialty_requirements={"cardiac_risk_factors": ["HTN", "DM"]}
        )

    # ============================================================================
    # UNIT TESTS - Core Service Initialization
    # ============================================================================
    
    def test_service_initialization(self, service):
        """Test service initialization and template loading"""
        assert service is not None
        assert hasattr(service, 'document_templates')
        assert hasattr(service, 'generation_cache')
        assert hasattr(service, 'voice_processor')
        
        # Check that templates are loaded
        assert DocumentType.PROGRESS_NOTE in service.document_templates
        assert DocumentType.DISCHARGE_SUMMARY in service.document_templates
        assert DocumentType.CONSULTATION_NOTE in service.document_templates
    
    def test_template_initialization(self, service):
        """Test that all document templates are properly initialized"""
        # Check progress note templates
        progress_templates = service.document_templates[DocumentType.PROGRESS_NOTE]
        assert DocumentTemplate.CARDIOLOGY in progress_templates
        assert DocumentTemplate.EMERGENCY in progress_templates
        assert DocumentTemplate.NURSING_STANDARD in progress_templates
        
        # Check discharge summary templates
        discharge_templates = service.document_templates[DocumentType.DISCHARGE_SUMMARY]
        assert DocumentTemplate.GENERAL_MEDICINE in discharge_templates
        assert DocumentTemplate.SURGERY in discharge_templates
        
        # Check consultation templates
        consultation_templates = service.document_templates[DocumentType.CONSULTATION_NOTE]
        assert DocumentTemplate.CARDIOLOGY in consultation_templates

    # ============================================================================
    # UNIT TESTS - Document Generation Core Functionality
    # ============================================================================
    
    @pytest.mark.asyncio
    async def test_generate_document_success(self, service, sample_document_request):
        """Test successful document generation"""
        provider_id = "DR001"
        provider_role = AdvancedUserRole.DOCTOR
        
        result = await service.generate_document(sample_document_request, provider_id, provider_role)
        
        assert result["success"] is True
        assert "document" in result
        assert "metadata" in result
        assert "quality_metrics" in result
        assert "suggestions" in result
        assert "compliance_check" in result
        
        # Check metadata
        metadata = result["metadata"]
        assert metadata["document_type"] == "progress_note"
        assert metadata["template"] == "cardiology"
        assert metadata["patient_id"] == "P12345"
        assert metadata["provider_id"] == provider_id
        assert "generated_at" in metadata
        assert "processing_time_seconds" in metadata
        assert "word_count" in metadata
        assert "character_count" in metadata
        
        # Check that document contains expected content
        document = result["document"]
        assert "PROGRESS NOTE - CARDIOLOGY" in document
        assert "John Doe" in document
        assert "MRN001" in document
        assert "SUBJECTIVE:" in document
        assert "OBJECTIVE:" in document
        assert "ASSESSMENT:" in document
        assert "PLAN:" in document
    
    @pytest.mark.asyncio
    async def test_generate_document_with_voice_input(self, service, sample_document_request):
        """Test document generation with voice input"""
        sample_document_request.voice_input = "Patient reports chest pain and shortness of breath"
        provider_id = "DR001"
        provider_role = AdvancedUserRole.DOCTOR
        
        with patch.object(service.voice_processor, 'process_voice_to_text', new_callable=AsyncMock) as mock_voice:
            mock_voice.return_value = {
                "transcription": "Patient reports chest pain and shortness of breath",
                "confidence": 0.95,
                "processing_time": 1.2,
                "medical_terms_detected": True
            }
            
            result = await service.generate_document(sample_document_request, provider_id, provider_role)
            
            assert result["success"] is True
            mock_voice.assert_called_once_with(sample_document_request.voice_input, medical_context=True)
    
    @pytest.mark.asyncio
    async def test_generate_document_error_handling(self, service, sample_document_request):
        """Test error handling in document generation"""
        provider_id = "DR001"
        provider_role = AdvancedUserRole.DOCTOR
        
        # Mock AI generation to raise an exception
        with patch.object(service, '_ai_generate_content', side_effect=Exception("AI Service Error")):
            result = await service.generate_document(sample_document_request, provider_id, provider_role)
            
            assert result["success"] is False
            assert "error" in result
            assert result["error_type"] == "generation_error"
    
    @pytest.mark.asyncio
    async def test_generate_document_caching(self, service, sample_document_request):
        """Test document generation caching"""
        provider_id = "DR001"
        provider_role = AdvancedUserRole.DOCTOR
        
        # Generate document twice
        result1 = await service.generate_document(sample_document_request, provider_id, provider_role)
        result2 = await service.generate_document(sample_document_request, provider_id, provider_role)
        
        assert result1["success"] is True
        assert result2["success"] is True
        
        # Check that cache key is created
        cache_key = f"{provider_id}_{sample_document_request.patient_context.patient_id}_{sample_document_request.document_type.value}"
        assert cache_key in service.generation_cache

    # ============================================================================
    # UNIT TESTS - Quick Document Generation Methods
    # ============================================================================
    
    @pytest.mark.asyncio
    async def test_generate_progress_note(self, service, sample_patient_context, sample_clinical_findings):
        """Test quick progress note generation"""
        provider_id = "DR001"
        template = DocumentTemplate.CARDIOLOGY
        
        result = await service.generate_progress_note(
            sample_patient_context, 
            sample_clinical_findings, 
            provider_id, 
            template
        )
        
        assert result["success"] is True
        assert "document" in result
        assert result["metadata"]["document_type"] == "progress_note"
        assert result["metadata"]["template"] == "cardiology"
    
    @pytest.mark.asyncio
    async def test_generate_discharge_summary(self, service, sample_patient_context):
        """Test quick discharge summary generation"""
        provider_id = "DR001"
        hospital_course = "Patient was admitted for chest pain evaluation. Cardiac workup was negative."
        discharge_plan = {
            "medications": ["Aspirin 81mg daily", "Lisinopril 10mg daily"],
            "follow_up": "Cardiology follow-up in 1 week",
            "activity": "Return to normal activities",
            "diet": "Low sodium diet"
        }
        
        result = await service.generate_discharge_summary(
            sample_patient_context,
            hospital_course,
            discharge_plan,
            provider_id
        )
        
        assert result["success"] is True
        assert "document" in result
        assert result["metadata"]["document_type"] == "discharge_summary"
        assert result["metadata"]["template"] == "general_medicine"
    
    @pytest.mark.asyncio
    async def test_generate_nursing_note(self, service, sample_patient_context):
        """Test quick nursing note generation"""
        nurse_id = "NUR001"
        nursing_assessment = {
            "neurological": "Alert and oriented x3",
            "cardiovascular": "Regular rate and rhythm",
            "respiratory": "Clear breath sounds",
            "pain": "Pain scale 2/10",
            "mobility": "Ambulatory with assistance"
        }
        interventions = [
            "Administered scheduled medications",
            "Assisted with ambulation",
            "Monitored vital signs"
        ]
        
        result = await service.generate_nursing_note(
            sample_patient_context,
            nursing_assessment,
            interventions,
            nurse_id
        )
        
        assert result["success"] is True
        assert "document" in result
        assert result["metadata"]["document_type"] == "nursing_note"
        assert result["metadata"]["template"] == "nursing_standard"

    # ============================================================================
    # UNIT TESTS - Voice-to-Documentation Feature
    # ============================================================================
    
    @pytest.mark.asyncio
    async def test_voice_to_documentation_success(self, service, sample_patient_context):
        """Test voice-to-documentation conversion"""
        voice_input = "Patient reports chest pain for the past 2 days, worse with exertion"
        document_type = DocumentType.PROGRESS_NOTE
        provider_id = "DR001"
        
        with patch.object(service.voice_processor, 'process_voice_to_text', new_callable=AsyncMock) as mock_voice:
            mock_voice.return_value = {
                "transcription": voice_input,
                "confidence": 0.95,
                "processing_time": 1.2,
                "medical_terms_detected": True
            }
            
            result = await service.voice_to_documentation(
                voice_input, 
                document_type, 
                sample_patient_context, 
                provider_id
            )
            
            assert result["success"] is True
            assert "document" in result
            assert "voice_processing" in result
            
            voice_processing = result["voice_processing"]
            assert voice_processing["original_transcription"] == voice_input
            assert voice_processing["confidence_score"] == 0.95
            assert voice_processing["processing_time"] == 1.2
    
    @pytest.mark.asyncio
    async def test_voice_to_documentation_error_handling(self, service, sample_patient_context):
        """Test voice-to-documentation error handling"""
        voice_input = "Invalid voice input"
        document_type = DocumentType.PROGRESS_NOTE
        provider_id = "DR001"
        
        with patch.object(service.voice_processor, 'process_voice_to_text', side_effect=Exception("Voice processing error")):
            result = await service.voice_to_documentation(
                voice_input, 
                document_type, 
                sample_patient_context, 
                provider_id
            )
            
            assert result["success"] is False
            assert "error" in result

    # ============================================================================
    # UNIT TESTS - Batch Document Generation
    # ============================================================================
    
    @pytest.mark.asyncio
    async def test_batch_generate_documents_success(self, service, sample_document_request):
        """Test successful batch document generation"""
        provider_id = "DR001"
        provider_role = AdvancedUserRole.DOCTOR
        
        # Create multiple requests
        requests = [sample_document_request, sample_document_request]
        
        result = await service.batch_generate_documents(requests, provider_id, provider_role)
        
        assert result["success"] is True
        assert "batch_results" in result
        assert "summary" in result
        
        summary = result["summary"]
        assert summary["total_documents"] == 2
        assert summary["successful"] == 2
        assert summary["failed"] == 0
        assert summary["total_processing_time"] >= 0  # Allow for very fast processing with mocks
        assert summary["average_time_per_document"] >= 0  # Allow for very fast processing with mocks
        
        batch_results = result["batch_results"]
        assert len(batch_results) == 2
        assert all(r["success"] for r in batch_results)
    
    @pytest.mark.asyncio
    async def test_batch_generate_documents_with_failures(self, service, sample_document_request):
        """Test batch generation with some failures"""
        provider_id = "DR001"
        provider_role = AdvancedUserRole.DOCTOR
        
        # Create requests with one that will fail
        requests = [sample_document_request, sample_document_request]
        
        # Mock one document to fail
        with patch.object(service, 'generate_document', side_effect=[{"success": True}, Exception("Test error")]):
            result = await service.batch_generate_documents(requests, provider_id, provider_role)
            
            assert result["success"] is True
            summary = result["summary"]
            assert summary["total_documents"] == 2
            assert summary["failed"] == 1

    # ============================================================================
    # UNIT TESTS - Template Management
    # ============================================================================
    
    def test_get_template_existing(self, service):
        """Test getting existing template"""
        template = service._get_template(DocumentType.PROGRESS_NOTE, DocumentTemplate.CARDIOLOGY)
        assert template is not None
        assert "PROGRESS NOTE - CARDIOLOGY" in template
        assert "{date}" in template
        assert "{patient_name}" in template
    
    def test_get_template_fallback(self, service):
        """Test template fallback to general medicine"""
        template = service._get_template(DocumentType.PROGRESS_NOTE, DocumentTemplate.NEUROLOGY)
        # Should fall back to general medicine template
        assert template is not None
    
    def test_get_template_nonexistent(self, service):
        """Test getting non-existent document type template"""
        template = service._get_template(DocumentType.ADMISSION_NOTE, DocumentTemplate.CARDIOLOGY)
        # Should return empty string for non-existent document type
        assert template == ""

    # ============================================================================
    # UNIT TESTS - AI Content Generation
    # ============================================================================
    
    @pytest.mark.asyncio
    async def test_ai_generate_content(self, service, sample_document_request):
        """Test AI content generation"""
        provider_role = AdvancedUserRole.DOCTOR
        
        content = await service._ai_generate_content(sample_document_request, provider_role)
        
        assert "date" in content
        assert "time" in content
        assert "patient_name" in content
        assert "mrn" in content
        assert "provider_name" in content
        assert "credentials" in content
        
        # Check that clinical content is included
        assert content["subjective"] == sample_document_request.clinical_findings.subjective
        assert content["objective"] == sample_document_request.clinical_findings.objective
        assert content["assessment"] == sample_document_request.clinical_findings.assessment
        assert content["plan"] == sample_document_request.clinical_findings.plan
    
    @pytest.mark.asyncio
    async def test_ai_generate_content_with_vitals(self, service, sample_document_request):
        """Test AI content generation with vital signs"""
        provider_role = AdvancedUserRole.DOCTOR
        
        content = await service._ai_generate_content(sample_document_request, provider_role)
        
        # Check vital signs formatting
        if sample_document_request.patient_context.vital_signs:
            assert "vital_signs" in content
            vitals_str = content["vital_signs"]
            assert "BP:" in vitals_str
            assert "HR:" in vitals_str
            assert "Temp:" in vitals_str
            assert "O2 Sat:" in vitals_str

    # ============================================================================
    # UNIT TESTS - Document Formatting
    # ============================================================================
    
    def test_format_document_success(self, service, sample_document_request):
        """Test document formatting"""
        template = service._get_template(DocumentType.PROGRESS_NOTE, DocumentTemplate.CARDIOLOGY)
        content = {
            "date": "2024-01-15",
            "time": "14:30",
            "patient_name": "John Doe",
            "mrn": "MRN001",
            "provider_name": "Dr. Smith",
            "credentials": "MD",
            "subjective": "Patient reports chest pain",
            "objective": "Normal examination",
            "assessment": "Stable",
            "plan": "Continue current treatment"
        }
        
        formatted = service._format_document(template, content, sample_document_request)
        
        assert "2024-01-15" in formatted
        assert "14:30" in formatted
        assert "John Doe" in formatted
        assert "MRN001" in formatted
        assert "Dr. Smith" in formatted
        assert "MD" in formatted
        assert "Patient reports chest pain" in formatted
        assert "Normal examination" in formatted
        assert "Stable" in formatted
        assert "Continue current treatment" in formatted
    
    def test_format_document_missing_placeholders(self, service, sample_document_request):
        """Test document formatting with missing placeholders"""
        template = "Test template with {missing_placeholder} and {another_missing}"
        content = {"existing": "value"}
        
        formatted = service._format_document(template, content, sample_document_request)
        
        assert "[Not Available]" in formatted
        assert "value" in formatted
    
    def test_format_document_error_handling(self, service, sample_document_request):
        """Test document formatting error handling"""
        template = "Test template"
        content = {"key": object()}  # Non-string value that can't be formatted
        
        formatted = service._format_document(template, content, sample_document_request)
        
        assert "Error formatting document" in formatted

    # ============================================================================
    # UNIT TESTS - Document Validation
    # ============================================================================
    
    @pytest.mark.asyncio
    async def test_validate_document_progress_note(self, service):
        """Test document validation for progress note"""
        document = """
        PROGRESS NOTE
        
        SUBJECTIVE: Patient reports chest pain
        OBJECTIVE: Normal examination
        ASSESSMENT: Stable condition
        PLAN: Continue treatment
        """
        
        validation = await service._validate_document(document, DocumentType.PROGRESS_NOTE)
        
        assert "completeness_score" in validation
        assert "quality_score" in validation
        assert "missing_sections" in validation
        assert "compliance_issues" in validation
        assert "suggestions" in validation
        
        # Should have high completeness score for progress note
        assert validation["completeness_score"] == 1.0  # All SOAP sections present
    
    @pytest.mark.asyncio
    async def test_validate_document_incomplete(self, service):
        """Test validation of incomplete document"""
        document = "Brief note with minimal content"
        
        validation = await service._validate_document(document, DocumentType.PROGRESS_NOTE)
        
        assert validation["completeness_score"] == 0.0  # No SOAP sections
        assert validation["quality_score"] == 0.5  # Low word count
    
    @pytest.mark.asyncio
    async def test_validate_document_discharge_summary(self, service):
        """Test document validation for discharge summary"""
        document = """
        DISCHARGE SUMMARY
        
        PRINCIPAL DIAGNOSIS: Chest pain
        HOSPITAL COURSE: Patient was treated
        DISCHARGE MEDICATIONS: Aspirin, Lisinopril
        """
        
        validation = await service._validate_document(document, DocumentType.DISCHARGE_SUMMARY)
        
        assert validation["completeness_score"] == 1.0  # All required sections present

    # ============================================================================
    # UNIT TESTS - Improvement Suggestions
    # ============================================================================
    
    @pytest.mark.asyncio
    async def test_generate_improvement_suggestions_short_document(self, service):
        """Test improvement suggestions for short document"""
        document = "Brief note"
        
        suggestions = await service._generate_improvement_suggestions(document)
        
        assert len(suggestions) > 0
        assert any("more detail" in suggestion.lower() for suggestion in suggestions)
    
    @pytest.mark.asyncio
    async def test_generate_improvement_suggestions_missing_plan(self, service):
        """Test improvement suggestions for document with missing plan details"""
        document = "PLAN: Continue"
        
        suggestions = await service._generate_improvement_suggestions(document)
        
        assert len(suggestions) > 0
        assert any("plan" in suggestion.lower() for suggestion in suggestions)
    
    @pytest.mark.asyncio
    async def test_generate_improvement_suggestions_missing_info(self, service):
        """Test improvement suggestions for document with missing information"""
        document = "Note with [Not Available] placeholder"
        
        suggestions = await service._generate_improvement_suggestions(document)
        
        assert len(suggestions) > 0
        assert any("missing" in suggestion.lower() for suggestion in suggestions)

    # ============================================================================
    # UNIT TESTS - Compliance Checking
    # ============================================================================
    
    @pytest.mark.asyncio
    async def test_check_documentation_compliance_compliant(self, service):
        """Test compliance checking for compliant document"""
        document = """
        Date: 2024-01-15
        Patient: John Doe (MRN: 12345)
        Provider signature: Dr. Smith
        """
        
        compliance = await service._check_documentation_compliance(document)
        
        assert compliance["hipaa_compliant"] is True
        assert compliance["signature_required"] is True
        assert compliance["date_stamped"] is True
        assert compliance["patient_identified"] is True
    
    @pytest.mark.asyncio
    async def test_check_documentation_compliance_non_compliant(self, service):
        """Test compliance checking for non-compliant document"""
        document = "Brief note without required elements"
        
        compliance = await service._check_documentation_compliance(document)
        
        assert compliance["hipaa_compliant"] is True  # Always true in current implementation
        assert compliance["signature_required"] is False
        assert compliance["date_stamped"] is False
        assert compliance["patient_identified"] is False

    # ============================================================================
    # UNIT TESTS - Credentials and Role Management
    # ============================================================================
    
    def test_get_credentials_for_role(self, service):
        """Test getting credentials for different roles"""
        assert service._get_credentials_for_role(AdvancedUserRole.DOCTOR) == "MD"
        assert service._get_credentials_for_role(AdvancedUserRole.NURSE) == "RN"
        assert service._get_credentials_for_role(AdvancedUserRole.PHARMACIST) == "PharmD"
        assert service._get_credentials_for_role(AdvancedUserRole.CARDIOLOGIST) == "MD, FACC"
        assert service._get_credentials_for_role(AdvancedUserRole.SURGEON) == "MD, FACS"
        assert service._get_credentials_for_role(AdvancedUserRole.ADMIN) == ""  # Unknown role

    # ============================================================================
    # UNIT TESTS - Vital Signs Formatting
    # ============================================================================
    
    def test_format_vital_signs_complete(self, service):
        """Test vital signs formatting with all values"""
        vitals = {
            "bp": "140/90",
            "hr": "72",
            "temp": "98.6",
            "spo2": "98"
        }
        
        formatted = service._format_vital_signs(vitals)
        
        assert "BP: 140/90" in formatted
        assert "HR: 72" in formatted
        assert "Temp: 98.6" in formatted
        assert "O2 Sat: 98" in formatted
    
    def test_format_vital_signs_partial(self, service):
        """Test vital signs formatting with partial values"""
        vitals = {
            "bp": "140/90",
            "hr": "72"
        }
        
        formatted = service._format_vital_signs(vitals)
        
        assert "BP: 140/90" in formatted
        assert "HR: 72" in formatted
        assert "Temp:" not in formatted
        assert "O2 Sat:" not in formatted
    
    def test_format_vital_signs_empty(self, service):
        """Test vital signs formatting with empty dict"""
        vitals = {}
        
        formatted = service._format_vital_signs(vitals)
        
        assert formatted == ""

    # ============================================================================
    # UNIT TESTS - Voice Component Extraction
    # ============================================================================
    
    @pytest.mark.asyncio
    async def test_extract_clinical_components_from_voice_subjective(self, service):
        """Test extracting subjective component from voice"""
        transcription = "Patient reports chest pain for the past 2 days"
        
        components = await service._extract_clinical_components_from_voice(transcription)
        
        assert components["subjective"] == transcription
        assert components["objective"] == ""
        assert components["assessment"] == ""
        assert components["plan"] == ""
    
    @pytest.mark.asyncio
    async def test_extract_clinical_components_from_voice_objective(self, service):
        """Test extracting objective component from voice"""
        transcription = "Physical examination reveals normal heart sounds"
        
        components = await service._extract_clinical_components_from_voice(transcription)
        
        assert components["objective"] == transcription
        assert components["subjective"] == ""
        assert components["assessment"] == ""
        assert components["plan"] == ""
    
    @pytest.mark.asyncio
    async def test_extract_clinical_components_from_voice_assessment(self, service):
        """Test extracting assessment component from voice"""
        transcription = "Assessment: Stable angina"
        
        components = await service._extract_clinical_components_from_voice(transcription)
        
        assert components["assessment"] == transcription
        assert components["subjective"] == ""
        assert components["objective"] == ""
        assert components["plan"] == ""
    
    @pytest.mark.asyncio
    async def test_extract_clinical_components_from_voice_plan(self, service):
        """Test extracting plan component from voice"""
        transcription = "Treatment plan: Continue current medications"
        
        components = await service._extract_clinical_components_from_voice(transcription)
        
        assert components["plan"] == transcription
        assert components["subjective"] == ""
        assert components["objective"] == ""
        assert components["assessment"] == ""
    
    @pytest.mark.asyncio
    async def test_extract_clinical_components_from_voice_default(self, service):
        """Test default assignment to subjective when no keywords found"""
        transcription = "General medical note without specific keywords"
        
        components = await service._extract_clinical_components_from_voice(transcription)
        
        assert components["subjective"] == transcription
        assert components["objective"] == ""
        assert components["assessment"] == ""
        assert components["plan"] == ""


class TestVoiceToTextProcessor:
    """Test suite for Voice to Text Processor"""
    
    @pytest.fixture
    def processor(self):
        """Initialize voice processor"""
        return VoiceToTextProcessor()
    
    @pytest.mark.asyncio
    async def test_process_voice_to_text_success(self, processor):
        """Test successful voice processing"""
        voice_input = "Patient reports chest pain"
        
        result = await processor.process_voice_to_text(voice_input, medical_context=True)
        
        assert "transcription" in result
        assert "confidence" in result
        assert "processing_time" in result
        assert "medical_terms_detected" in result
        
        assert result["transcription"] == voice_input
        assert result["confidence"] == 0.95
        assert result["processing_time"] == 1.2
        assert result["medical_terms_detected"] is True
    
    @pytest.mark.asyncio
    async def test_process_voice_to_text_non_medical(self, processor):
        """Test voice processing without medical context"""
        voice_input = "General text input"
        
        result = await processor.process_voice_to_text(voice_input, medical_context=False)
        
        assert result["medical_terms_detected"] is False


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestClinicalDocumentationIntegration:
    """Integration tests for clinical documentation service"""
    
    @pytest.fixture
    def service(self):
        """Initialize service for integration tests"""
        return ClinicalDocumentationService()
    
    @pytest.mark.asyncio
    async def test_end_to_end_document_generation(self, service):
        """Test complete end-to-end document generation workflow"""
        # Create patient context
        patient_context = PatientContext(
            patient_id="P12345",
            mrn="MRN001",
            name="Jane Smith",
            age=35,
            gender="Female",
            diagnosis=["Pneumonia"],
            vital_signs={"bp": "120/80", "hr": "88", "temp": "101.2", "spo2": "94"}
        )
        
        # Create clinical findings
        clinical_findings = ClinicalFindings(
            subjective="Patient reports fever, cough, and shortness of breath for 3 days",
            objective="Physical examination reveals crackles in right lower lobe",
            assessment="Community-acquired pneumonia",
            plan="Start antibiotics, chest X-ray, follow up in 48 hours"
        )
        
        # Create document request
        request = DocumentRequest(
            document_type=DocumentType.PROGRESS_NOTE,
            template=DocumentTemplate.EMERGENCY,
            patient_context=patient_context,
            clinical_findings=clinical_findings
        )
        
        # Generate document
        result = await service.generate_document(request, "DR001", AdvancedUserRole.DOCTOR)
        
        # Verify complete workflow
        assert result["success"] is True
        assert "EMERGENCY DEPARTMENT NOTE" in result["document"]
        assert "Jane Smith" in result["document"]
        assert "Pneumonia" in result["document"]
        assert result["quality_metrics"]["completeness_score"] > 0
        assert result["compliance_check"]["patient_identified"] is True
    
    @pytest.mark.asyncio
    async def test_voice_to_documentation_workflow(self, service):
        """Test complete voice-to-documentation workflow"""
        patient_context = PatientContext(
            patient_id="P12345",
            mrn="MRN001",
            name="John Doe",
            age=45,
            gender="Male"
        )
        
        voice_input = "Patient reports chest pain for the past 2 days, worse with exertion. Physical examination reveals normal heart sounds. Assessment: Stable angina. Plan: Continue current medications and schedule stress test."
        
        result = await service.voice_to_documentation(
            voice_input,
            DocumentType.PROGRESS_NOTE,
            patient_context,
            "DR001"
        )
        
        assert result["success"] is True
        assert "voice_processing" in result
        assert result["voice_processing"]["original_transcription"] == voice_input
        assert "PROGRESS NOTE" in result["document"]
    
    @pytest.mark.asyncio
    async def test_batch_processing_workflow(self, service):
        """Test batch processing workflow with multiple document types"""
        patient_context = PatientContext(
            patient_id="P12345",
            mrn="MRN001",
            name="Mary Johnson",
            age=60,
            gender="Female"
        )
        
        clinical_findings = ClinicalFindings(
            subjective="Patient reports fatigue",
            objective="Normal examination",
            assessment="Stable",
            plan="Continue monitoring"
        )
        
        # Create multiple document requests
        requests = [
            DocumentRequest(
                document_type=DocumentType.PROGRESS_NOTE,
                template=DocumentTemplate.GENERAL_MEDICINE,
                patient_context=patient_context,
                clinical_findings=clinical_findings
            ),
            DocumentRequest(
                document_type=DocumentType.NURSING_NOTE,
                template=DocumentTemplate.NURSING_STANDARD,
                patient_context=patient_context,
                clinical_findings=clinical_findings
            )
        ]
        
        result = await service.batch_generate_documents(requests, "DR001", AdvancedUserRole.DOCTOR)
        
        assert result["success"] is True
        assert result["summary"]["total_documents"] == 2
        assert result["summary"]["successful"] == 2
        assert len(result["batch_results"]) == 2


# ============================================================================
# PERFORMANCE TESTS
# ============================================================================

class TestClinicalDocumentationPerformance:
    """Performance tests for clinical documentation service"""
    
    @pytest.fixture
    def service(self):
        """Initialize service for performance tests"""
        return ClinicalDocumentationService()
    
    @pytest.mark.asyncio
    async def test_document_generation_performance(self, service):
        """Test document generation performance"""
        import time
        
        patient_context = PatientContext(
            patient_id="P12345",
            mrn="MRN001",
            name="Test Patient",
            age=50,
            gender="Male"
        )
        
        clinical_findings = ClinicalFindings(
            subjective="Test subjective",
            objective="Test objective",
            assessment="Test assessment",
            plan="Test plan"
        )
        
        request = DocumentRequest(
            document_type=DocumentType.PROGRESS_NOTE,
            template=DocumentTemplate.GENERAL_MEDICINE,
            patient_context=patient_context,
            clinical_findings=clinical_findings
        )
        
        start_time = time.time()
        result = await service.generate_document(request, "DR001", AdvancedUserRole.DOCTOR)
        end_time = time.time()
        
        processing_time = end_time - start_time
        
        assert result["success"] is True
        assert processing_time < 5.0  # Should complete within 5 seconds
        assert result["metadata"]["processing_time_seconds"] < 5.0
    
    @pytest.mark.asyncio
    async def test_batch_processing_performance(self, service):
        """Test batch processing performance"""
        import time
        
        patient_context = PatientContext(
            patient_id="P12345",
            mrn="MRN001",
            name="Test Patient",
            age=50,
            gender="Male"
        )
        
        clinical_findings = ClinicalFindings(
            subjective="Test subjective",
            objective="Test objective",
            assessment="Test assessment",
            plan="Test plan"
        )
        
        # Create 10 document requests
        requests = []
        for i in range(10):
            request = DocumentRequest(
                document_type=DocumentType.PROGRESS_NOTE,
                template=DocumentTemplate.GENERAL_MEDICINE,
                patient_context=patient_context,
                clinical_findings=clinical_findings
            )
            requests.append(request)
        
        start_time = time.time()
        result = await service.batch_generate_documents(requests, "DR001", AdvancedUserRole.DOCTOR)
        end_time = time.time()
        
        total_time = end_time - start_time
        
        assert result["success"] is True
        assert result["summary"]["total_documents"] == 10
        assert result["summary"]["successful"] == 10
        assert total_time < 30.0  # Should complete within 30 seconds
        assert result["summary"]["total_processing_time"] < 30.0


# ============================================================================
# ERROR HANDLING TESTS
# ============================================================================

class TestClinicalDocumentationErrorHandling:
    """Error handling tests for clinical documentation service"""
    
    @pytest.fixture
    def service(self):
        """Initialize service for error handling tests"""
        return ClinicalDocumentationService()
    
    @pytest.mark.asyncio
    async def test_invalid_document_type(self, service, sample_patient_context, sample_clinical_findings):
        """Test handling of invalid document type"""
        # This would need to be implemented based on how invalid document types are handled
        pass
    
    @pytest.mark.asyncio
    async def test_missing_patient_context(self, service, sample_clinical_findings):
        """Test handling of missing patient context"""
        # Test that creating a DocumentRequest with None patient_context raises validation error
        with pytest.raises(ValueError):
            request = DocumentRequest(
                document_type=DocumentType.PROGRESS_NOTE,
                template=DocumentTemplate.GENERAL_MEDICINE,
                patient_context=None,  # This should raise validation error
                clinical_findings=sample_clinical_findings
            )
    
    @pytest.mark.asyncio
    async def test_voice_processing_failure(self, service, sample_patient_context):
        """Test handling of voice processing failures"""
        voice_input = "Invalid voice input"
        
        with patch.object(service.voice_processor, 'process_voice_to_text', side_effect=Exception("Voice processing failed")):
            result = await service.voice_to_documentation(
                voice_input,
                DocumentType.PROGRESS_NOTE,
                sample_patient_context,
                "DR001"
            )
            
            assert result["success"] is False
            assert "error" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"]) 