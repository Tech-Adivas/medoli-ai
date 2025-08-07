"""
Test Data Generator for Clinical Documentation Service
Provides consistent test data for all test scenarios
"""

from datetime import datetime, timedelta
from typing import Dict, List, Any
from dataclasses import dataclass

from app.services.clinical_documentation_service import (
    PatientContext,
    ClinicalFindings,
    DocumentRequest,
    DocumentType,
    DocumentTemplate,
    DocumentPriority
)
from app.services.enhanced_rbac_service import AdvancedUserRole


class TestDataGenerator:
    """Generator for consistent test data"""
    
    @staticmethod
    def create_patient_context(
        patient_id: str = "P12345",
        mrn: str = "MRN001",
        name: str = "John Doe",
        age: int = 45,
        gender: str = "Male",
        **kwargs
    ) -> PatientContext:
        """Create a patient context with default or custom values"""
        defaults = {
            "admission_date": datetime.utcnow() - timedelta(days=3),
            "diagnosis": ["Hypertension", "Type 2 Diabetes"],
            "allergies": ["Penicillin"],
            "medications": [
                {"name": "Lisinopril", "dose": "10mg", "frequency": "daily"},
                {"name": "Metformin", "dose": "500mg", "frequency": "twice daily"}
            ],
            "vital_signs": {"bp": "140/90", "hr": "72", "temp": "98.6", "spo2": "98"},
            "chief_complaint": "Chest pain and shortness of breath"
        }
        
        # Override defaults with provided kwargs
        defaults.update(kwargs)
        
        return PatientContext(
            patient_id=patient_id,
            mrn=mrn,
            name=name,
            age=age,
            gender=gender,
            **defaults
        )
    
    @staticmethod
    def create_clinical_findings(
        subjective: str = "Patient reports chest pain for the past 2 days, worse with exertion",
        objective: str = "Physical examination reveals normal heart sounds, no murmurs",
        assessment: str = "Stable angina, rule out acute coronary syndrome",
        plan: str = "Continue current medications, schedule stress test, follow up in 1 week",
        **kwargs
    ) -> ClinicalFindings:
        """Create clinical findings with default or custom values"""
        defaults = {
            "physical_exam": {
                "general": "Alert and oriented",
                "cardiovascular": "Regular rate and rhythm, no murmurs",
                "pulmonary": "Clear to auscultation bilaterally"
            },
            "lab_results": {"troponin": "0.01", "ck_mb": "2.1"},
            "imaging_results": {"chest_xray": "Normal cardiac silhouette"},
            "procedures": ["EKG", "Cardiac enzymes"]
        }
        
        # Override defaults with provided kwargs
        defaults.update(kwargs)
        
        return ClinicalFindings(
            subjective=subjective,
            objective=objective,
            assessment=assessment,
            plan=plan,
            **defaults
        )
    
    @staticmethod
    def create_document_request(
        document_type: DocumentType = DocumentType.PROGRESS_NOTE,
        template: DocumentTemplate = DocumentTemplate.CARDIOLOGY,
        priority: DocumentPriority = DocumentPriority.ROUTINE,
        patient_context: PatientContext = None,
        clinical_findings: ClinicalFindings = None,
        **kwargs
    ) -> DocumentRequest:
        """Create a document request with default or custom values"""
        if patient_context is None:
            patient_context = TestDataGenerator.create_patient_context()
        
        if clinical_findings is None:
            clinical_findings = TestDataGenerator.create_clinical_findings()
        
        defaults = {
            "provider_notes": "Patient appears stable, continue current management",
            "voice_input": None,
            "previous_notes": ["Previous note from 2 days ago"],
            "specialty_requirements": {"cardiac_risk_factors": ["HTN", "DM"]}
        }
        
        # Override defaults with provided kwargs
        defaults.update(kwargs)
        
        return DocumentRequest(
            document_type=document_type,
            template=template,
            priority=priority,
            patient_context=patient_context,
            clinical_findings=clinical_findings,
            **defaults
        )
    
    @staticmethod
    def create_emergency_patient() -> PatientContext:
        """Create emergency department patient context"""
        return TestDataGenerator.create_patient_context(
            patient_id="P67890",
            mrn="MRN002",
            name="Jane Smith",
            age=35,
            gender="Female",
            diagnosis=["Pneumonia"],
            vital_signs={"bp": "120/80", "hr": "88", "temp": "101.2", "spo2": "94"},
            chief_complaint="Fever, cough, and shortness of breath for 3 days"
        )
    
    @staticmethod
    def create_emergency_findings() -> ClinicalFindings:
        """Create emergency department clinical findings"""
        return TestDataGenerator.create_clinical_findings(
            subjective="Patient reports fever, cough, and shortness of breath for 3 days",
            objective="Physical examination reveals crackles in right lower lobe",
            assessment="Community-acquired pneumonia",
            plan="Start antibiotics, chest X-ray, follow up in 48 hours",
            physical_exam={
                "general": "Febrile, tachypneic",
                "cardiovascular": "Regular rate and rhythm",
                "pulmonary": "Crackles in right lower lobe"
            },
            lab_results={"wbc": "12.5", "crp": "45"},
            imaging_results={"chest_xray": "Right lower lobe infiltrate"},
            procedures=["Chest X-ray", "Blood cultures"]
        )
    
    @staticmethod
    def create_surgical_patient() -> PatientContext:
        """Create surgical patient context"""
        return TestDataGenerator.create_patient_context(
            patient_id="P11111",
            mrn="MRN003",
            name="Robert Johnson",
            age=60,
            gender="Male",
            diagnosis=["Appendicitis"],
            vital_signs={"bp": "130/85", "hr": "85", "temp": "99.8", "spo2": "97"},
            chief_complaint="Right lower quadrant abdominal pain for 12 hours"
        )
    
    @staticmethod
    def create_surgical_findings() -> ClinicalFindings:
        """Create surgical clinical findings"""
        return TestDataGenerator.create_clinical_findings(
            subjective="Patient reports right lower quadrant abdominal pain for 12 hours",
            objective="Physical examination reveals right lower quadrant tenderness with rebound",
            assessment="Acute appendicitis",
            plan="Laparoscopic appendectomy, IV antibiotics",
            physical_exam={
                "general": "In mild distress",
                "abdomen": "Right lower quadrant tenderness with rebound",
                "cardiovascular": "Regular rate and rhythm"
            },
            lab_results={"wbc": "15.2", "crp": "78"},
            imaging_results={"ct_abdomen": "Enlarged appendix with surrounding inflammation"},
            procedures=["CT abdomen", "Laparoscopic appendectomy"]
        )
    
    @staticmethod
    def create_pediatric_patient() -> PatientContext:
        """Create pediatric patient context"""
        return TestDataGenerator.create_patient_context(
            patient_id="P22222",
            mrn="MRN004",
            name="Emma Wilson",
            age=8,
            gender="Female",
            diagnosis=["Asthma exacerbation"],
            vital_signs={"bp": "95/60", "hr": "110", "temp": "98.9", "spo2": "92"},
            chief_complaint="Wheezing and difficulty breathing for 2 days"
        )
    
    @staticmethod
    def create_pediatric_findings() -> ClinicalFindings:
        """Create pediatric clinical findings"""
        return TestDataGenerator.create_clinical_findings(
            subjective="Parent reports child has been wheezing and having difficulty breathing for 2 days",
            objective="Physical examination reveals bilateral wheezing and use of accessory muscles",
            assessment="Asthma exacerbation",
            plan="Albuterol nebulizer, oral steroids, follow up with pediatrician",
            physical_exam={
                "general": "Alert but in respiratory distress",
                "respiratory": "Bilateral wheezing, use of accessory muscles",
                "cardiovascular": "Tachycardic but regular rhythm"
            },
            lab_results={"peak_flow": "180"},
            imaging_results={"chest_xray": "Hyperinflated lungs"},
            procedures=["Peak flow measurement", "Albuterol nebulizer"]
        )
    
    @staticmethod
    def create_nursing_assessment() -> Dict[str, str]:
        """Create nursing assessment data"""
        return {
            "neurological": "Alert and oriented x3",
            "cardiovascular": "Regular rate and rhythm",
            "respiratory": "Clear breath sounds",
            "pain": "Pain scale 2/10",
            "mobility": "Ambulatory with assistance",
            "nutrition": "Eating 50% of meals",
            "elimination": "Regular bowel movements",
            "skin": "Intact, no pressure ulcers"
        }
    
    @staticmethod
    def create_nursing_interventions() -> List[str]:
        """Create nursing interventions list"""
        return [
            "Administered scheduled medications",
            "Assisted with ambulation",
            "Monitored vital signs q4h",
            "Provided pain management",
            "Assisted with activities of daily living",
            "Educated patient on discharge instructions"
        ]
    
    @staticmethod
    def create_voice_inputs() -> Dict[str, str]:
        """Create various voice input samples for testing"""
        return {
            "subjective": "Patient reports chest pain for the past 2 days, worse with exertion",
            "objective": "Physical examination reveals normal heart sounds, no murmurs",
            "assessment": "Assessment: Stable angina, rule out acute coronary syndrome",
            "plan": "Treatment plan: Continue current medications, schedule stress test",
            "mixed": "Patient reports chest pain. Physical exam normal. Assessment: Stable. Plan: Continue meds.",
            "emergency": "Patient presents with acute chest pain, diaphoretic, EKG shows ST elevation",
            "nursing": "Patient ambulated to bathroom with assistance, vital signs stable, pain controlled"
        }
    
    @staticmethod
    def create_provider_roles() -> List[AdvancedUserRole]:
        """Create list of provider roles for testing"""
        return [
            AdvancedUserRole.DOCTOR,
            AdvancedUserRole.NURSE,
            AdvancedUserRole.PHARMACIST,
            AdvancedUserRole.CARDIOLOGIST,
            AdvancedUserRole.SURGEON
        ]
    
    @staticmethod
    def create_document_types() -> List[DocumentType]:
        """Create list of document types for testing"""
        return [
            DocumentType.PROGRESS_NOTE,
            DocumentType.DISCHARGE_SUMMARY,
            DocumentType.CONSULTATION_NOTE,
            DocumentType.NURSING_NOTE,
            DocumentType.EMERGENCY_NOTE
        ]
    
    @staticmethod
    def create_templates() -> List[DocumentTemplate]:
        """Create list of templates for testing"""
        return [
            DocumentTemplate.CARDIOLOGY,
            DocumentTemplate.EMERGENCY,
            DocumentTemplate.GENERAL_MEDICINE,
            DocumentTemplate.NURSING_STANDARD,
            DocumentTemplate.SURGERY
        ]
    
    @staticmethod
    def create_priorities() -> List[DocumentPriority]:
        """Create list of priorities for testing"""
        return [
            DocumentPriority.ROUTINE,
            DocumentPriority.URGENT,
            DocumentPriority.STAT,
            DocumentPriority.DISCHARGE
        ]


