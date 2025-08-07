"""
Advanced Predictive Analytics for Medical Applications
Predicts disease risk, treatment outcomes, patient deterioration, and personalized treatment recommendations.
"""

import asyncio
import logging
import json
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib

logger = logging.getLogger(__name__)

class PredictiveAnalytics:
    """Advanced predictive analytics for medical applications"""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.risk_factors = {}
        self.initialize_models()
        self.initialize_risk_factors()
    
    def initialize_models(self):
        """Initialize predictive models"""
        try:
            # Disease risk prediction models
            self.models["diabetes_risk"] = self._load_diabetes_model()
            self.models["cardiovascular_risk"] = self._load_cardiovascular_model()
            self.models["cancer_risk"] = self._load_cancer_model()
            
            # Treatment outcome models
            self.models["treatment_response"] = self._load_treatment_model()
            self.models["medication_effectiveness"] = self._load_medication_model()
            
            # Patient deterioration models
            self.models["deterioration_risk"] = self._load_deterioration_model()
            self.models["readmission_risk"] = self._load_readmission_model()
            
            # Personalized medicine models
            self.models["drug_interaction"] = self._load_drug_interaction_model()
            self.models["dosage_optimization"] = self._load_dosage_model()
            
            logger.info("Predictive models initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize predictive models: {e}")
    
    def initialize_risk_factors(self):
        """Initialize risk factor databases"""
        self.risk_factors = {
            "diabetes": {
                "modifiable": ["obesity", "physical_inactivity", "poor_diet", "smoking"],
                "non_modifiable": ["age", "family_history", "ethnicity", "gestational_diabetes"],
                "biomarkers": ["fasting_glucose", "hba1c", "insulin_resistance"]
            },
            "cardiovascular": {
                "modifiable": ["hypertension", "high_cholesterol", "smoking", "obesity"],
                "non_modifiable": ["age", "gender", "family_history", "ethnicity"],
                "biomarkers": ["ldl_cholesterol", "hdl_cholesterol", "triglycerides", "crp"]
            },
            "cancer": {
                "modifiable": ["smoking", "alcohol", "obesity", "sun_exposure"],
                "non_modifiable": ["age", "family_history", "genetic_mutations"],
                "biomarkers": ["psa", "ca125", "cea", "afp"]
            }
        }
    
    async def predict_disease_risk(
        self,
        patient_data: Dict[str, Any],
        disease_type: str,
        time_horizon: int = 5
    ) -> Dict[str, Any]:
        """Predict disease risk for a patient"""
        
        try:
            # Validate disease type
            if disease_type not in self.risk_factors:
                raise ValueError(f"Unsupported disease type: {disease_type}")
            
            # Prepare features
            features = await self._prepare_risk_features(patient_data, disease_type)
            
            # Get model
            model = self.models.get(f"{disease_type}_risk")
            if not model:
                raise ValueError(f"No model available for {disease_type}")
            
            # Make prediction
            risk_score = model.predict_proba([features])[0][1]
            
            # Calculate risk level
            risk_level = self._calculate_risk_level(risk_score)
            
            # Generate recommendations
            recommendations = await self._generate_risk_recommendations(
                patient_data, disease_type, risk_score, risk_level
            )
            
            # Calculate modifiable vs non-modifiable risk
            risk_breakdown = await self._analyze_risk_factors(
                patient_data, disease_type, features
            )
            
            return {
                "disease_type": disease_type,
                "risk_score": float(risk_score),
                "risk_level": risk_level,
                "time_horizon_years": time_horizon,
                "recommendations": recommendations,
                "risk_breakdown": risk_breakdown,
                "confidence": self._calculate_prediction_confidence(features),
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Disease risk prediction failed: {e}")
            return {"error": str(e)}
    
    async def predict_treatment_outcome(
        self,
        patient_data: Dict[str, Any],
        treatment_plan: Dict[str, Any],
        outcome_type: str = "response"
    ) -> Dict[str, Any]:
        """Predict treatment outcome for a patient"""
        
        try:
            # Prepare features
            features = await self._prepare_treatment_features(patient_data, treatment_plan)
            
            # Get model
            model = self.models.get("treatment_response")
            if not model:
                raise ValueError("No treatment response model available")
            
            # Make prediction
            outcome_probability = model.predict_proba([features])[0][1]
            
            # Predict timeline
            timeline = await self._predict_treatment_timeline(
                patient_data, treatment_plan, outcome_probability
            )
            
            # Generate treatment recommendations
            recommendations = await self._generate_treatment_recommendations(
                patient_data, treatment_plan, outcome_probability
            )
            
            return {
                "treatment_plan": treatment_plan,
                "outcome_probability": float(outcome_probability),
                "expected_timeline": timeline,
                "recommendations": recommendations,
                "confidence": self._calculate_prediction_confidence(features),
                "risk_factors": await self._identify_treatment_risks(patient_data, treatment_plan)
            }
            
        except Exception as e:
            logger.error(f"Treatment outcome prediction failed: {e}")
            return {"error": str(e)}
    
    async def predict_patient_deterioration(
        self,
        patient_data: Dict[str, Any],
        vital_signs: List[Dict[str, Any]],
        time_window_hours: int = 24
    ) -> Dict[str, Any]:
        """Predict patient deterioration risk"""
        
        try:
            # Analyze vital signs trends
            vital_trends = await self._analyze_vital_trends(vital_signs, time_window_hours)
            
            # Prepare features
            features = await self._prepare_deterioration_features(patient_data, vital_trends)
            
            # Get model
            model = self.models.get("deterioration_risk")
            if not model:
                raise ValueError("No deterioration risk model available")
            
            # Make prediction
            deterioration_probability = model.predict_proba([features])[0][1]
            
            # Calculate time to deterioration
            time_to_deterioration = await self._predict_time_to_deterioration(
                deterioration_probability, vital_trends
            )
            
            # Generate alerts
            alerts = await self._generate_deterioration_alerts(
                deterioration_probability, vital_trends, time_to_deterioration
            )
            
            return {
                "deterioration_probability": float(deterioration_probability),
                "time_to_deterioration_hours": time_to_deterioration,
                "vital_trends": vital_trends,
                "alerts": alerts,
                "risk_factors": await self._identify_deterioration_risks(patient_data, vital_trends),
                "recommendations": await self._generate_deterioration_recommendations(
                    deterioration_probability, vital_trends
                )
            }
            
        except Exception as e:
            logger.error(f"Patient deterioration prediction failed: {e}")
            return {"error": str(e)}
    
    async def predict_readmission_risk(
        self,
        patient_data: Dict[str, Any],
        discharge_data: Dict[str, Any],
        time_horizon_days: int = 30
    ) -> Dict[str, Any]:
        """Predict readmission risk after discharge"""
        
        try:
            # Prepare features
            features = await self._prepare_readmission_features(patient_data, discharge_data)
            
            # Get model
            model = self.models.get("readmission_risk")
            if not model:
                raise ValueError("No readmission risk model available")
            
            # Make prediction
            readmission_probability = model.predict_proba([features])[0][1]
            
            # Identify risk factors
            risk_factors = await self._identify_readmission_risks(patient_data, discharge_data)
            
            # Generate discharge recommendations
            recommendations = await self._generate_discharge_recommendations(
                patient_data, discharge_data, readmission_probability, risk_factors
            )
            
            return {
                "readmission_probability": float(readmission_probability),
                "time_horizon_days": time_horizon_days,
                "risk_factors": risk_factors,
                "recommendations": recommendations,
                "follow_up_schedule": await self._generate_follow_up_schedule(
                    readmission_probability, risk_factors
                ),
                "confidence": self._calculate_prediction_confidence(features)
            }
            
        except Exception as e:
            logger.error(f"Readmission risk prediction failed: {e}")
            return {"error": str(e)}
    
    async def optimize_medication_dosage(
        self,
        patient_data: Dict[str, Any],
        medication: str,
        current_dosage: float,
        target_outcome: str
    ) -> Dict[str, Any]:
        """Optimize medication dosage for individual patient"""
        
        try:
            # Prepare features
            features = await self._prepare_dosage_features(patient_data, medication)
            
            # Get model
            model = self.models.get("dosage_optimization")
            if not model:
                raise ValueError("No dosage optimization model available")
            
            # Predict optimal dosage
            optimal_dosage = model.predict([features])[0]
            
            # Check for drug interactions
            interactions = await self._check_drug_interactions(
                patient_data, medication, optimal_dosage
            )
            
            # Generate dosage recommendations
            recommendations = await self._generate_dosage_recommendations(
                patient_data, medication, current_dosage, optimal_dosage, interactions
            )
            
            return {
                "medication": medication,
                "current_dosage": current_dosage,
                "optimal_dosage": float(optimal_dosage),
                "dosage_adjustment": float(optimal_dosage - current_dosage),
                "target_outcome": target_outcome,
                "drug_interactions": interactions,
                "recommendations": recommendations,
                "monitoring_plan": await self._generate_monitoring_plan(
                    medication, optimal_dosage, interactions
                )
            }
            
        except Exception as e:
            logger.error(f"Medication dosage optimization failed: {e}")
            return {"error": str(e)}
    
    async def _prepare_risk_features(
        self,
        patient_data: Dict[str, Any],
        disease_type: str
    ) -> List[float]:
        """Prepare features for risk prediction"""
        
        features = []
        
        # Demographics
        features.extend([
            patient_data.get("age", 0),
            1 if patient_data.get("gender") == "male" else 0,
            1 if patient_data.get("family_history", {}).get(disease_type, False) else 0
        ])
        
        # Vital signs
        vitals = patient_data.get("vital_signs", {})
        features.extend([
            vitals.get("systolic_bp", 120),
            vitals.get("diastolic_bp", 80),
            vitals.get("heart_rate", 70),
            vitals.get("bmi", 25),
            vitals.get("waist_circumference", 90)
        ])
        
        # Lab values
        labs = patient_data.get("lab_results", {})
        features.extend([
            labs.get("fasting_glucose", 100),
            labs.get("hba1c", 5.7),
            labs.get("ldl_cholesterol", 100),
            labs.get("hdl_cholesterol", 50),
            labs.get("triglycerides", 150)
        ])
        
        # Lifestyle factors
        lifestyle = patient_data.get("lifestyle", {})
        features.extend([
            1 if lifestyle.get("smoking") else 0,
            1 if lifestyle.get("alcohol_use") else 0,
            lifestyle.get("physical_activity_hours_per_week", 0),
            lifestyle.get("sleep_hours_per_night", 7)
        ])
        
        return features
    
    async def _prepare_treatment_features(
        self,
        patient_data: Dict[str, Any],
        treatment_plan: Dict[str, Any]
    ) -> List[float]:
        """Prepare features for treatment outcome prediction"""
        
        features = []
        
        # Patient characteristics
        features.extend([
            patient_data.get("age", 0),
            1 if patient_data.get("gender") == "male" else 0,
            patient_data.get("bmi", 25),
            len(patient_data.get("comorbidities", []))
        ])
        
        # Treatment characteristics
        features.extend([
            len(treatment_plan.get("medications", [])),
            treatment_plan.get("duration_weeks", 4),
            treatment_plan.get("dosage_strength", 1.0),
            1 if treatment_plan.get("combination_therapy") else 0
        ])
        
        # Previous treatment history
        history = patient_data.get("treatment_history", {})
        features.extend([
            history.get("previous_treatments_count", 0),
            history.get("treatment_failures", 0),
            history.get("adherence_rate", 0.8)
        ])
        
        return features
    
    async def _prepare_deterioration_features(
        self,
        patient_data: Dict[str, Any],
        vital_trends: Dict[str, Any]
    ) -> List[float]:
        """Prepare features for deterioration prediction"""
        
        features = []
        
        # Patient characteristics
        features.extend([
            patient_data.get("age", 0),
            len(patient_data.get("comorbidities", [])),
            patient_data.get("severity_score", 0)
        ])
        
        # Vital sign trends
        features.extend([
            vital_trends.get("heart_rate_trend", 0),
            vital_trends.get("blood_pressure_trend", 0),
            vital_trends.get("temperature_trend", 0),
            vital_trends.get("oxygen_saturation_trend", 0),
            vital_trends.get("respiratory_rate_trend", 0)
        ])
        
        # Variability measures
        features.extend([
            vital_trends.get("heart_rate_variability", 0),
            vital_trends.get("blood_pressure_variability", 0)
        ])
        
        return features
    
    def _calculate_risk_level(self, risk_score: float) -> str:
        """Calculate risk level from risk score"""
        if risk_score < 0.2:
            return "low"
        elif risk_score < 0.5:
            return "moderate"
        elif risk_score < 0.8:
            return "high"
        else:
            return "very_high"
    
    async def _generate_risk_recommendations(
        self,
        patient_data: Dict[str, Any],
        disease_type: str,
        risk_score: float,
        risk_level: str
    ) -> List[Dict[str, Any]]:
        """Generate risk reduction recommendations"""
        
        recommendations = []
        
        # Lifestyle recommendations
        if risk_level in ["moderate", "high", "very_high"]:
            recommendations.append({
                "type": "lifestyle",
                "priority": "high",
                "recommendation": "Implement lifestyle modifications including diet and exercise",
                "expected_impact": "20-30% risk reduction"
            })
        
        # Screening recommendations
        if risk_level in ["high", "very_high"]:
            recommendations.append({
                "type": "screening",
                "priority": "high",
                "recommendation": f"Schedule regular {disease_type} screening",
                "frequency": "Every 6-12 months"
            })
        
        # Medication recommendations
        if risk_level == "very_high":
            recommendations.append({
                "type": "medication",
                "priority": "medium",
                "recommendation": "Consider preventive medication",
                "consultation_required": True
            })
        
        return recommendations
    
    async def _analyze_risk_factors(
        self,
        patient_data: Dict[str, Any],
        disease_type: str,
        features: List[float]
    ) -> Dict[str, Any]:
        """Analyze modifiable vs non-modifiable risk factors"""
        
        risk_factors = self.risk_factors.get(disease_type, {})
        
        modifiable_risks = []
        non_modifiable_risks = []
        
        # Analyze modifiable risks
        for risk in risk_factors.get("modifiable", []):
            if self._has_risk_factor(patient_data, risk):
                modifiable_risks.append({
                    "factor": risk,
                    "impact": "high",
                    "modifiable": True
                })
        
        # Analyze non-modifiable risks
        for risk in risk_factors.get("non_modifiable", []):
            if self._has_risk_factor(patient_data, risk):
                non_modifiable_risks.append({
                    "factor": risk,
                    "impact": "high",
                    "modifiable": False
                })
        
        return {
            "modifiable_risks": modifiable_risks,
            "non_modifiable_risks": non_modifiable_risks,
            "total_modifiable": len(modifiable_risks),
            "total_non_modifiable": len(non_modifiable_risks)
        }
    
    def _has_risk_factor(self, patient_data: Dict[str, Any], risk_factor: str) -> bool:
        """Check if patient has a specific risk factor"""
        # Simplified implementation
        risk_mapping = {
            "obesity": lambda p: p.get("bmi", 0) > 30,
            "smoking": lambda p: p.get("lifestyle", {}).get("smoking", False),
            "family_history": lambda p: p.get("family_history", {}).get("diabetes", False),
            "age": lambda p: p.get("age", 0) > 65
        }
        
        return risk_mapping.get(risk_factor, lambda p: False)(patient_data)
    
    def _calculate_prediction_confidence(self, features: List[float]) -> float:
        """Calculate prediction confidence based on feature quality"""
        # Simplified confidence calculation
        non_zero_features = sum(1 for f in features if f != 0)
        total_features = len(features)
        return min(0.95, non_zero_features / total_features + 0.5)
    
    # Placeholder model loading methods
    def _load_diabetes_model(self):
        return RandomForestClassifier(n_estimators=100, random_state=42)
    
    def _load_cardiovascular_model(self):
        return RandomForestClassifier(n_estimators=100, random_state=42)
    
    def _load_cancer_model(self):
        return RandomForestClassifier(n_estimators=100, random_state=42)
    
    def _load_treatment_model(self):
        return RandomForestClassifier(n_estimators=100, random_state=42)
    
    def _load_medication_model(self):
        return RandomForestClassifier(n_estimators=100, random_state=42)
    
    def _load_deterioration_model(self):
        return RandomForestClassifier(n_estimators=100, random_state=42)
    
    def _load_readmission_model(self):
        return RandomForestClassifier(n_estimators=100, random_state=42)
    
    def _load_drug_interaction_model(self):
        return RandomForestClassifier(n_estimators=100, random_state=42)
    
    def _load_dosage_model(self):
        return GradientBoostingRegressor(n_estimators=100, random_state=42)
    
    # Additional helper methods (simplified implementations)
    async def _analyze_vital_trends(self, vital_signs: List[Dict[str, Any]], time_window_hours: int) -> Dict[str, Any]:
        return {
            "heart_rate_trend": 0.1,
            "blood_pressure_trend": -0.05,
            "temperature_trend": 0.02,
            "oxygen_saturation_trend": -0.01,
            "respiratory_rate_trend": 0.08,
            "heart_rate_variability": 0.15,
            "blood_pressure_variability": 0.12
        }
    
    async def _predict_treatment_timeline(self, patient_data: Dict[str, Any], treatment_plan: Dict[str, Any], outcome_probability: float) -> Dict[str, Any]:
        return {
            "expected_response_weeks": 4,
            "full_effect_weeks": 12,
            "maintenance_duration_months": 6
        }
    
    async def _generate_treatment_recommendations(self, patient_data: Dict[str, Any], treatment_plan: Dict[str, Any], outcome_probability: float) -> List[Dict[str, Any]]:
        return [
            {
                "type": "monitoring",
                "recommendation": "Monitor treatment response weekly",
                "priority": "high"
            }
        ]
    
    async def _identify_treatment_risks(self, patient_data: Dict[str, Any], treatment_plan: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {
                "risk": "medication_interaction",
                "severity": "moderate",
                "description": "Potential interaction with current medications"
            }
        ]
    
    async def _predict_time_to_deterioration(self, deterioration_probability: float, vital_trends: Dict[str, Any]) -> int:
        return int(48 - deterioration_probability * 24)
    
    async def _generate_deterioration_alerts(self, deterioration_probability: float, vital_trends: Dict[str, Any], time_to_deterioration: int) -> List[Dict[str, Any]]:
        alerts = []
        if deterioration_probability > 0.7:
            alerts.append({
                "type": "critical",
                "message": "High risk of patient deterioration",
                "action_required": True
            })
        return alerts
    
    async def _identify_deterioration_risks(self, patient_data: Dict[str, Any], vital_trends: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {
                "risk": "respiratory_distress",
                "probability": 0.3,
                "timeframe_hours": 12
            }
        ]
    
    async def _generate_deterioration_recommendations(self, deterioration_probability: float, vital_trends: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {
                "type": "monitoring",
                "recommendation": "Increase vital sign monitoring frequency",
                "priority": "high"
            }
        ]
    
    async def _prepare_readmission_features(self, patient_data: Dict[str, Any], discharge_data: Dict[str, Any]) -> List[float]:
        return [patient_data.get("age", 0), len(patient_data.get("comorbidities", [])), discharge_data.get("length_of_stay", 5)]
    
    async def _identify_readmission_risks(self, patient_data: Dict[str, Any], discharge_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {
                "risk": "medication_non_adherence",
                "probability": 0.4,
                "mitigation": "Medication counseling and follow-up"
            }
        ]
    
    async def _generate_discharge_recommendations(self, patient_data: Dict[str, Any], discharge_data: Dict[str, Any], readmission_probability: float, risk_factors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [
            {
                "type": "follow_up",
                "recommendation": "Schedule follow-up appointment within 7 days",
                "priority": "high"
            }
        ]
    
    async def _generate_follow_up_schedule(self, readmission_probability: float, risk_factors: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "initial_follow_up_days": 7,
            "subsequent_follow_ups": "Every 2 weeks for 3 months",
            "monitoring_frequency": "Daily phone calls for first week"
        }
    
    async def _prepare_dosage_features(self, patient_data: Dict[str, Any], medication: str) -> List[float]:
        return [patient_data.get("age", 0), patient_data.get("weight", 70), patient_data.get("creatinine_clearance", 90)]
    
    async def _check_drug_interactions(self, patient_data: Dict[str, Any], medication: str, dosage: float) -> List[Dict[str, Any]]:
        return [
            {
                "interaction": "moderate",
                "medication": "warfarin",
                "effect": "Increased bleeding risk",
                "recommendation": "Monitor INR closely"
            }
        ]
    
    async def _generate_dosage_recommendations(self, patient_data: Dict[str, Any], medication: str, current_dosage: float, optimal_dosage: float, interactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [
            {
                "type": "dosage_adjustment",
                "recommendation": f"Adjust {medication} dosage from {current_dosage} to {optimal_dosage}",
                "priority": "high"
            }
        ]
    
    async def _generate_monitoring_plan(self, medication: str, dosage: float, interactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "frequency": "Weekly",
            "parameters": ["efficacy", "side_effects", "drug_levels"],
            "duration": "Until stable response"
        } 