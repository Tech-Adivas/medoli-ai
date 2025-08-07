#!/usr/bin/env python3
"""
Demo Script: Role-Based MCP Features
Demonstrates the advanced role-based MCP capabilities for different healthcare professionals
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, Any, List

# Import role-based MCP components
from app.services.enhanced_rbac_service import (
    enhanced_rbac_service, AdvancedUserRole, AdvancedPermission, 
    UserContext
)
from app.services.role_based_mcp_client import (
    get_role_based_mcp_client, RoleBasedRequest, 
    AnalysisComplexity, PriorityLevel
)
from app.config.role_based_config import role_based_config

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RoleBasedMCPDemo:
    """Demonstration of role-based MCP features"""
    
    def __init__(self):
        self.demo_users = self._setup_demo_users()
        
    def _setup_demo_users(self) -> Dict[str, Dict[str, Any]]:
        """Setup demonstration users for different roles"""
        return {
            "doctor_001": {
                "role": AdvancedUserRole.DOCTOR,
                "name": "Dr. Sarah Johnson",
                "specialty": "cardiology",
                "department": "internal_medicine",
                "context": UserContext(
                    user_id="doctor_001",
                    roles={AdvancedUserRole.DOCTOR},
                    specialty="cardiology",
                    department="internal_medicine"
                )
            },
            "nurse_001": {
                "role": AdvancedUserRole.NURSE,
                "name": "Nurse Patricia Williams",
                "specialty": "critical_care",
                "department": "icu",
                "context": UserContext(
                    user_id="nurse_001",
                    roles={AdvancedUserRole.NURSE},
                    specialty="critical_care",
                    department="icu",
                    shift="day"
                )
            },
            "pharmacist_001": {
                "role": AdvancedUserRole.PHARMACIST,
                "name": "PharmD Michael Chen",
                "specialty": "clinical_pharmacy",
                "department": "pharmacy",
                "context": UserContext(
                    user_id="pharmacist_001",
                    roles={AdvancedUserRole.PHARMACIST},
                    specialty="clinical_pharmacy",
                    department="pharmacy"
                )
            },
            "patient_001": {
                "role": AdvancedUserRole.PATIENT,
                "name": "John Anderson",
                "age": 65,
                "context": UserContext(
                    user_id="patient_001",
                    roles={AdvancedUserRole.PATIENT}
                )
            },
            "emergency_001": {
                "role": AdvancedUserRole.EMERGENCY,
                "name": "EMT Lisa Rodriguez",
                "department": "emergency_services",
                "context": UserContext(
                    user_id="emergency_001",
                    roles={AdvancedUserRole.EMERGENCY},
                    department="emergency_services",
                    emergency_status=True
                )
            }
        }
    
    async def demo_doctor_comprehensive_analysis(self):
        """Demonstrate doctor's comprehensive diagnostic analysis"""
        print("\n" + "="*80)
        print("🩺 DOCTOR COMPREHENSIVE ANALYSIS DEMO")
        print("="*80)
        
        doctor = self.demo_users["doctor_001"]
        
        # Assign role
        success = enhanced_rbac_service.assign_role(
            doctor["context"].user_id,
            doctor["role"],
            doctor["context"]
        )
        
        if not success:
            print("❌ Failed to assign doctor role")
            return
        
        print(f"✅ Role assigned: {doctor['name']} - {doctor['role'].value}")
        
        # Get role-based MCP client
        role_client = await get_role_based_mcp_client()
        
        # Create comprehensive analysis request
        role_request = RoleBasedRequest(
            user_id=doctor["context"].user_id,
            user_role=doctor["role"],
            priority=PriorityLevel.HIGH,
            complexity=AnalysisComplexity.COMPREHENSIVE
        )
        
        patient_data = {
            "patient_id": "patient_123",
            "symptoms": ["chest pain", "shortness of breath", "fatigue"],
            "history": {
                "age": 65,
                "gender": "male",
                "medical_history": ["hypertension", "diabetes", "smoking_history"],
                "current_medications": ["lisinopril", "metformin", "atorvastatin"],
                "allergies": ["penicillin"],
                "family_history": ["cardiac_disease", "diabetes"]
            },
            "clinical_notes": "65 y/o male with acute onset chest pain, substernal, 8/10 severity, radiating to left arm",
            "vital_signs": {
                "bp": "160/95",
                "hr": "110",
                "temp": "98.6",
                "spo2": "96%"
            }
        }
        
        clinical_context = {
            "specialty": doctor["specialty"],
            "evidence_based": True,
            "doctor_id": doctor["context"].user_id,
            "urgency": "high"
        }
        
        print(f"🔍 Analyzing patient symptoms: {', '.join(patient_data['symptoms'])}")
        print(f"📊 Analysis complexity: {role_request.complexity.value}")
        print(f"⚡ Priority level: {role_request.priority.value}")
        
        try:
            # This would normally call the actual MCP service
            # For demo purposes, we'll simulate the response
            result = await self._simulate_doctor_analysis(role_request, patient_data, clinical_context)
            
            print("\n📋 COMPREHENSIVE ANALYSIS RESULTS:")
            print(f"Primary Diagnosis: {result.get('primary_diagnosis', 'N/A')}")
            print(f"Confidence Score: {result.get('confidence_score', 0):.2%}")
            print(f"Risk Level: {result.get('risk_level', 'N/A')}")
            
            print("\n🔬 Differential Diagnoses:")
            for i, diagnosis in enumerate(result.get('differential_diagnosis', []), 1):
                print(f"  {i}. {diagnosis}")
            
            print("\n💊 Treatment Recommendations:")
            for recommendation in result.get('treatment_recommendations', []):
                print(f"  • {recommendation}")
            
            print(f"\n⏱️  Processing time: {result.get('processing_time_ms', 0)}ms")
            
        except Exception as e:
            print(f"❌ Analysis failed: {e}")
    
    async def demo_nurse_care_coordination(self):
        """Demonstrate nurse's care coordination capabilities"""
        print("\n" + "="*80)
        print("👩‍⚕️ NURSE CARE COORDINATION DEMO")
        print("="*80)
        
        nurse = self.demo_users["nurse_001"]
        
        # Assign role
        enhanced_rbac_service.assign_role(
            nurse["context"].user_id,
            nurse["role"],
            nurse["context"]
        )
        
        print(f"✅ Role assigned: {nurse['name']} - {nurse['role'].value}")
        
        role_client = await get_role_based_mcp_client()
        
        role_request = RoleBasedRequest(
            user_id=nurse["context"].user_id,
            user_role=nurse["role"],
            priority=PriorityLevel.NORMAL,
            complexity=AnalysisComplexity.STANDARD
        )
        
        care_requirements = {
            "patient_id": "patient_123",
            "vital_signs": {
                "bp": "140/85",
                "hr": "88",
                "temp": "99.1",
                "spo2": "98%",
                "pain_score": "4/10"
            },
            "symptoms": ["mild chest discomfort", "fatigue"],
            "nursing_notes": "Patient stable post-procedure, ambulating with assistance",
            "assessment_type": "post_operative",
            "mobility": "limited",
            "mental_status": "alert_oriented"
        }
        
        print(f"🏥 Coordinating care for post-operative patient")
        print(f"📈 Current vital signs: BP {care_requirements['vital_signs']['bp']}, HR {care_requirements['vital_signs']['hr']}")
        
        try:
            result = await self._simulate_nurse_coordination(role_request, care_requirements)
            
            print("\n📋 CARE COORDINATION RESULTS:")
            print("\n🎯 Care Plan Priorities:")
            for priority in result.get('care_priorities', []):
                print(f"  • {priority}")
            
            print("\n📅 Monitoring Schedule:")
            for schedule in result.get('monitoring_schedule', []):
                print(f"  • {schedule}")
            
            print("\n👨‍👩‍👧‍👦 Family Education Plan:")
            for education in result.get('family_education', []):
                print(f"  • {education}")
            
            print(f"\n🏠 Discharge Readiness: {result.get('discharge_readiness', 'N/A')}")
            
        except Exception as e:
            print(f"❌ Care coordination failed: {e}")
    
    async def demo_pharmacist_medication_optimization(self):
        """Demonstrate pharmacist's medication optimization"""
        print("\n" + "="*80)
        print("💊 PHARMACIST MEDICATION OPTIMIZATION DEMO")
        print("="*80)
        
        pharmacist = self.demo_users["pharmacist_001"]
        
        enhanced_rbac_service.assign_role(
            pharmacist["context"].user_id,
            pharmacist["role"],
            pharmacist["context"]
        )
        
        print(f"✅ Role assigned: {pharmacist['name']} - {pharmacist['role'].value}")
        
        role_client = await get_role_based_mcp_client()
        
        role_request = RoleBasedRequest(
            user_id=pharmacist["context"].user_id,
            user_role=pharmacist["role"],
            priority=PriorityLevel.NORMAL,
            complexity=AnalysisComplexity.ADVANCED
        )
        
        medications = [
            {"name": "lisinopril", "dose": "10mg", "frequency": "daily", "indication": "hypertension"},
            {"name": "metformin", "dose": "500mg", "frequency": "twice_daily", "indication": "diabetes"},
            {"name": "atorvastatin", "dose": "20mg", "frequency": "daily", "indication": "hyperlipidemia"},
            {"name": "aspirin", "dose": "81mg", "frequency": "daily", "indication": "cardioprotection"}
        ]
        
        patient_factors = {
            "patient_id": "patient_123",
            "age": 65,
            "weight": 80,
            "kidney_function": "mild_impairment",
            "liver_function": "normal",
            "allergies": ["penicillin"],
            "insurance": "medicare"
        }
        
        print(f"💼 Reviewing {len(medications)} medications")
        print("Current medications:")
        for med in medications:
            print(f"  • {med['name']} {med['dose']} {med['frequency']}")
        
        try:
            result = await self._simulate_pharmacist_optimization(
                role_request, medications, patient_factors
            )
            
            print("\n📋 MEDICATION OPTIMIZATION RESULTS:")
            
            print("\n⚠️  Drug Interactions Found:")
            for interaction in result.get('drug_interactions', []):
                print(f"  • {interaction}")
            
            print("\n💡 Optimization Recommendations:")
            for rec in result.get('recommendations', []):
                print(f"  • {rec}")
            
            print("\n💰 Cost Optimization:")
            savings = result.get('cost_savings', {})
            print(f"  Current monthly cost: ${savings.get('current_cost', 0)}")
            print(f"  Optimized monthly cost: ${savings.get('optimized_cost', 0)}")
            print(f"  Potential savings: ${savings.get('savings', 0)}")
            
            print(f"\n📊 Adherence Prediction: {result.get('adherence_score', 0):.1%}")
            
        except Exception as e:
            print(f"❌ Medication optimization failed: {e}")
    
    async def demo_patient_health_assistant(self):
        """Demonstrate patient's personalized health assistant"""
        print("\n" + "="*80)
        print("🤒 PATIENT HEALTH ASSISTANT DEMO")
        print("="*80)
        
        patient = self.demo_users["patient_001"]
        
        enhanced_rbac_service.assign_role(
            patient["context"].user_id,
            patient["role"],
            patient["context"]
        )
        
        print(f"✅ Role assigned: {patient['name']} - {patient['role'].value}")
        
        role_client = await get_role_based_mcp_client()
        
        role_request = RoleBasedRequest(
            user_id=patient["context"].user_id,
            user_role=patient["role"],
            priority=PriorityLevel.NORMAL,
            complexity=AnalysisComplexity.STANDARD
        )
        
        health_query = "I've been experiencing some chest discomfort after walking up stairs"
        patient_context = {
            "age": patient["age"],
            "symptoms": ["chest discomfort", "shortness of breath"],
            "medical_history": ["hypertension", "diabetes"],
            "current_medications": ["lisinopril", "metformin"],
            "lifestyle": {
                "smoking": "former",
                "exercise": "minimal",
                "diet": "working_to_improve"
            },
            "language": "en"
        }
        
        print(f"❓ Patient question: {health_query}")
        print(f"📝 Symptoms: {', '.join(patient_context['symptoms'])}")
        
        try:
            result = await self._simulate_patient_assistant(
                role_request, health_query, patient_context
            )
            
            print("\n🤖 PERSONALIZED HEALTH ASSISTANT RESPONSE:")
            
            print("\n📖 Health Education:")
            print(f"  {result.get('education', 'N/A')}")
            
            print("\n💡 Lifestyle Recommendations:")
            for rec in result.get('lifestyle_recommendations', []):
                print(f"  • {rec}")
            
            print("\n🚨 When to Seek Medical Care:")
            for warning in result.get('warning_signs', []):
                print(f"  • {warning}")
            
            print("\n📅 Recommended Actions:")
            for action in result.get('next_steps', []):
                print(f"  • {action}")
            
            print(f"\n🎯 Urgency Level: {result.get('urgency_level', 'N/A')}")
            
        except Exception as e:
            print(f"❌ Patient health assistant failed: {e}")
    
    async def demo_emergency_response(self):
        """Demonstrate emergency rapid response"""
        print("\n" + "="*80)
        print("🚨 EMERGENCY RAPID RESPONSE DEMO")
        print("="*80)
        
        emergency = self.demo_users["emergency_001"]
        
        enhanced_rbac_service.assign_role(
            emergency["context"].user_id,
            emergency["role"],
            emergency["context"]
        )
        
        # Activate emergency mode
        enhanced_rbac_service.activate_emergency_mode(
            emergency["context"].user_id,
            "Cardiac arrest response - Code Blue"
        )
        
        print(f"✅ Emergency role assigned: {emergency['name']}")
        print("🚨 Emergency mode activated")
        
        role_client = await get_role_based_mcp_client()
        
        role_request = RoleBasedRequest(
            user_id=emergency["context"].user_id,
            user_role=emergency["role"],
            priority=PriorityLevel.EMERGENCY,
            complexity=AnalysisComplexity.COMPREHENSIVE
        )
        
        emergency_data = {
            "emergency_level": "code_blue",
            "location": "ICU Room 301",
            "patient_data": {
                "age": 72,
                "gender": "female",
                "presenting_complaint": "cardiac_arrest",
                "vital_signs": {
                    "bp": "undetectable",
                    "hr": "0",
                    "rhythm": "asystole",
                    "spo2": "unmeasurable"
                },
                "interventions": ["cpr_initiated", "intubated"],
                "medications_given": ["epinephrine_1mg"]
            },
            "resources_available": {
                "personnel": ["physician", "nurses", "respiratory_therapist"],
                "equipment": ["defibrillator", "crash_cart", "ventilator"]
            }
        }
        
        print(f"🚨 Emergency situation: {emergency_data['emergency_level'].upper()}")
        print(f"📍 Location: {emergency_data['location']}")
        print(f"👤 Patient: {emergency_data['patient_data']['age']} year old {emergency_data['patient_data']['gender']}")
        
        try:
            start_time = datetime.utcnow()
            result = await self._simulate_emergency_response(role_request, emergency_data)
            processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            print("\n🚨 EMERGENCY RESPONSE RESULTS:")
            print(f"⏱️  Response time: {processing_time:.0f}ms")
            
            print(f"\n🎯 Triage Level: {result.get('triage_level', 'N/A')}")
            
            print("\n⚡ Immediate Actions:")
            for action in result.get('immediate_actions', []):
                print(f"  • {action}")
            
            print("\n🏥 Resources Mobilized:")
            for resource in result.get('resources_mobilized', []):
                print(f"  • {resource}")
            
            print("\n📞 Communications Initiated:")
            for comm in result.get('communications', []):
                print(f"  • {comm}")
            
            print(f"\n📈 Survival Probability: {result.get('survival_probability', 'N/A')}")
            
        except Exception as e:
            print(f"❌ Emergency response failed: {e}")
    
    async def demo_role_analytics(self):
        """Demonstrate system analytics and monitoring"""
        print("\n" + "="*80)
        print("📊 ROLE-BASED SYSTEM ANALYTICS DEMO")
        print("="*80)
        
        # Get system analytics
        analytics = enhanced_rbac_service.get_role_analytics()
        
        print("📈 SYSTEM USAGE ANALYTICS:")
        print(f"Time period: {analytics.get('time_period_days', 30)} days")
        print(f"Total operations: {analytics.get('total_operations', 0)}")
        
        print("\n👥 Role Usage:")
        for role, count in analytics.get('role_usage', {}).items():
            print(f"  {role}: {count} operations")
        
        print("\n🔧 Most Used Features:")
        for feature, count in analytics.get('most_used_permissions', [])[:5]:
            print(f"  {feature}: {count} uses")
        
        # Role configurations summary
        print("\n⚙️  ROLE CONFIGURATIONS SUMMARY:")
        for role_name in ['doctor', 'nurse', 'pharmacist', 'patient', 'emergency']:
            config = role_based_config.get_role_config(role_name)
            if config:
                limits = config.get('limits', {})
                features = config.get('features', {})
                
                print(f"\n{config.get('display_name', role_name)}:")
                print(f"  Rate limit: {getattr(limits, 'requests_per_minute', 'N/A')} req/min")
                print(f"  AI models: {len(features.get('ai_models_access', []))}")
                print(f"  Endpoints: {len(features.get('api_endpoints', []))}")
    
    # Simulation methods (replace with actual MCP calls in production)
    async def _simulate_doctor_analysis(self, request, patient_data, clinical_context):
        """Simulate doctor's comprehensive analysis"""
        await asyncio.sleep(2.3)  # Simulate processing time
        
        return {
            "success": True,
            "primary_diagnosis": "Acute Coronary Syndrome (NSTEMI)",
            "confidence_score": 0.87,
            "risk_level": "High",
            "differential_diagnosis": [
                "Non-ST elevation myocardial infarction (NSTEMI)",
                "Unstable angina",
                "Aortic dissection",
                "Pulmonary embolism"
            ],
            "treatment_recommendations": [
                "Immediate cardiac catheterization",
                "Dual antiplatelet therapy (aspirin + clopidogrel)",
                "Anticoagulation with heparin",
                "Beta-blocker therapy",
                "Statin therapy",
                "ACE inhibitor"
            ],
            "monitoring_requirements": [
                "Continuous cardiac monitoring",
                "Serial troponins q6h",
                "Daily ECGs",
                "Blood pressure monitoring"
            ],
            "processing_time_ms": 2340
        }
    
    async def _simulate_nurse_coordination(self, request, care_requirements):
        """Simulate nurse care coordination"""
        await asyncio.sleep(1.5)
        
        return {
            "success": True,
            "care_priorities": [
                "Monitor cardiac status and vital signs",
                "Pain management and comfort measures",
                "Gradual mobility progression",
                "Medication adherence education"
            ],
            "monitoring_schedule": [
                "Vital signs q4h",
                "Pain assessment q2h",
                "Cardiac rhythm monitoring continuous",
                "Daily weight"
            ],
            "family_education": [
                "Heart-healthy diet education",
                "Medication importance and side effects",
                "Activity restrictions post-discharge",
                "Warning signs to report"
            ],
            "discharge_readiness": "2-3 days pending stable condition"
        }
    
    async def _simulate_pharmacist_optimization(self, request, medications, patient_factors):
        """Simulate pharmacist medication optimization"""
        await asyncio.sleep(1.8)
        
        return {
            "success": True,
            "drug_interactions": [
                "Minor interaction: Lisinopril + Aspirin (monitor kidney function)",
                "No significant interactions detected with current regimen"
            ],
            "recommendations": [
                "Consider reducing lisinopril to 5mg daily due to mild kidney impairment",
                "Add clopidogrel 75mg daily for dual antiplatelet therapy",
                "Consider generic atorvastatin for cost savings",
                "Schedule medication reconciliation in 2 weeks"
            ],
            "cost_savings": {
                "current_cost": 245,
                "optimized_cost": 180,
                "savings": 65
            },
            "adherence_score": 0.78,
            "monitoring_plan": [
                "Kidney function in 1 week",
                "Liver enzymes in 6 weeks",
                "Lipid panel in 8 weeks"
            ]
        }
    
    async def _simulate_patient_assistant(self, request, health_query, patient_context):
        """Simulate patient health assistant"""
        await asyncio.sleep(1.0)
        
        return {
            "success": True,
            "education": "Chest discomfort with exertion could be related to your heart condition. This type of symptom is called angina and occurs when your heart muscle doesn't get enough oxygen-rich blood during physical activity.",
            "lifestyle_recommendations": [
                "Start with gentle exercises like short walks on level ground",
                "Follow your heart-healthy diet plan",
                "Take medications exactly as prescribed",
                "Monitor your blood pressure regularly",
                "Quit smoking completely if you haven't already"
            ],
            "warning_signs": [
                "Chest pain that doesn't go away with rest",
                "Chest pain with nausea, sweating, or dizziness",
                "Severe shortness of breath",
                "Fainting or feeling faint"
            ],
            "next_steps": [
                "Schedule an appointment with your cardiologist",
                "Keep a symptom diary",
                "Continue taking your medications",
                "Avoid strenuous activities until cleared by your doctor"
            ],
            "urgency_level": "Schedule within 1-2 weeks"
        }
    
    async def _simulate_emergency_response(self, request, emergency_data):
        """Simulate emergency response"""
        await asyncio.sleep(0.5)  # Very fast for emergency
        
        return {
            "success": True,
            "triage_level": "Priority 1 - Immediate",
            "immediate_actions": [
                "Continue high-quality CPR",
                "Administer epinephrine 1mg IV/IO q3-5min",
                "Establish advanced airway if not already done",
                "Consider reversible causes (H's and T's)",
                "Prepare for potential ECMO if available"
            ],
            "resources_mobilized": [
                "Cardiac catheterization team notified",
                "ECMO team on standby",
                "Blood bank notified for potential transfusion",
                "Family liaison contacted"
            ],
            "communications": [
                "Code team leader notified",
                "Attending cardiologist called",
                "Family members contacted",
                "Social services notified"
            ],
            "survival_probability": "15-20% with aggressive intervention"
        }
    
    async def run_all_demos(self):
        """Run all demonstration scenarios"""
        print("🏥 MEDOLI AI - ROLE-BASED MCP FEATURES DEMONSTRATION")
        print("=" * 80)
        print("This demo showcases advanced AI capabilities for healthcare professionals")
        print("=" * 80)
        
        try:
            await self.demo_doctor_comprehensive_analysis()
            await asyncio.sleep(1)
            
            await self.demo_nurse_care_coordination()
            await asyncio.sleep(1)
            
            await self.demo_pharmacist_medication_optimization()
            await asyncio.sleep(1)
            
            await self.demo_patient_health_assistant()
            await asyncio.sleep(1)
            
            await self.demo_emergency_response()
            await asyncio.sleep(1)
            
            await self.demo_role_analytics()
            
            print("\n" + "="*80)
            print("✅ ALL DEMONSTRATIONS COMPLETED SUCCESSFULLY!")
            print("="*80)
            print("The role-based MCP system provides specialized AI capabilities")
            print("tailored to each healthcare professional's needs while maintaining")
            print("security, compliance, and optimal patient care.")
            print("="*80)
            
        except Exception as e:
            print(f"❌ Demo failed: {e}")
            logger.error(f"Demo execution failed: {e}", exc_info=True)

async def main():
    """Main demonstration function"""
    demo = RoleBasedMCPDemo()
    await demo.run_all_demos()

if __name__ == "__main__":
    asyncio.run(main()) 