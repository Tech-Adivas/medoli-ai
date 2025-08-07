"""
Autonomous Integration Service
Integrates autonomous agents with existing Medoli AI system
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
import asyncio
from dataclasses import dataclass

from .autonomous_agents import MasterAgentOrchestrator
from .autonomous_agents.clinical_documentation_agent import AutonomousClinicalDocumentationAgent
from .autonomous_agents.workflow_orchestration_agent import IntelligentWorkflowOrchestrationAgent
from .autonomous_agents.quality_assurance_agent import AutonomousQualityAssuranceAgent
from .autonomous_agents.patient_context_agent import IntelligentPatientContextAgent
from .autonomous_agents.clinical_decision_agent import AutonomousClinicalDecisionSupportAgent
from .autonomous_agents.voice_processing_agent import IntelligentVoiceAgent
from .autonomous_agents.compliance_agent import AutonomousComplianceAgent

from app.services.clinical_documentation_service import (
    ClinicalDocumentationService, DocumentRequest, PatientContext, 
    ClinicalFindings, DocumentType, DocumentTemplate, DocumentPriority
)
from app.services.enhanced_rbac_service import AdvancedUserRole, AdvancedPermission
from app.services.enhanced_provider_manager import EnhancedProviderManager
from app.services.enhanced_cache_service import EnhancedCacheService

logger = logging.getLogger(__name__)

@dataclass
class AutonomousIntegrationConfig:
    """Configuration for autonomous integration"""
    enable_autonomous_mode: bool = True
    autonomous_confidence_threshold: float = 0.8
    enable_autonomous_approval: bool = True
    enable_autonomous_escalation: bool = True
    max_autonomous_retries: int = 3
    autonomous_timeout: int = 300

class AutonomousIntegrationService:
    """Service for integrating autonomous agents with existing Medoli AI system"""
    
    def __init__(self):
        # Initialize autonomous agents
        self.orchestrator = MasterAgentOrchestrator()
        self.documentation_agent = AutonomousClinicalDocumentationAgent()
        self.workflow_agent = IntelligentWorkflowOrchestrationAgent()
        self.quality_agent = AutonomousQualityAssuranceAgent()
        self.context_agent = IntelligentPatientContextAgent()
        self.decision_agent = AutonomousClinicalDecisionSupportAgent()
        self.voice_agent = IntelligentVoiceAgent()
        self.compliance_agent = AutonomousComplianceAgent()
        
        # Initialize existing services
        self.clinical_doc_service = ClinicalDocumentationService()
        self.provider_manager = EnhancedProviderManager()
        self.cache_service = EnhancedCacheService()
        
        # Configuration
        self.config = AutonomousIntegrationConfig()
        
        # Integration state
        self.integration_active = True
        self.autonomous_sessions = {}
        
    async def integrate_autonomous_documentation(
        self,
        request: DocumentRequest,
        provider_id: str,
        provider_role: AdvancedUserRole,
        enable_autonomous: bool = True
    ) -> Dict[str, Any]:
        """Integrate autonomous documentation with existing clinical documentation service"""
        
        if not enable_autonomous or not self.config.enable_autonomous_mode:
            # Fall back to existing service
            return await self.clinical_doc_service.generate_document(request, provider_id, provider_role)
        
        try:
            logger.info(f"Starting autonomous documentation integration for patient {request.patient_context.patient_id}")
            
            # Step 1: Convert existing request to autonomous format
            autonomous_request = await self._convert_to_autonomous_request(request, provider_id)
            
            # Step 2: Execute autonomous workflow
            autonomous_result = await self.orchestrator.orchestrate_autonomous_workflow(
                patient_id=request.patient_context.patient_id,
                provider_id=provider_id,
                encounter_type=self._map_document_type_to_encounter(request.document_type),
                specialty=self._map_template_to_specialty(request.template),
                urgency=self._map_priority_to_urgency(request.priority),
                voice_input=request.voice_input,
                triggers=self._generate_triggers(request)
            )
            
            # Step 3: Process autonomous result
            if autonomous_result.success and autonomous_result.data.get("autonomous_approved"):
                # Autonomous approval - return autonomous result
                return await self._format_autonomous_result(autonomous_result, request)
            else:
                # Escalation or fallback - use existing service
                logger.info("Autonomous workflow escalated, falling back to existing service")
                return await self.clinical_doc_service.generate_document(request, provider_id, provider_role)
                
        except Exception as e:
            logger.error(f"Autonomous integration failed: {str(e)}")
            # Fall back to existing service
            return await self.clinical_doc_service.generate_document(request, provider_id, provider_role)
    
    async def integrate_autonomous_voice_processing(
        self,
        voice_input: str,
        document_type: DocumentType,
        patient_context: PatientContext,
        provider_id: str
    ) -> Dict[str, Any]:
        """Integrate autonomous voice processing with existing voice processing"""
        
        try:
            # Use autonomous voice agent
            voice_result = await self.voice_agent.execute({
                "voice_input": voice_input,
                "context": {
                    "document_type": document_type.value,
                    "specialty": "general",
                    "patient_context": self._patient_context_to_dict(patient_context)
                }
            })
            
            if voice_result.success:
                # Extract clinical components from autonomous processing
                clinical_components = voice_result.data["clinical_components"]
                
                # Convert to existing format
                clinical_findings = ClinicalFindings(
                    subjective=clinical_components.get("subjective", ""),
                    objective=clinical_components.get("objective", ""),
                    assessment=clinical_components.get("assessment", ""),
                    plan=clinical_components.get("plan", "")
                )
                
                return {
                    "success": True,
                    "transcription": voice_result.data["enhanced_transcription"],
                    "clinical_findings": clinical_findings,
                    "quality_score": voice_result.data["quality_score"],
                    "autonomous_processed": True
                }
            else:
                # Fall back to existing voice processing
                return await self.clinical_doc_service.voice_to_documentation(
                    voice_input, document_type, patient_context, provider_id
                )
                
        except Exception as e:
            logger.error(f"Autonomous voice processing failed: {str(e)}")
            # Fall back to existing service
            return await self.clinical_doc_service.voice_to_documentation(
                voice_input, document_type, patient_context, provider_id
            )
    
    async def integrate_autonomous_quality_assurance(
        self,
        document: str,
        document_type: DocumentType,
        specialty: str = "general"
    ) -> Dict[str, Any]:
        """Integrate autonomous quality assurance with existing validation"""
        
        try:
            # Use autonomous quality agent
            quality_result = await self.quality_agent.execute({
                "document": document,
                "document_type": document_type.value,
                "specialty": specialty
            })
            
            if quality_result.success:
                return {
                    "success": True,
                    "quality_score": quality_result.data["quality_score"],
                    "enhanced_document": quality_result.data["enhanced_document"],
                    "improvements_applied": quality_result.data["improvements_applied"],
                    "autonomous_enhanced": quality_result.data["autonomous_enhancement"],
                    "validation_details": {
                        "content_analysis": quality_result.data["content_analysis"],
                        "completeness_check": quality_result.data["completeness_check"],
                        "accuracy_check": quality_result.data["accuracy_check"],
                        "compliance_check": quality_result.data["compliance_check"]
                    }
                }
            else:
                # Fall back to existing validation
                return await self.clinical_doc_service._validate_document(document, document_type)
                
        except Exception as e:
            logger.error(f"Autonomous quality assurance failed: {str(e)}")
            # Fall back to existing validation
            return await self.clinical_doc_service._validate_document(document, document_type)
    
    async def integrate_autonomous_workflow(
        self,
        workflow_type: str,
        patient_id: str,
        provider_id: str,
        triggers: List[str] = None
    ) -> Dict[str, Any]:
        """Integrate autonomous workflow orchestration"""
        
        try:
            # Use autonomous workflow agent
            workflow_result = await self.workflow_agent.execute({
                "workflow_type": workflow_type,
                "patient_id": patient_id,
                "provider_id": provider_id,
                "triggers": triggers or []
            })
            
            return {
                "success": workflow_result.success,
                "workflow_completed": workflow_result.data.get("workflow_completed", False),
                "steps_executed": workflow_result.data.get("steps_executed", 0),
                "escalations": workflow_result.data.get("escalations", []),
                "autonomous_orchestrated": True
            }
            
        except Exception as e:
            logger.error(f"Autonomous workflow integration failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "autonomous_orchestrated": False
            }
    
    async def get_autonomous_system_status(self) -> Dict[str, Any]:
        """Get status of autonomous integration system"""
        
        try:
            # Get orchestrator status
            orchestrator_status = await self.orchestrator.get_system_status()
            
            # Get performance metrics
            performance_metrics = await self.orchestrator.get_performance_metrics()
            
            # Get agent status
            agent_status = await self.orchestrator.get_agent_status()
            
            return {
                "integration_active": self.integration_active,
                "autonomous_mode_enabled": self.config.enable_autonomous_mode,
                "orchestrator_status": orchestrator_status,
                "performance_metrics": performance_metrics,
                "agent_status": agent_status,
                "active_sessions": len(self.autonomous_sessions),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get autonomous system status: {str(e)}")
            return {
                "integration_active": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def toggle_autonomous_mode(self, enabled: bool) -> Dict[str, Any]:
        """Toggle autonomous mode on/off"""
        
        self.config.enable_autonomous_mode = enabled
        self.integration_active = enabled
        
        logger.info(f"Autonomous mode {'enabled' if enabled else 'disabled'}")
        
        return {
            "success": True,
            "autonomous_mode_enabled": enabled,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def configure_autonomous_integration(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Configure autonomous integration settings"""
        
        try:
            # Update configuration
            for key, value in config.items():
                if hasattr(self.config, key):
                    setattr(self.config, key, value)
            
            logger.info(f"Autonomous integration configured: {config}")
            
            return {
                "success": True,
                "configuration": {
                    "enable_autonomous_mode": self.config.enable_autonomous_mode,
                    "autonomous_confidence_threshold": self.config.autonomous_confidence_threshold,
                    "enable_autonomous_approval": self.config.enable_autonomous_approval,
                    "enable_autonomous_escalation": self.config.enable_autonomous_escalation,
                    "max_autonomous_retries": self.config.max_autonomous_retries,
                    "autonomous_timeout": self.config.autonomous_timeout
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to configure autonomous integration: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    # Helper methods for integration
    async def _convert_to_autonomous_request(
        self,
        request: DocumentRequest,
        provider_id: str
    ) -> Dict[str, Any]:
        """Convert existing DocumentRequest to autonomous format"""
        
        return {
            "patient_id": request.patient_context.patient_id,
            "provider_id": provider_id,
            "encounter_type": self._map_document_type_to_encounter(request.document_type),
            "specialty": self._map_template_to_specialty(request.template),
            "urgency": self._map_priority_to_urgency(request.priority),
            "voice_input": request.voice_input,
            "clinical_findings": self._clinical_findings_to_dict(request.clinical_findings),
            "patient_context": self._patient_context_to_dict(request.patient_context)
        }
    
    async def _format_autonomous_result(
        self,
        autonomous_result: Any,
        original_request: DocumentRequest
    ) -> Dict[str, Any]:
        """Format autonomous result to match existing service format"""
        
        return {
            "success": True,
            "document": autonomous_result.data.get("document", ""),
            "document_type": original_request.document_type.value,
            "template": original_request.template.value,
            "patient_id": original_request.patient_context.patient_id,
            "provider_id": autonomous_result.data.get("provider_id", ""),
            "generation_timestamp": autonomous_result.data.get("completion_timestamp", datetime.utcnow().isoformat()),
            "autonomous_generated": True,
            "quality_score": autonomous_result.data.get("quality_score", 0.0),
            "compliance_status": autonomous_result.data.get("compliance_status", True),
            "autonomous_approved": autonomous_result.data.get("autonomous_approved", False)
        }
    
    def _map_document_type_to_encounter(self, document_type: DocumentType) -> str:
        """Map document type to encounter type"""
        mapping = {
            DocumentType.PROGRESS_NOTE: "routine",
            DocumentType.ADMISSION_NOTE: "admission",
            DocumentType.DISCHARGE_SUMMARY: "discharge",
            DocumentType.EMERGENCY_NOTE: "emergency",
            DocumentType.CONSULTATION_NOTE: "consultation",
            DocumentType.OPERATIVE_NOTE: "procedure",
            DocumentType.NURSING_NOTE: "routine",
            DocumentType.PHARMACY_NOTE: "routine",
            DocumentType.PROCEDURE_NOTE: "procedure",
            DocumentType.TRANSFER_SUMMARY: "transfer"
        }
        return mapping.get(document_type, "routine")
    
    def _map_template_to_specialty(self, template: DocumentTemplate) -> str:
        """Map template to specialty"""
        return template.value
    
    def _map_priority_to_urgency(self, priority: DocumentPriority) -> str:
        """Map priority to urgency"""
        mapping = {
            DocumentPriority.ROUTINE: "routine",
            DocumentPriority.URGENT: "urgent",
            DocumentPriority.STAT: "critical",
            DocumentPriority.DISCHARGE: "routine"
        }
        return mapping.get(priority, "routine")
    
    def _generate_triggers(self, request: DocumentRequest) -> List[str]:
        """Generate triggers for autonomous workflow"""
        triggers = []
        
        if request.document_type == DocumentType.EMERGENCY_NOTE:
            triggers.append("emergency_admission")
        elif request.document_type == DocumentType.ADMISSION_NOTE:
            triggers.append("patient_admission")
        elif request.document_type == DocumentType.DISCHARGE_SUMMARY:
            triggers.append("patient_discharge")
        
        if request.priority == DocumentPriority.STAT:
            triggers.append("critical_priority")
        
        return triggers
    
    def _patient_context_to_dict(self, patient_context: PatientContext) -> Dict[str, Any]:
        """Convert PatientContext to dictionary"""
        return {
            "patient_id": patient_context.patient_id,
            "mrn": patient_context.mrn,
            "name": patient_context.name,
            "age": patient_context.age,
            "gender": patient_context.gender,
            "admission_date": patient_context.admission_date.isoformat() if patient_context.admission_date else None,
            "diagnosis": patient_context.diagnosis,
            "allergies": patient_context.allergies,
            "medications": patient_context.medications,
            "vital_signs": patient_context.vital_signs,
            "chief_complaint": patient_context.chief_complaint
        }
    
    def _clinical_findings_to_dict(self, clinical_findings: ClinicalFindings) -> Dict[str, Any]:
        """Convert ClinicalFindings to dictionary"""
        return {
            "subjective": clinical_findings.subjective,
            "objective": clinical_findings.objective,
            "assessment": clinical_findings.assessment,
            "plan": clinical_findings.plan,
            "physical_exam": clinical_findings.physical_exam,
            "lab_results": clinical_findings.lab_results,
            "imaging_results": clinical_findings.imaging_results,
            "procedures": clinical_findings.procedures
        }
    
    async def _handle_autonomous_escalation(
        self,
        autonomous_result: Any,
        original_request: DocumentRequest,
        provider_id: str,
        provider_role: AdvancedUserRole
    ) -> Dict[str, Any]:
        """Handle autonomous escalation by falling back to existing service"""
        
        logger.info("Handling autonomous escalation - falling back to existing service")
        
        # Use existing service as fallback
        fallback_result = await self.clinical_doc_service.generate_document(
            original_request, provider_id, provider_role
        )
        
        # Add escalation information
        fallback_result["autonomous_escalated"] = True
        fallback_result["escalation_reason"] = autonomous_result.data.get("escalation_reason", "Unknown")
        fallback_result["autonomous_result"] = autonomous_result.data
        
        return fallback_result 