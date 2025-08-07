"""
Master Agent Orchestrator
Coordinates and orchestrates all autonomous agents in the Medoli AI system
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
import asyncio
from dataclasses import dataclass
from enum import Enum

from .base_agent import BaseAutonomousAgent, AgentPriority, AgentResult, AgentStatus
from .clinical_documentation_agent import AutonomousClinicalDocumentationAgent
from .workflow_orchestration_agent import IntelligentWorkflowOrchestrationAgent
from .quality_assurance_agent import AutonomousQualityAssuranceAgent
from .patient_context_agent import IntelligentPatientContextAgent
from .clinical_decision_agent import AutonomousClinicalDecisionSupportAgent
from .voice_processing_agent import IntelligentVoiceAgent
from .compliance_agent import AutonomousComplianceAgent

logger = logging.getLogger(__name__)

class OrchestrationStatus(Enum):
    """Orchestration status"""
    INITIALIZING = "initializing"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    ESCALATED = "escalated"

@dataclass
class OrchestrationContext:
    """Context for agent orchestration"""
    patient_id: str
    provider_id: str
    encounter_type: str
    workflow_type: str
    specialty: str
    urgency: str
    voice_input: Optional[str] = None
    triggers: List[str] = None

class MasterAgentOrchestrator(BaseAutonomousAgent):
    """Master orchestrator for all autonomous agents"""
    
    def __init__(self):
        super().__init__("MasterAgentOrchestrator", "orchestrator_001")
        
        # Initialize all autonomous agents
        self.documentation_agent = AutonomousClinicalDocumentationAgent()
        self.workflow_agent = IntelligentWorkflowOrchestrationAgent()
        self.quality_agent = AutonomousQualityAssuranceAgent()
        self.context_agent = IntelligentPatientContextAgent()
        self.decision_agent = AutonomousClinicalDecisionSupportAgent()
        self.voice_agent = IntelligentVoiceAgent()
        self.compliance_agent = AutonomousComplianceAgent()
        
        # Orchestration state
        self.active_orchestrations = {}
        self.agent_status = {}
        self.orchestration_history = []
        
    def _initialize_agent(self) -> None:
        """Initialize orchestrator-specific components"""
        self.orchestration_engine = self._initialize_orchestration_engine()
        self.agent_monitor = self._initialize_agent_monitor()
        self.escalation_manager = self._initialize_escalation_manager()
        self.performance_tracker = self._initialize_performance_tracker()
        
    async def _validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input data for orchestrator"""
        required_fields = ["patient_id", "provider_id", "encounter_type"]
        return all(field in input_data for field in required_fields)
    
    async def _process_data(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input data and orchestrate autonomous workflow"""
        await self._log_agent_activity("starting_autonomous_orchestration", input_data)
        
        orchestration_id = f"orch_{input_data['patient_id']}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        
        try:
            # Step 1: Patient Context Agent gathers comprehensive context
            context_result = await self._execute_agent(
                self.context_agent,
                {
                    "patient_id": input_data["patient_id"],
                    "encounter_type": input_data["encounter_type"]
                },
                "context_gathering"
            )
            
            if not context_result.success:
                await self._escalate(f"Context gathering failed: {context_result.escalation_reason}")
                return self._create_orchestration_result(False, "Context gathering failed", orchestration_id)
            
            patient_context = context_result.data["patient_context"]
            
            # Step 2: Voice Processing Agent processes voice input if provided
            voice_components = None
            if input_data.get("voice_input"):
                voice_result = await self._execute_agent(
                    self.voice_agent,
                    {
                        "voice_input": input_data["voice_input"],
                        "context": {"patient_context": patient_context}
                    },
                    "voice_processing"
                )
                
                if voice_result.success:
                    voice_components = voice_result.data
                else:
                    logger.warning(f"Voice processing failed: {voice_result.escalation_reason}")
            
            # Step 3: Clinical Decision Support Agent provides guidance
            decision_result = await self._execute_agent(
                self.decision_agent,
                {
                    "patient_context": patient_context,
                    "clinical_findings": voice_components["clinical_components"] if voice_components else None,
                    "specialty": input_data.get("specialty", "general")
                },
                "clinical_decision_support"
            )
            
            if not decision_result.success:
                logger.warning(f"Clinical decision support failed: {decision_result.escalation_reason}")
            
            # Step 4: Workflow Orchestration Agent determines and executes workflow
            workflow_type = self._determine_workflow_type(input_data["encounter_type"])
            workflow_result = await self._execute_agent(
                self.workflow_agent,
                {
                    "workflow_type": workflow_type,
                    "patient_id": input_data["patient_id"],
                    "provider_id": input_data["provider_id"],
                    "triggers": input_data.get("triggers", [])
                },
                "workflow_orchestration"
            )
            
            if not workflow_result.success:
                await self._escalate(f"Workflow orchestration failed: {workflow_result.escalation_reason}")
                return self._create_orchestration_result(False, "Workflow orchestration failed", orchestration_id)
            
            # Step 5: Documentation Agent generates documents
            documentation_result = await self._execute_agent(
                self.documentation_agent,
                {
                    "patient_id": input_data["patient_id"],
                    "provider_id": input_data["provider_id"],
                    "encounter_type": input_data["encounter_type"],
                    "context": {
                        "patient_context": patient_context,
                        "decision_support": decision_result.data if decision_result.success else None,
                        "workflow": workflow_result.data,
                        "voice_components": voice_components
                    }
                },
                "documentation_generation"
            )
            
            if not documentation_result.success:
                await self._escalate(f"Documentation generation failed: {documentation_result.escalation_reason}")
                return self._create_orchestration_result(False, "Documentation generation failed", orchestration_id)
            
            # Step 6: Quality Assurance Agent validates quality
            quality_result = await self._execute_agent(
                self.quality_agent,
                {
                    "document": documentation_result.data["document"],
                    "document_type": documentation_result.data["document_type"],
                    "specialty": input_data.get("specialty", "general")
                },
                "quality_assurance"
            )
            
            if not quality_result.success:
                logger.warning(f"Quality assurance failed: {quality_result.escalation_reason}")
            
            # Step 7: Compliance Agent ensures compliance
            compliance_result = await self._execute_agent(
                self.compliance_agent,
                {
                    "document": quality_result.data["enhanced_document"] if quality_result.success else documentation_result.data["document"],
                    "document_type": documentation_result.data["document_type"],
                    "jurisdiction": "default"
                },
                "compliance_verification"
            )
            
            if not compliance_result.success:
                logger.warning(f"Compliance verification failed: {compliance_result.escalation_reason}")
            
            # Step 8: Autonomous approval or escalation decision
            final_document = quality_result.data["enhanced_document"] if quality_result.success else documentation_result.data["document"]
            quality_score = quality_result.data["quality_score"] if quality_result.success else 0.5
            compliance_status = compliance_result.data["compliant"] if compliance_result.success else False
            
            if (quality_score > 0.8 and 
                compliance_status and 
                documentation_result.data["status"] == "autonomously_approved"):
                
                approval_result = await self._autonomous_final_approval(final_document)
                
                return self._create_orchestration_result(
                    True,
                    "Autonomous workflow completed successfully",
                    orchestration_id,
                    {
                        "workflow_completed": True,
                        "document": final_document,
                        "quality_score": quality_score,
                        "compliance_status": compliance_status,
                        "autonomous_approved": True,
                        "approval_timestamp": datetime.utcnow().isoformat(),
                        "all_agents_autonomous": True,
                        "orchestration_summary": {
                            "context_gathering": context_result.success,
                            "voice_processing": voice_result.success if voice_result else False,
                            "decision_support": decision_result.success,
                            "workflow_orchestration": workflow_result.success,
                            "documentation_generation": documentation_result.success,
                            "quality_assurance": quality_result.success,
                            "compliance_verification": compliance_result.success
                        }
                    }
                )
            else:
                escalation_result = await self._autonomous_escalation_decision(
                    final_document, quality_score, compliance_status
                )
                
                await self._escalate(f"Quality score {quality_score} below threshold or compliance issues")
                
                return self._create_orchestration_result(
                    False,
                    "Workflow escalated for human review",
                    orchestration_id,
                    {
                        "workflow_completed": False,
                        "document": final_document,
                        "quality_score": quality_score,
                        "compliance_status": compliance_status,
                        "autonomous_approved": False,
                        "escalation_reason": escalation_result["reason"],
                        "human_review_required": True
                    }
                )
                
        except Exception as e:
            logger.error(f"Orchestration failed: {str(e)}")
            await self._escalate(f"Orchestration failed: {str(e)}")
            return self._create_orchestration_result(False, f"Orchestration failed: {str(e)}", orchestration_id)
    
    async def _validate_output(self, output_data: Dict[str, Any]) -> bool:
        """Validate output data from orchestrator"""
        required_fields = ["orchestration_id", "success", "message"]
        return all(field in output_data for field in required_fields)
    
    async def _execute_agent(
        self,
        agent: BaseAutonomousAgent,
        input_data: Dict[str, Any],
        step_name: str
    ) -> AgentResult:
        """Execute an individual agent with monitoring"""
        await self._log_agent_activity(f"executing_agent_{step_name}", {"agent": agent.agent_name})
        
        try:
            # Update agent status
            self.agent_status[agent.agent_id] = AgentStatus.PROCESSING
            
            # Execute agent
            result = await agent.execute(input_data, AgentPriority.NORMAL)
            
            # Update agent status
            self.agent_status[agent.agent_id] = result.status
            
            # Track performance
            self._track_agent_performance(agent.agent_id, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Agent {agent.agent_name} execution failed: {str(e)}")
            self.agent_status[agent.agent_id] = AgentStatus.FAILED
            
            return AgentResult(
                success=False,
                data={"error": str(e)},
                status=AgentStatus.FAILED,
                timestamp=datetime.utcnow(),
                processing_time=0.0,
                confidence_score=0.0,
                requires_escalation=True,
                escalation_reason=f"Agent execution failed: {str(e)}"
            )
    
    def _determine_workflow_type(self, encounter_type: str) -> str:
        """Determine workflow type based on encounter type"""
        workflow_mapping = {
            "emergency": "emergency",
            "admission": "admission",
            "discharge": "discharge",
            "consultation": "consultation",
            "procedure": "procedure",
            "routine": "admission"
        }
        
        return workflow_mapping.get(encounter_type, "admission")
    
    async def _autonomous_final_approval(self, document: str) -> Dict[str, Any]:
        """Autonomously approve final document"""
        await self._log_agent_activity("autonomous_final_approval")
        
        return {
            "approved": True,
            "approval_timestamp": datetime.utcnow().isoformat(),
            "approval_method": "autonomous_orchestrator",
            "approval_confidence": 0.95
        }
    
    async def _autonomous_escalation_decision(
        self,
        document: str,
        quality_score: float,
        compliance_status: bool
    ) -> Dict[str, Any]:
        """Autonomously decide on escalation"""
        await self._log_agent_activity("autonomous_escalation_decision")
        
        reasons = []
        if quality_score <= 0.8:
            reasons.append(f"Quality score {quality_score} below threshold")
        if not compliance_status:
            reasons.append("Compliance issues detected")
        
        return {
            "escalated": True,
            "escalation_timestamp": datetime.utcnow().isoformat(),
            "reason": "; ".join(reasons)
        }
    
    def _create_orchestration_result(
        self,
        success: bool,
        message: str,
        orchestration_id: str,
        data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Create standardized orchestration result"""
        result = {
            "orchestration_id": orchestration_id,
            "success": success,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
            "processing_time": self.processing_time,
            "agent_status": self.agent_status.copy(),
            "orchestration_status": OrchestrationStatus.COMPLETED if success else OrchestrationStatus.ESCALATED
        }
        
        if data:
            result.update(data)
        
        # Store in history
        self.orchestration_history.append(result)
        
        return result
    
    def _track_agent_performance(self, agent_id: str, result: AgentResult) -> None:
        """Track agent performance metrics"""
        performance_data = {
            "agent_id": agent_id,
            "success": result.success,
            "processing_time": result.processing_time,
            "confidence_score": result.confidence_score,
            "timestamp": result.timestamp.isoformat()
        }
        
        # Store performance data (in practice, this would go to a database)
        if not hasattr(self, 'performance_data'):
            self.performance_data = []
        
        self.performance_data.append(performance_data)
    
    # Orchestration management methods
    async def get_orchestration_status(self, orchestration_id: str) -> Dict[str, Any]:
        """Get status of a specific orchestration"""
        for history_item in self.orchestration_history:
            if history_item["orchestration_id"] == orchestration_id:
                return history_item
        
        return {"error": "Orchestration not found"}
    
    async def get_agent_status(self) -> Dict[str, Any]:
        """Get status of all agents"""
        return {
            "agent_status": self.agent_status,
            "active_orchestrations": len(self.active_orchestrations),
            "total_orchestrations": len(self.orchestration_history)
        }
    
    async def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for all agents"""
        if not hasattr(self, 'performance_data'):
            return {"performance_data": []}
        
        # Calculate aggregate metrics
        total_executions = len(self.performance_data)
        successful_executions = len([p for p in self.performance_data if p["success"]])
        avg_processing_time = sum(p["processing_time"] for p in self.performance_data) / total_executions if total_executions > 0 else 0
        avg_confidence = sum(p["confidence_score"] for p in self.performance_data) / total_executions if total_executions > 0 else 0
        
        return {
            "total_executions": total_executions,
            "successful_executions": successful_executions,
            "success_rate": successful_executions / total_executions if total_executions > 0 else 0,
            "average_processing_time": avg_processing_time,
            "average_confidence": avg_confidence,
            "performance_data": self.performance_data
        }
    
    # Initialization methods
    def _initialize_orchestration_engine(self) -> Dict[str, Any]:
        """Initialize orchestration engine"""
        return {
            "orchestration_protocols": {},
            "agent_coordination": "coordination_v1",
            "workflow_management": "workflow_v1"
        }
    
    def _initialize_agent_monitor(self) -> Dict[str, Any]:
        """Initialize agent monitoring system"""
        return {
            "monitoring_interval": 30,
            "health_checks": {},
            "alert_thresholds": {}
        }
    
    def _initialize_escalation_manager(self) -> Dict[str, Any]:
        """Initialize escalation management system"""
        return {
            "escalation_rules": {},
            "notification_channels": ["email", "sms", "slack"],
            "escalation_timeout": 300
        }
    
    def _initialize_performance_tracker(self) -> Dict[str, Any]:
        """Initialize performance tracking system"""
        return {
            "metrics_collection": "metrics_v1",
            "performance_analysis": "analysis_v1",
            "optimization_engine": "optimization_v1"
        }
    
    # Public interface methods
    async def orchestrate_autonomous_workflow(
        self,
        patient_id: str,
        provider_id: str,
        encounter_type: str,
        specialty: str = "general",
        urgency: str = "routine",
        voice_input: Optional[str] = None,
        triggers: List[str] = None
    ) -> Dict[str, Any]:
        """Public interface for autonomous workflow orchestration"""
        
        input_data = {
            "patient_id": patient_id,
            "provider_id": provider_id,
            "encounter_type": encounter_type,
            "specialty": specialty,
            "urgency": urgency,
            "voice_input": voice_input,
            "triggers": triggers or []
        }
        
        return await self.execute(input_data, AgentPriority.HIGH)
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status"""
        return {
            "orchestrator_status": self.status.value,
            "agent_status": self.agent_status,
            "active_orchestrations": len(self.active_orchestrations),
            "total_orchestrations": len(self.orchestration_history),
            "system_health": "healthy" if self.status != AgentStatus.FAILED else "degraded"
        } 