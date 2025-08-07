"""
Autonomous Agents Usage Example
Comprehensive example of how to use all autonomous agents in the Medoli AI system
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Any

from .master_orchestrator import MasterAgentOrchestrator
from .clinical_documentation_agent import AutonomousClinicalDocumentationAgent
from .workflow_orchestration_agent import IntelligentWorkflowOrchestrationAgent
from .quality_assurance_agent import AutonomousQualityAssuranceAgent
from .patient_context_agent import IntelligentPatientContextAgent
from .clinical_decision_agent import AutonomousClinicalDecisionSupportAgent
from .voice_processing_agent import IntelligentVoiceAgent
from .compliance_agent import AutonomousComplianceAgent

logger = logging.getLogger(__name__)

class AutonomousAgentsExample:
    """Example usage of all autonomous agents"""
    
    def __init__(self):
        # Initialize the master orchestrator
        self.orchestrator = MasterAgentOrchestrator()
        
        # Initialize individual agents for direct use
        self.documentation_agent = AutonomousClinicalDocumentationAgent()
        self.workflow_agent = IntelligentWorkflowOrchestrationAgent()
        self.quality_agent = AutonomousQualityAssuranceAgent()
        self.context_agent = IntelligentPatientContextAgent()
        self.decision_agent = AutonomousClinicalDecisionSupportAgent()
        self.voice_agent = IntelligentVoiceAgent()
        self.compliance_agent = AutonomousComplianceAgent()
    
    async def example_complete_autonomous_workflow(self):
        """Example of complete autonomous workflow orchestration"""
        print("=== Complete Autonomous Workflow Example ===")
        
        # Example patient data
        patient_id = "12345"
        provider_id = "DR_SMITH"
        encounter_type = "emergency"
        voice_input = "Patient reports chest pain for 2 hours, EKG shows ST elevation"
        
        try:
            # Use master orchestrator for complete autonomous workflow
            result = await self.orchestrator.orchestrate_autonomous_workflow(
                patient_id=patient_id,
                provider_id=provider_id,
                encounter_type=encounter_type,
                specialty="cardiology",
                urgency="critical",
                voice_input=voice_input,
                triggers=["emergency_admission", "cardiac_symptoms"]
            )
            
            print(f"Orchestration Result: {result.success}")
            print(f"Status: {result.data.get('workflow_completed', False)}")
            print(f"Document Generated: {'Yes' if result.data.get('document') else 'No'}")
            print(f"Autonomous Approval: {result.data.get('autonomous_approved', False)}")
            
            if result.data.get('document'):
                print(f"Document Preview: {result.data['document'][:200]}...")
            
            return result
            
        except Exception as e:
            logger.error(f"Autonomous workflow failed: {e}")
            return None
    
    async def example_individual_agent_usage(self):
        """Example of using individual agents directly"""
        print("\n=== Individual Agent Usage Examples ===")
        
        # Example 1: Patient Context Agent
        print("\n1. Patient Context Agent Example:")
        context_result = await self.context_agent.execute({
            "patient_id": "12345",
            "encounter_type": "emergency"
        })
        print(f"Context gathered: {context_result.success}")
        print(f"Risk assessment: {context_result.data.get('risk_assessment', {}).get('high_risk', False)}")
        
        # Example 2: Voice Processing Agent
        print("\n2. Voice Processing Agent Example:")
        voice_result = await self.voice_agent.execute({
            "voice_input": "Patient has chest pain and shortness of breath",
            "context": {"specialty": "cardiology"}
        })
        print(f"Voice processed: {voice_result.success}")
        print(f"Clinical components extracted: {len(voice_result.data.get('clinical_components', {}))}")
        
        # Example 3: Clinical Decision Support Agent
        print("\n3. Clinical Decision Support Agent Example:")
        decision_result = await self.decision_agent.execute({
            "patient_context": context_result.data.get("patient_context", {}),
            "clinical_findings": voice_result.data.get("clinical_components", {}),
            "specialty": "cardiology"
        })
        print(f"Decision support: {decision_result.success}")
        print(f"Primary diagnosis: {decision_result.data.get('differential_diagnosis', {}).get('primary_diagnosis', 'N/A')}")
        
        # Example 4: Documentation Agent
        print("\n4. Clinical Documentation Agent Example:")
        doc_result = await self.documentation_agent.execute({
            "patient_id": "12345",
            "provider_id": "DR_SMITH",
            "encounter_type": "emergency"
        })
        print(f"Documentation generated: {doc_result.success}")
        print(f"Document status: {doc_result.data.get('status', 'N/A')}")
        
        # Example 5: Quality Assurance Agent
        print("\n5. Quality Assurance Agent Example:")
        if doc_result.success and doc_result.data.get('document'):
            quality_result = await self.quality_agent.execute({
                "document": doc_result.data["document"],
                "document_type": "emergency_note",
                "specialty": "cardiology"
            })
            print(f"Quality assurance: {quality_result.success}")
            print(f"Quality score: {quality_result.data.get('quality_score', 0)}")
        
        # Example 6: Compliance Agent
        print("\n6. Compliance Agent Example:")
        if doc_result.success and doc_result.data.get('document'):
            compliance_result = await self.compliance_agent.execute({
                "document": doc_result.data["document"],
                "document_type": "emergency_note",
                "jurisdiction": "California"
            })
            print(f"Compliance verified: {compliance_result.success}")
            print(f"HIPAA compliant: {compliance_result.data.get('hipaa_compliant', False)}")
        
        # Example 7: Workflow Orchestration Agent
        print("\n7. Workflow Orchestration Agent Example:")
        workflow_result = await self.workflow_agent.execute({
            "workflow_type": "emergency",
            "patient_id": "12345",
            "provider_id": "DR_SMITH",
            "triggers": ["emergency_admission"]
        })
        print(f"Workflow orchestrated: {workflow_result.success}")
        print(f"Steps executed: {workflow_result.data.get('steps_executed', 0)}")
    
    async def example_voice_to_documentation_workflow(self):
        """Example of voice-to-documentation workflow"""
        print("\n=== Voice-to-Documentation Workflow Example ===")
        
        voice_input = """
        Patient is a 65-year-old male presenting with chest pain for the past 3 hours. 
        Pain is substernal, radiating to left arm, associated with shortness of breath and diaphoresis. 
        EKG shows ST elevation in leads II, III, aVF. Troponin elevated at 2.5. 
        Assessment: Acute STEMI. Plan: Immediate cardiac catheterization, aspirin, nitroglycerin.
        """
        
        try:
            # Step 1: Process voice input
            voice_result = await self.voice_agent.execute({
                "voice_input": voice_input,
                "context": {"specialty": "cardiology", "document_type": "emergency_note"}
            })
            
            if not voice_result.success:
                print("Voice processing failed")
                return None
            
            print("Voice processing completed successfully")
            print(f"Clinical components: {list(voice_result.data['clinical_components'].keys())}")
            
            # Step 2: Generate documentation
            doc_result = await self.documentation_agent.execute({
                "patient_id": "12345",
                "provider_id": "DR_SMITH",
                "encounter_type": "emergency",
                "context": {
                    "voice_components": voice_result.data["clinical_components"]
                }
            })
            
            if not doc_result.success:
                print("Documentation generation failed")
                return None
            
            print("Documentation generated successfully")
            print(f"Document status: {doc_result.data['status']}")
            
            # Step 3: Quality assurance
            quality_result = await self.quality_agent.execute({
                "document": doc_result.data["document"],
                "document_type": "emergency_note",
                "specialty": "cardiology"
            })
            
            print(f"Quality assurance completed: {quality_result.success}")
            print(f"Quality score: {quality_result.data.get('quality_score', 0)}")
            
            return {
                "voice_processing": voice_result.data,
                "documentation": doc_result.data,
                "quality_assurance": quality_result.data
            }
            
        except Exception as e:
            logger.error(f"Voice-to-documentation workflow failed: {e}")
            return None
    
    async def example_batch_processing(self):
        """Example of batch processing multiple patients"""
        print("\n=== Batch Processing Example ===")
        
        patients = [
            {"patient_id": "12345", "encounter_type": "emergency", "voice_input": "Chest pain, EKG abnormal"},
            {"patient_id": "12346", "encounter_type": "admission", "voice_input": "Shortness of breath, pneumonia suspected"},
            {"patient_id": "12347", "encounter_type": "discharge", "voice_input": "Ready for discharge, medications reconciled"}
        ]
        
        results = []
        
        for patient in patients:
            print(f"\nProcessing patient {patient['patient_id']}...")
            
            result = await self.orchestrator.orchestrate_autonomous_workflow(
                patient_id=patient["patient_id"],
                provider_id="DR_SMITH",
                encounter_type=patient["encounter_type"],
                voice_input=patient["voice_input"]
            )
            
            results.append({
                "patient_id": patient["patient_id"],
                "success": result.success,
                "autonomous_approved": result.data.get("autonomous_approved", False),
                "quality_score": result.data.get("quality_score", 0)
            })
            
            print(f"Result: {'Success' if result.success else 'Failed'}")
        
        # Summary
        successful = sum(1 for r in results if r["success"])
        autonomous_approved = sum(1 for r in results if r["autonomous_approved"])
        avg_quality = sum(r["quality_score"] for r in results) / len(results)
        
        print(f"\nBatch Processing Summary:")
        print(f"Total patients: {len(patients)}")
        print(f"Successful: {successful}")
        print(f"Autonomously approved: {autonomous_approved}")
        print(f"Average quality score: {avg_quality:.2f}")
        
        return results
    
    async def example_monitoring_and_analytics(self):
        """Example of monitoring and analytics"""
        print("\n=== Monitoring and Analytics Example ===")
        
        # Get system status
        system_status = await self.orchestrator.get_system_status()
        print(f"System Status: {system_status['system_health']}")
        print(f"Active Orchestrations: {system_status['active_orchestrations']}")
        print(f"Total Orchestrations: {system_status['total_orchestrations']}")
        
        # Get agent status
        agent_status = await self.orchestrator.get_agent_status()
        print(f"Agent Status: {agent_status['agent_status']}")
        
        # Get performance metrics
        performance_metrics = await self.orchestrator.get_performance_metrics()
        print(f"Performance Metrics:")
        print(f"  Total executions: {performance_metrics['total_executions']}")
        print(f"  Success rate: {performance_metrics['success_rate']:.2%}")
        print(f"  Average processing time: {performance_metrics['average_processing_time']:.2f}s")
        print(f"  Average confidence: {performance_metrics['average_confidence']:.2f}")
    
    async def example_error_handling_and_escalation(self):
        """Example of error handling and escalation"""
        print("\n=== Error Handling and Escalation Example ===")
        
        # Example with invalid input
        try:
            result = await self.orchestrator.orchestrate_autonomous_workflow(
                patient_id="",  # Invalid patient ID
                provider_id="DR_SMITH",
                encounter_type="emergency"
            )
            
            if result.data.get("human_review_required"):
                print("Workflow escalated for human review")
                print(f"Escalation reason: {result.data.get('escalation_reason', 'Unknown')}")
            else:
                print("Workflow completed successfully")
                
        except Exception as e:
            print(f"Error handled: {e}")
    
    async def run_all_examples(self):
        """Run all examples"""
        print("Starting Autonomous Agents Examples...")
        print("=" * 50)
        
        # Run all examples
        await self.example_complete_autonomous_workflow()
        await self.example_individual_agent_usage()
        await self.example_voice_to_documentation_workflow()
        await self.example_batch_processing()
        await self.example_monitoring_and_analytics()
        await self.example_error_handling_and_escalation()
        
        print("\n" + "=" * 50)
        print("All examples completed!")

# Usage function
async def main():
    """Main function to run examples"""
    example = AutonomousAgentsExample()
    await example.run_all_examples()

if __name__ == "__main__":
    # Run the examples
    asyncio.run(main()) 