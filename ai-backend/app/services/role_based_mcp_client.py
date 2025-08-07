"""
Role-Based MCP Client
Specialized MCP client with role-specific features and advanced healthcare functionality
"""

from typing import Dict, List, Any, Optional, Set, Union
from enum import Enum
from dataclasses import dataclass
from datetime import datetime, timedelta
import asyncio
import json
import logging
import uuid

from mcp_client import MedoliMCPClient, MCPClientConfig
from app.services.enhanced_rbac_service import (
    EnhancedRBACService, AdvancedUserRole, AdvancedPermission, 
    AccessLevel, UserContext, enhanced_rbac_service
)

logger = logging.getLogger(__name__)

class AnalysisComplexity(Enum):
    """Analysis complexity levels"""
    BASIC = "basic"
    STANDARD = "standard"
    ADVANCED = "advanced"
    COMPREHENSIVE = "comprehensive"
    RESEARCH_GRADE = "research_grade"

class PriorityLevel(Enum):
    """Priority levels for processing"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"
    CRITICAL = "critical"
    EMERGENCY = "emergency"

@dataclass
class RoleBasedRequest:
    """Base class for role-based MCP requests"""
    user_id: str
    user_role: AdvancedUserRole
    request_id: str = None
    priority: PriorityLevel = PriorityLevel.NORMAL
    complexity: AnalysisComplexity = AnalysisComplexity.STANDARD
    context: Dict[str, Any] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if not self.request_id:
            self.request_id = str(uuid.uuid4())
        if not self.timestamp:
            self.timestamp = datetime.utcnow()
        if not self.context:
            self.context = {}

class RoleBasedMCPClient:
    """MCP Client with role-based features and specialized healthcare functionality"""
    
    def __init__(self, config: MCPClientConfig, rbac_service: EnhancedRBACService):
        self.base_client = MedoliMCPClient(config)
        self.rbac_service = rbac_service
        self.role_specific_tools = self._initialize_role_tools()
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        
    def _initialize_role_tools(self) -> Dict[AdvancedUserRole, Dict[str, Any]]:
        """Initialize role-specific tool configurations"""
        return {
            AdvancedUserRole.DOCTOR: {
                "primary_tools": [
                    "comprehensive_diagnosis", "treatment_planning", "prescription_intelligence",
                    "clinical_decision_support", "evidence_based_medicine", "differential_diagnosis"
                ],
                "advanced_features": {
                    "ai_assisted_diagnosis": True,
                    "drug_interaction_checking": True,
                    "clinical_guidelines_integration": True,
                    "specialist_referral_suggestions": True,
                    "prognosis_assessment": True,
                    "treatment_outcome_prediction": True
                },
                "complexity_levels": [
                    AnalysisComplexity.ADVANCED, AnalysisComplexity.COMPREHENSIVE, 
                    AnalysisComplexity.RESEARCH_GRADE
                ],
                "priority_access": True
            },
            AdvancedUserRole.NURSE: {
                "primary_tools": [
                    "nursing_assessment", "care_planning", "medication_administration",
                    "patient_monitoring", "discharge_planning", "patient_education"
                ],
                "advanced_features": {
                    "care_coordination": True,
                    "risk_assessment": True,
                    "family_education": True,
                    "wound_care_management": True,
                    "vital_signs_analysis": True
                },
                "complexity_levels": [AnalysisComplexity.STANDARD, AnalysisComplexity.ADVANCED],
                "priority_access": False
            },
            AdvancedUserRole.PATIENT: {
                "primary_tools": [
                    "symptom_checker", "health_education", "medication_reminders",
                    "appointment_scheduling", "wellness_tracking"
                ],
                "advanced_features": {
                    "personalized_health_insights": True,
                    "family_health_history": True,
                    "lifestyle_recommendations": True,
                    "preventive_care_reminders": True
                },
                "complexity_levels": [AnalysisComplexity.BASIC, AnalysisComplexity.STANDARD],
                "priority_access": False
            },
            AdvancedUserRole.PHARMACIST: {
                "primary_tools": [
                    "drug_interaction_checker", "medication_therapy_management",
                    "dosage_optimization", "therapeutic_alternatives", "cost_analysis"
                ],
                "advanced_features": {
                    "pharmacogenomics": True,
                    "adherence_prediction": True,
                    "adverse_event_monitoring": True,
                    "drug_utilization_review": True
                },
                "complexity_levels": [AnalysisComplexity.STANDARD, AnalysisComplexity.ADVANCED],
                "priority_access": True
            },
            AdvancedUserRole.LAB_TECHNICIAN: {
                "primary_tools": [
                    "lab_result_interpretation", "quality_control", "trend_analysis",
                    "critical_value_detection", "reference_range_validation"
                ],
                "advanced_features": {
                    "automated_result_validation": True,
                    "delta_check_analysis": True,
                    "quality_metrics_tracking": True
                },
                "complexity_levels": [AnalysisComplexity.STANDARD, AnalysisComplexity.ADVANCED],
                "priority_access": False
            },
            AdvancedUserRole.RADIOLOGIST: {
                "primary_tools": [
                    "image_analysis", "radiological_interpretation", "3d_reconstruction",
                    "comparative_studies", "measurement_tools"
                ],
                "advanced_features": {
                    "ai_assisted_detection": True,
                    "quantitative_analysis": True,
                    "multi_modality_fusion": True,
                    "structured_reporting": True
                },
                "complexity_levels": [AnalysisComplexity.ADVANCED, AnalysisComplexity.COMPREHENSIVE],
                "priority_access": True
            },
            AdvancedUserRole.EMERGENCY: {
                "primary_tools": [
                    "emergency_triage", "rapid_diagnosis", "critical_care_protocols",
                    "emergency_medication_protocols", "trauma_assessment"
                ],
                "advanced_features": {
                    "real_time_monitoring": True,
                    "emergency_contact_system": True,
                    "resource_mobilization": True,
                    "break_glass_access": True
                },
                "complexity_levels": [
                    AnalysisComplexity.BASIC, AnalysisComplexity.STANDARD,
                    AnalysisComplexity.ADVANCED, AnalysisComplexity.COMPREHENSIVE
                ],
                "priority_access": True,
                "bypass_restrictions": True
            }
        }
    
    async def connect(self) -> bool:
        """Connect to MCP server with enhanced features"""
        try:
            success = await self.base_client.connect()
            if success:
                logger.info("Role-based MCP client connected successfully")
            return success
        except Exception as e:
            logger.error(f"Failed to connect role-based MCP client: {e}")
            return False
    
    async def execute_role_based_request(
        self, 
        request: RoleBasedRequest, 
        tool_name: str,
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute MCP request with role-based enhancements"""
        try:
            # Validate user permissions
            if not self._validate_tool_access(request.user_role, tool_name):
                return {
                    "success": False,
                    "error": f"Access denied: {tool_name} not available for role {request.user_role.value}",
                    "error_code": "ACCESS_DENIED"
                }
            
            # Enhance parameters with role-specific context
            enhanced_parameters = await self._enhance_parameters_for_role(
                parameters, request.user_role, request
            )
            
            # Execute base MCP call
            result = await self.base_client.call_tool(tool_name, enhanced_parameters)
            
            # Apply role-specific post-processing
            enhanced_result = await self._apply_role_specific_processing(
                result, request.user_role, request
            )
            
            # Log the operation
            await self._log_role_based_operation(request, tool_name, enhanced_result)
            
            return enhanced_result
            
        except Exception as e:
            logger.error(f"Role-based request failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "error_code": "EXECUTION_ERROR"
            }
    
    async def doctor_comprehensive_analysis(
        self, 
        request: RoleBasedRequest,
        patient_data: Dict[str, Any],
        clinical_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Comprehensive medical analysis for doctors"""
        if request.user_role != AdvancedUserRole.DOCTOR:
            return {"success": False, "error": "Doctor role required"}
        
        try:
            # Multi-stage analysis pipeline
            stages = [
                ("symptom_analysis", {"symptoms": patient_data.get("symptoms", []), "patient_context": patient_data}),
                ("differential_diagnosis", {"clinical_findings": patient_data, "context": clinical_context}),
                ("treatment_recommendations", {"diagnosis": "placeholder", "patient_factors": patient_data}),
                ("medication_analysis", {"current_medications": patient_data.get("medications", []), "allergies": patient_data.get("allergies", [])}),
                ("risk_stratification", {"patient_data": patient_data, "clinical_context": clinical_context})
            ]
            
            results = {}
            for stage_name, stage_params in stages:
                stage_result = await self.execute_role_based_request(
                    request, f"doctor_{stage_name}", stage_params
                )
                results[stage_name] = stage_result
                
                # Use results from previous stages
                if stage_name == "differential_diagnosis" and "symptom_analysis" in results:
                    stage_params["symptom_analysis"] = results["symptom_analysis"]
            
            # Synthesize comprehensive report
            comprehensive_result = await self._synthesize_doctor_analysis(results, request)
            
            return {
                "success": True,
                "comprehensive_analysis": comprehensive_result,
                "individual_analyses": results,
                "confidence_score": self._calculate_overall_confidence(results),
                "recommendations": comprehensive_result.get("recommendations", []),
                "next_steps": comprehensive_result.get("next_steps", [])
            }
            
        except Exception as e:
            logger.error(f"Doctor comprehensive analysis failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def nurse_care_coordination(
        self,
        request: RoleBasedRequest,
        patient_id: str,
        care_requirements: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Advanced care coordination for nurses"""
        if request.user_role != AdvancedUserRole.NURSE:
            return {"success": False, "error": "Nurse role required"}
        
        try:
            # Care coordination pipeline
            coordination_tasks = [
                ("assessment", {"patient_id": patient_id, "care_requirements": care_requirements}),
                ("care_planning", {"assessment_data": "placeholder", "patient_preferences": care_requirements.get("preferences", {})}),
                ("resource_allocation", {"care_plan": "placeholder", "available_resources": care_requirements.get("resources", {})}),
                ("family_education", {"care_plan": "placeholder", "family_context": care_requirements.get("family", {})}),
                ("discharge_preparation", {"patient_status": care_requirements.get("status", {}), "home_environment": care_requirements.get("home", {})})
            ]
            
            coordination_results = {}
            for task_name, task_params in coordination_tasks:
                task_result = await self.execute_role_based_request(
                    request, f"nurse_{task_name}", task_params
                )
                coordination_results[task_name] = task_result
            
            # Generate coordinated care plan
            coordinated_plan = await self._generate_coordinated_care_plan(
                coordination_results, request
            )
            
            return {
                "success": True,
                "coordinated_care_plan": coordinated_plan,
                "individual_components": coordination_results,
                "timeline": coordinated_plan.get("timeline", []),
                "resource_requirements": coordinated_plan.get("resources", []),
                "monitoring_schedule": coordinated_plan.get("monitoring", [])
            }
            
        except Exception as e:
            logger.error(f"Nurse care coordination failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def pharmacist_medication_optimization(
        self,
        request: RoleBasedRequest,
        patient_medications: List[Dict[str, Any]],
        patient_factors: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Comprehensive medication optimization for pharmacists"""
        if request.user_role != AdvancedUserRole.PHARMACIST:
            return {"success": False, "error": "Pharmacist role required"}
        
        try:
            # Medication optimization pipeline
            optimization_steps = [
                ("interaction_analysis", {"medications": patient_medications, "interaction_level": "comprehensive"}),
                ("dosage_optimization", {"medications": patient_medications, "patient_factors": patient_factors}),
                ("therapeutic_alternatives", {"current_therapy": patient_medications, "patient_preferences": patient_factors}),
                ("cost_optimization", {"medications": patient_medications, "insurance_info": patient_factors.get("insurance", {})}),
                ("adherence_prediction", {"medications": patient_medications, "patient_profile": patient_factors}),
                ("monitoring_requirements", {"medications": patient_medications, "patient_risk_factors": patient_factors})
            ]
            
            optimization_results = {}
            for step_name, step_params in optimization_steps:
                step_result = await self.execute_role_based_request(
                    request, f"pharmacist_{step_name}", step_params
                )
                optimization_results[step_name] = step_result
            
            # Generate comprehensive medication plan
            medication_plan = await self._generate_medication_optimization_plan(
                optimization_results, request
            )
            
            return {
                "success": True,
                "optimized_medication_plan": medication_plan,
                "optimization_analyses": optimization_results,
                "cost_savings": medication_plan.get("cost_analysis", {}),
                "safety_improvements": medication_plan.get("safety_enhancements", []),
                "monitoring_plan": medication_plan.get("monitoring_schedule", [])
            }
            
        except Exception as e:
            logger.error(f"Pharmacist medication optimization failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def patient_personalized_health_assistant(
        self,
        request: RoleBasedRequest,
        health_query: str,
        patient_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Personalized health assistant for patients"""
        if request.user_role != AdvancedUserRole.PATIENT:
            return {"success": False, "error": "Patient role required"}
        
        try:
            # Patient-focused health assistance pipeline
            assistance_components = [
                ("symptom_assessment", {"query": health_query, "patient_history": patient_context}),
                ("health_education", {"topic": health_query, "patient_level": "consumer", "language": patient_context.get("language", "en")}),
                ("lifestyle_recommendations", {"health_goals": patient_context.get("goals", []), "current_lifestyle": patient_context.get("lifestyle", {})}),
                ("preventive_care", {"age": patient_context.get("age"), "gender": patient_context.get("gender"), "risk_factors": patient_context.get("risks", [])}),
                ("appointment_guidance", {"health_concerns": health_query, "provider_preferences": patient_context.get("preferences", {})})
            ]
            
            assistance_results = {}
            for component_name, component_params in assistance_components:
                component_result = await self.execute_role_based_request(
                    request, f"patient_{component_name}", component_params
                )
                assistance_results[component_name] = component_result
            
            # Generate personalized health guidance
            health_guidance = await self._generate_personalized_health_guidance(
                assistance_results, request
            )
            
            return {
                "success": True,
                "personalized_guidance": health_guidance,
                "educational_content": health_guidance.get("education", []),
                "action_items": health_guidance.get("actions", []),
                "when_to_seek_care": health_guidance.get("care_guidance", []),
                "follow_up_timeline": health_guidance.get("follow_up", [])
            }
            
        except Exception as e:
            logger.error(f"Patient health assistant failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def emergency_rapid_assessment(
        self,
        request: RoleBasedRequest,
        emergency_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Rapid emergency assessment with priority processing"""
        if request.user_role != AdvancedUserRole.EMERGENCY:
            return {"success": False, "error": "Emergency role required"}
        
        try:
            # Emergency assessment pipeline (parallel processing for speed)
            emergency_tasks = [
                asyncio.create_task(self.execute_role_based_request(
                    request, "emergency_triage", {"patient_data": emergency_data, "priority": "immediate"}
                )),
                asyncio.create_task(self.execute_role_based_request(
                    request, "rapid_diagnosis", {"symptoms": emergency_data.get("symptoms", []), "vital_signs": emergency_data.get("vitals", {})}
                )),
                asyncio.create_task(self.execute_role_based_request(
                    request, "emergency_protocols", {"condition": emergency_data.get("condition", "unknown"), "severity": emergency_data.get("severity", "unknown")}
                )),
                asyncio.create_task(self.execute_role_based_request(
                    request, "resource_mobilization", {"emergency_level": emergency_data.get("level", "standard"), "location": emergency_data.get("location", {})}
                ))
            ]
            
            # Wait for all tasks with timeout
            emergency_results = await asyncio.wait_for(
                asyncio.gather(*emergency_tasks, return_exceptions=True),
                timeout=30.0  # 30 second timeout for emergency processing
            )
            
            # Process results
            triage_result, diagnosis_result, protocol_result, resource_result = emergency_results
            
            # Generate emergency response plan
            response_plan = await self._generate_emergency_response_plan({
                "triage": triage_result,
                "diagnosis": diagnosis_result,
                "protocols": protocol_result,
                "resources": resource_result
            }, request)
            
            return {
                "success": True,
                "emergency_response": response_plan,
                "triage_level": response_plan.get("triage_level", "unknown"),
                "immediate_actions": response_plan.get("immediate_actions", []),
                "resource_requirements": response_plan.get("resources", []),
                "escalation_plan": response_plan.get("escalation", {}),
                "processing_time_ms": (datetime.utcnow() - request.timestamp).total_seconds() * 1000
            }
            
        except asyncio.TimeoutError:
            logger.error("Emergency assessment timed out")
            return {
                "success": False,
                "error": "Emergency assessment timed out",
                "fallback_actions": ["Contact emergency services", "Follow standard protocols"]
            }
        except Exception as e:
            logger.error(f"Emergency assessment failed: {e}")
            return {"success": False, "error": str(e)}
    
    def _validate_tool_access(self, role: AdvancedUserRole, tool_name: str) -> bool:
        """Validate if role has access to specific tool"""
        role_tools = self.role_specific_tools.get(role, {})
        primary_tools = role_tools.get("primary_tools", [])
        
        # Check if tool is in primary tools or if tool name contains role-specific prefix
        return (tool_name in primary_tools or 
                any(tool in tool_name for tool in primary_tools) or
                tool_name.startswith(role.value))
    
    async def _enhance_parameters_for_role(
        self, 
        parameters: Dict[str, Any], 
        role: AdvancedUserRole, 
        request: RoleBasedRequest
    ) -> Dict[str, Any]:
        """Enhance parameters with role-specific context"""
        enhanced = parameters.copy()
        
        # Add role context
        enhanced["role_context"] = {
            "user_role": role.value,
            "request_id": request.request_id,
            "priority": request.priority.value,
            "complexity": request.complexity.value,
            "timestamp": request.timestamp.isoformat()
        }
        
        # Add role-specific enhancements
        role_config = self.role_specific_tools.get(role, {})
        enhanced["role_features"] = role_config.get("advanced_features", {})
        
        return enhanced
    
    async def _apply_role_specific_processing(
        self, 
        result: Dict[str, Any], 
        role: AdvancedUserRole, 
        request: RoleBasedRequest
    ) -> Dict[str, Any]:
        """Apply role-specific post-processing to results"""
        if not result.get("success", False):
            return result
        
        enhanced_result = result.copy()
        
        # Role-specific result enhancements
        if role == AdvancedUserRole.PATIENT:
            # Simplify medical terminology for patients
            enhanced_result = await self._simplify_for_patient(enhanced_result)
        elif role == AdvancedUserRole.DOCTOR:
            # Add clinical context and evidence
            enhanced_result = await self._enhance_for_doctor(enhanced_result)
        elif role == AdvancedUserRole.NURSE:
            # Add care coordination context
            enhanced_result = await self._enhance_for_nurse(enhanced_result)
        
        return enhanced_result
    
    async def _log_role_based_operation(
        self, 
        request: RoleBasedRequest, 
        tool_name: str, 
        result: Dict[str, Any]
    ):
        """Log role-based operation for audit and analytics"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "request_id": request.request_id,
            "user_id": request.user_id,
            "user_role": request.user_role.value,
            "tool_name": tool_name,
            "priority": request.priority.value,
            "complexity": request.complexity.value,
            "success": result.get("success", False),
            "processing_time_ms": (datetime.utcnow() - request.timestamp).total_seconds() * 1000
        }
        
        logger.info("Role-based MCP operation", **log_entry)
    
    # Placeholder methods for role-specific processing
    async def _simplify_for_patient(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Simplify medical terminology for patients"""
        return result
    
    async def _enhance_for_doctor(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Add clinical context for doctors"""
        return result
    
    async def _enhance_for_nurse(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Add care coordination context for nurses"""
        return result
    
    async def _synthesize_doctor_analysis(self, results: Dict[str, Any], request: RoleBasedRequest) -> Dict[str, Any]:
        """Synthesize comprehensive doctor analysis"""
        return {"synthesized": "analysis"}
    
    async def _generate_coordinated_care_plan(self, results: Dict[str, Any], request: RoleBasedRequest) -> Dict[str, Any]:
        """Generate coordinated care plan for nurses"""
        return {"coordinated": "plan"}
    
    async def _generate_medication_optimization_plan(self, results: Dict[str, Any], request: RoleBasedRequest) -> Dict[str, Any]:
        """Generate medication optimization plan for pharmacists"""
        return {"optimization": "plan"}
    
    async def _generate_personalized_health_guidance(self, results: Dict[str, Any], request: RoleBasedRequest) -> Dict[str, Any]:
        """Generate personalized health guidance for patients"""
        return {"personalized": "guidance"}
    
    async def _generate_emergency_response_plan(self, results: Dict[str, Any], request: RoleBasedRequest) -> Dict[str, Any]:
        """Generate emergency response plan"""
        return {"emergency": "response"}
    
    def _calculate_overall_confidence(self, results: Dict[str, Any]) -> float:
        """Calculate overall confidence score from multiple analyses"""
        return 0.85  # Placeholder

# Global role-based MCP client instance
_role_based_mcp_client: Optional[RoleBasedMCPClient] = None

async def get_role_based_mcp_client() -> RoleBasedMCPClient:
    """Get or create the global role-based MCP client instance"""
    global _role_based_mcp_client
    
    if _role_based_mcp_client is None:
        config = MCPClientConfig()
        _role_based_mcp_client = RoleBasedMCPClient(config, enhanced_rbac_service)
        await _role_based_mcp_client.connect()
        
    return _role_based_mcp_client 