# Convenience functions for common test scenarios
def create_cardiology_progress_note_request() -> DocumentRequest:
    """Create a cardiology progress note request"""
    return TestDataGenerator.create_document_request(
        document_type=DocumentType.PROGRESS_NOTE,
        template=DocumentTemplate.CARDIOLOGY
    )


def create_emergency_note_request() -> DocumentRequest:
    """Create an emergency note request"""
    return TestDataGenerator.create_document_request(
        document_type=DocumentType.EMERGENCY_NOTE,
        template=DocumentTemplate.EMERGENCY,
        priority=DocumentPriority.URGENT,
        patient_context=TestDataGenerator.create_emergency_patient(),
        clinical_findings=TestDataGenerator.create_emergency_findings()
    )


def create_discharge_summary_request() -> DocumentRequest:
    """Create a discharge summary request"""
    return TestDataGenerator.create_document_request(
        document_type=DocumentType.DISCHARGE_SUMMARY,
        template=DocumentTemplate.GENERAL_MEDICINE,
        priority=DocumentPriority.DISCHARGE
    )


def create_nursing_note_request() -> DocumentRequest:
    """Create a nursing note request"""
    return TestDataGenerator.create_document_request(
        document_type=DocumentType.NURSING_NOTE,
        template=DocumentTemplate.NURSING_STANDARD,
        patient_context=TestDataGenerator.create_patient_context(),
        clinical_findings=TestDataGenerator.create_clinical_findings()
    )


def create_batch_requests(count: int = 5) -> List[DocumentRequest]:
    """Create multiple document requests for batch testing"""
    requests = []
    
    # Progress note
    requests.append(create_cardiology_progress_note_request())
    
    # Emergency note
    requests.append(create_emergency_note_request())
    
    # Discharge summary
    requests.append(create_discharge_summary_request())
    
    # Nursing note
    requests.append(create_nursing_note_request())
    
    # Add more if needed
    for i in range(count - 4):
        requests.append(TestDataGenerator.create_document_request())
    
    return requests[:count] 