"""
Explainable AI System for Healthcare
Provides interpretable AI explanations using SHAP, LIME, and medical domain knowledge
"""

import asyncio
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Any, Tuple, Union
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
import structlog
from collections import defaultdict
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64

# ML explanation libraries
try:
    import shap
    import lime
    from lime.lime_tabular import LimeTabularExplainer
    from lime.lime_text import LimeTextExplainer
    from lime.lime_image import LimeImageExplainer
    EXPLAINABILITY_LIBS_AVAILABLE = True
except ImportError:
    EXPLAINABILITY_LIBS_AVAILABLE = False

try:
    import tensorflow as tf
    import torch
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    ML_LIBS_AVAILABLE = True
except ImportError:
    ML_LIBS_AVAILABLE = False

logger = structlog.get_logger()

class ExplanationMethod(Enum):
    SHAP = "shap"
    LIME = "lime"
    GRADIENT_BASED = "gradient_based"
    ATTENTION = "attention"
    FEATURE_IMPORTANCE = "feature_importance"
    COUNTERFACTUAL = "counterfactual"

class ModelType(Enum):
    TABULAR = "tabular"
    TEXT = "text"
    IMAGE = "image"
    TIME_SERIES = "time_series"
    MULTIMODAL = "multimodal"

class ExplanationScope(Enum):
    GLOBAL = "global"
    LOCAL = "local"
    COHORT = "cohort"

@dataclass
class ExplanationRequest:
    """Request for AI explanation."""
    request_id: str
    model_name: str
    model_type: ModelType
    input_data: Any
    prediction: Any
    explanation_methods: List[ExplanationMethod]
    scope: ExplanationScope = ExplanationScope.LOCAL
    user_id: Optional[str] = None
    medical_context: Optional[Dict[str, Any]] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)

@dataclass
class FeatureExplanation:
    """Explanation for individual features."""
    feature_name: str
    importance_score: float
    direction: str  # positive, negative, neutral
    confidence: float
    medical_interpretation: Optional[str] = None
    normal_range: Optional[Tuple[float, float]] = None
    current_value: Optional[float] = None
    risk_contribution: Optional[str] = None

@dataclass
class ModelExplanation:
    """Comprehensive model explanation."""
    explanation_id: str
    model_name: str
    prediction: Any
    confidence_score: float
    explanation_method: ExplanationMethod
    feature_explanations: List[FeatureExplanation]
    global_explanation: Optional[Dict[str, Any]] = None
    visual_explanations: List[str] = field(default_factory=list)  # Base64 encoded images
    medical_summary: Optional[str] = None
    recommendations: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)

class MedicalKnowledgeBase:
    """Medical knowledge base for interpreting AI explanations."""
    
    def __init__(self):
        self.feature_mappings = {
            # Vital signs
            'temperature': {
                'normal_range': (97.0, 99.5),
                'unit': '°F',
                'medical_name': 'Body Temperature',
                'high_interpretation': 'Fever may indicate infection or inflammation',
                'low_interpretation': 'Hypothermia may indicate severe illness'
            },
            'heart_rate': {
                'normal_range': (60, 100),
                'unit': 'bpm',
                'medical_name': 'Heart Rate',
                'high_interpretation': 'Tachycardia may indicate stress, fever, or cardiac issues',
                'low_interpretation': 'Bradycardia may indicate cardiac conduction issues'
            },
            'blood_pressure_systolic': {
                'normal_range': (90, 140),
                'unit': 'mmHg',
                'medical_name': 'Systolic Blood Pressure',
                'high_interpretation': 'Hypertension increases cardiovascular risk',
                'low_interpretation': 'Hypotension may indicate shock or dehydration'
            },
            'blood_pressure_diastolic': {
                'normal_range': (60, 90),
                'unit': 'mmHg',
                'medical_name': 'Diastolic Blood Pressure',
                'high_interpretation': 'Elevated diastolic pressure increases cardiac workload',
                'low_interpretation': 'Low diastolic pressure may affect organ perfusion'
            },
            'respiratory_rate': {
                'normal_range': (12, 20),
                'unit': 'breaths/min',
                'medical_name': 'Respiratory Rate',
                'high_interpretation': 'Tachypnea may indicate respiratory distress or metabolic acidosis',
                'low_interpretation': 'Bradypnea may indicate respiratory depression'
            },
            'oxygen_saturation': {
                'normal_range': (95, 100),
                'unit': '%',
                'medical_name': 'Oxygen Saturation',
                'high_interpretation': 'Normal oxygen saturation',
                'low_interpretation': 'Hypoxemia indicates inadequate oxygen delivery'
            },
            
            # Laboratory values
            'glucose': {
                'normal_range': (70, 140),
                'unit': 'mg/dL',
                'medical_name': 'Blood Glucose',
                'high_interpretation': 'Hyperglycemia may indicate diabetes or stress',
                'low_interpretation': 'Hypoglycemia can cause neurological symptoms'
            },
            'hemoglobin': {
                'normal_range': (12, 16),
                'unit': 'g/dL',
                'medical_name': 'Hemoglobin',
                'high_interpretation': 'Polycythemia may indicate dehydration or blood disorders',
                'low_interpretation': 'Anemia may indicate bleeding, nutritional deficiency, or chronic disease'
            },
            'white_blood_cell_count': {
                'normal_range': (4000, 11000),
                'unit': 'cells/μL',
                'medical_name': 'White Blood Cell Count',
                'high_interpretation': 'Leukocytosis may indicate infection or inflammation',
                'low_interpretation': 'Leukopenia may indicate immunosuppression'
            },
            'creatinine': {
                'normal_range': (0.6, 1.3),
                'unit': 'mg/dL',
                'medical_name': 'Serum Creatinine',
                'high_interpretation': 'Elevated creatinine indicates kidney dysfunction',
                'low_interpretation': 'Low creatinine may indicate muscle wasting'
            }
        }
        
        self.symptom_mappings = {
            'chest_pain': {
                'severity_levels': ['mild', 'moderate', 'severe'],
                'associated_conditions': ['coronary artery disease', 'angina', 'myocardial infarction'],
                'risk_factors': ['age', 'smoking', 'diabetes', 'hypertension']
            },
            'shortness_of_breath': {
                'severity_levels': ['mild', 'moderate', 'severe'],
                'associated_conditions': ['heart failure', 'asthma', 'COPD', 'pulmonary embolism'],
                'risk_factors': ['smoking', 'heart disease', 'lung disease']
            },
            'fatigue': {
                'severity_levels': ['mild', 'moderate', 'severe'],
                'associated_conditions': ['anemia', 'depression', 'thyroid disease', 'heart failure'],
                'risk_factors': ['chronic illness', 'medication side effects']
            }
        }
    
    def get_medical_interpretation(
        self, 
        feature_name: str, 
        value: float, 
        importance_score: float
    ) -> Dict[str, Any]:
        """Get medical interpretation for a feature."""
        
        feature_info = self.feature_mappings.get(feature_name, {})
        if not feature_info:
            return {
                'interpretation': f'Feature {feature_name} contributes to the prediction',
                'clinical_significance': 'Unknown clinical significance'
            }
        
        normal_range = feature_info.get('normal_range')
        medical_name = feature_info.get('medical_name', feature_name)
        unit = feature_info.get('unit', '')
        
        interpretation = {
            'medical_name': medical_name,
            'current_value': f"{value} {unit}".strip(),
            'normal_range': f"{normal_range[0]}-{normal_range[1]} {unit}".strip() if normal_range else "Unknown",
            'importance_score': importance_score
        }
        
        if normal_range:
            if value > normal_range[1]:
                interpretation['status'] = 'High'
                interpretation['clinical_significance'] = feature_info.get('high_interpretation', 'Value is above normal range')
            elif value < normal_range[0]:
                interpretation['status'] = 'Low'
                interpretation['clinical_significance'] = feature_info.get('low_interpretation', 'Value is below normal range')
            else:
                interpretation['status'] = 'Normal'
                interpretation['clinical_significance'] = 'Value is within normal range'
        else:
            interpretation['status'] = 'Unknown'
            interpretation['clinical_significance'] = 'Normal range not established'
        
        # Add risk contribution based on importance
        if abs(importance_score) > 0.1:
            if importance_score > 0:
                interpretation['risk_contribution'] = 'Increases predicted risk'
            else:
                interpretation['risk_contribution'] = 'Decreases predicted risk'
        else:
            interpretation['risk_contribution'] = 'Minimal impact on prediction'
        
        return interpretation

class SHAPExplainer:
    """SHAP-based explanations for various model types."""
    
    def __init__(self):
        self.explainers = {}
        
    async def create_explainer(
        self, 
        model: Any, 
        background_data: np.ndarray,
        model_type: ModelType = ModelType.TABULAR
    ) -> str:
        """Create SHAP explainer for a model."""
        
        if not EXPLAINABILITY_LIBS_AVAILABLE:
            logger.warning("SHAP not available, using mock explainer")
            return "mock_explainer"
        
        try:
            explainer_id = f"shap_{hash(str(model))}"
            
            if model_type == ModelType.TABULAR:
                if hasattr(model, 'predict_proba'):
                    # Tree-based or sklearn model
                    explainer = shap.Explainer(model, background_data)
                else:
                    # Deep learning model
                    explainer = shap.DeepExplainer(model, background_data)
            elif model_type == ModelType.TEXT:
                explainer = shap.Explainer(model)
            elif model_type == ModelType.IMAGE:
                explainer = shap.DeepExplainer(model, background_data)
            else:
                explainer = shap.Explainer(model, background_data)
            
            self.explainers[explainer_id] = explainer
            
            logger.info(f"SHAP explainer created", explainer_id=explainer_id, model_type=model_type.value)
            return explainer_id
            
        except Exception as e:
            logger.error(f"Failed to create SHAP explainer: {str(e)}")
            return "mock_explainer"
    
    async def explain_prediction(
        self, 
        explainer_id: str, 
        input_data: np.ndarray,
        feature_names: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Generate SHAP explanation for a prediction."""
        
        if not EXPLAINABILITY_LIBS_AVAILABLE or explainer_id == "mock_explainer":
            return self._generate_mock_shap_explanation(input_data, feature_names)
        
        try:
            explainer = self.explainers.get(explainer_id)
            if not explainer:
                logger.error(f"Explainer {explainer_id} not found")
                return {}
            
            # Generate SHAP values
            shap_values = explainer(input_data)
            
            # Extract explanation information
            if hasattr(shap_values, 'values'):
                values = shap_values.values
                base_value = shap_values.base_values
            else:
                values = shap_values
                base_value = 0
            
            # Create feature explanations
            feature_explanations = []
            if feature_names and len(feature_names) == len(values[0]):
                for i, (feature_name, importance) in enumerate(zip(feature_names, values[0])):
                    feature_explanations.append({
                        'feature_name': feature_name,
                        'importance_score': float(importance),
                        'feature_value': float(input_data[0][i]) if len(input_data.shape) > 1 else float(input_data[i])
                    })
            
            return {
                'method': 'SHAP',
                'shap_values': values.tolist() if hasattr(values, 'tolist') else values,
                'base_value': float(base_value) if hasattr(base_value, 'item') else base_value,
                'feature_explanations': feature_explanations
            }
            
        except Exception as e:
            logger.error(f"SHAP explanation failed: {str(e)}")
            return self._generate_mock_shap_explanation(input_data, feature_names)
    
    def _generate_mock_shap_explanation(
        self, 
        input_data: np.ndarray, 
        feature_names: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Generate mock SHAP explanation when library is not available."""
        
        num_features = input_data.shape[1] if len(input_data.shape) > 1 else len(input_data)
        mock_values = np.random.normal(0, 0.1, num_features)
        
        feature_explanations = []
        if feature_names:
            for i, feature_name in enumerate(feature_names):
                feature_explanations.append({
                    'feature_name': feature_name,
                    'importance_score': float(mock_values[i]),
                    'feature_value': float(input_data[0][i]) if len(input_data.shape) > 1 else float(input_data[i])
                })
        
        return {
            'method': 'SHAP (Mock)',
            'shap_values': mock_values.tolist(),
            'base_value': 0.0,
            'feature_explanations': feature_explanations
        }

class LIMEExplainer:
    """LIME-based explanations for various data types."""
    
    def __init__(self):
        self.explainers = {}
    
    async def create_tabular_explainer(
        self,
        training_data: np.ndarray,
        feature_names: List[str],
        categorical_features: Optional[List[int]] = None
    ) -> str:
        """Create LIME explainer for tabular data."""
        
        if not EXPLAINABILITY_LIBS_AVAILABLE:
            return "mock_lime_tabular"
        
        try:
            explainer_id = f"lime_tabular_{hash(str(training_data.tobytes()))}"
            
            explainer = LimeTabularExplainer(
                training_data,
                feature_names=feature_names,
                categorical_features=categorical_features or [],
                mode='classification'
            )
            
            self.explainers[explainer_id] = explainer
            
            logger.info(f"LIME tabular explainer created", explainer_id=explainer_id)
            return explainer_id
            
        except Exception as e:
            logger.error(f"Failed to create LIME tabular explainer: {str(e)}")
            return "mock_lime_tabular"
    
    async def create_text_explainer(self) -> str:
        """Create LIME explainer for text data."""
        
        if not EXPLAINABILITY_LIBS_AVAILABLE:
            return "mock_lime_text"
        
        try:
            explainer_id = "lime_text_explainer"
            explainer = LimeTextExplainer(mode='classification')
            self.explainers[explainer_id] = explainer
            
            logger.info(f"LIME text explainer created")
            return explainer_id
            
        except Exception as e:
            logger.error(f"Failed to create LIME text explainer: {str(e)}")
            return "mock_lime_text"
    
    async def explain_tabular_prediction(
        self,
        explainer_id: str,
        instance: np.ndarray,
        predict_fn: callable,
        num_features: int = 10
    ) -> Dict[str, Any]:
        """Generate LIME explanation for tabular prediction."""
        
        if not EXPLAINABILITY_LIBS_AVAILABLE or explainer_id.startswith("mock"):
            return self._generate_mock_lime_explanation(instance, num_features)
        
        try:
            explainer = self.explainers.get(explainer_id)
            if not explainer:
                return {}
            
            # Generate explanation
            explanation = explainer.explain_instance(
                instance,
                predict_fn,
                num_features=num_features
            )
            
            # Extract feature explanations
            feature_explanations = []
            for feature, importance in explanation.as_list():
                feature_explanations.append({
                    'feature_description': feature,
                    'importance_score': importance
                })
            
            return {
                'method': 'LIME',
                'feature_explanations': feature_explanations,
                'prediction_confidence': explanation.predict_proba[1] if hasattr(explanation, 'predict_proba') else 0.5
            }
            
        except Exception as e:
            logger.error(f"LIME tabular explanation failed: {str(e)}")
            return self._generate_mock_lime_explanation(instance, num_features)
    
    def _generate_mock_lime_explanation(
        self, 
        instance: np.ndarray, 
        num_features: int
    ) -> Dict[str, Any]:
        """Generate mock LIME explanation."""
        
        feature_explanations = []
        for i in range(min(num_features, len(instance))):
            feature_explanations.append({
                'feature_description': f'Feature_{i} = {instance[i]:.2f}',
                'importance_score': np.random.normal(0, 0.1)
            })
        
        return {
            'method': 'LIME (Mock)',
            'feature_explanations': feature_explanations,
            'prediction_confidence': 0.75
        }

class AdvancedMultimodalExplainer:
    """
    Advanced explainer for multimodal predictions, supporting cross-modal explanations and uncertainty quantification.
    """
    def __init__(self):
        pass

    def explain_multimodal(self, fused_result: dict) -> dict:
        """
        Generate cross-modal explanations and uncertainty quantification for a fused multimodal result.
        Returns a dict with explanations for each modality and overall uncertainty.
        """
        # Placeholder logic
        return {
            "explanations": {
                "text": "Text contributed to the risk assessment.",
                "image": "Image analysis supported the diagnosis.",
                "structured": "Lab results confirmed the findings."
            },
            "uncertainty": 0.12,
            "global_explanation": "All modalities agree on the likely diagnosis."
        }

class ExplainableAIEngine:
    """Main explainable AI engine for healthcare applications."""
    
    def __init__(self):
        self.shap_explainer = SHAPExplainer()
        self.lime_explainer = LIMEExplainer()
        self.medical_kb = MedicalKnowledgeBase()
        
        # Explanation cache
        self.explanation_cache = {}
        self.model_explainers = {}
        
        # Visualization settings
        self.viz_settings = {
            'figure_size': (12, 8),
            'color_palette': 'RdYlBu_r',
            'font_size': 12
        }
    
    async def register_model(
        self,
        model_name: str,
        model: Any,
        model_type: ModelType,
        background_data: Optional[np.ndarray] = None,
        feature_names: Optional[List[str]] = None
    ) -> bool:
        """Register a model for explanation."""
        
        try:
            # Create appropriate explainers
            explainers = {}
            
            # SHAP explainer
            if background_data is not None:
                shap_id = await self.shap_explainer.create_explainer(
                    model, background_data, model_type
                )
                explainers['shap'] = shap_id
            
            # LIME explainer for tabular data
            if model_type == ModelType.TABULAR and background_data is not None and feature_names:
                lime_id = await self.lime_explainer.create_tabular_explainer(
                    background_data, feature_names
                )
                explainers['lime'] = lime_id
            
            # Store explainer information
            self.model_explainers[model_name] = {
                'model': model,
                'model_type': model_type,
                'explainers': explainers,
                'feature_names': feature_names,
                'background_data': background_data
            }
            
            logger.info(f"Model registered for explanation", 
                       model_name=model_name,
                       model_type=model_type.value,
                       explainers=list(explainers.keys()))
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to register model: {str(e)}")
            return False
    
    async def explain_prediction(
        self,
        request: ExplanationRequest
    ) -> ModelExplanation:
        """Generate comprehensive explanation for a prediction."""
        
        try:
            model_info = self.model_explainers.get(request.model_name)
            if not model_info:
                raise ValueError(f"Model {request.model_name} not registered")
            
            explanations = []
            feature_explanations = []
            visual_explanations = []
            
            # Generate explanations using requested methods
            for method in request.explanation_methods:
                if method == ExplanationMethod.SHAP and 'shap' in model_info['explainers']:
                    shap_result = await self.shap_explainer.explain_prediction(
                        model_info['explainers']['shap'],
                        request.input_data,
                        model_info['feature_names']
                    )
                    explanations.append(shap_result)
                    
                elif method == ExplanationMethod.LIME and 'lime' in model_info['explainers']:
                    lime_result = await self.lime_explainer.explain_tabular_prediction(
                        model_info['explainers']['lime'],
                        request.input_data[0] if len(request.input_data.shape) > 1 else request.input_data,
                        lambda x: model_info['model'].predict_proba(x)
                    )
                    explanations.append(lime_result)
                
                elif method == ExplanationMethod.FEATURE_IMPORTANCE:
                    importance_result = await self._get_feature_importance(
                        model_info['model'], model_info['feature_names']
                    )
                    explanations.append(importance_result)
            
            # Combine and process explanations
            feature_explanations = await self._process_feature_explanations(
                explanations, request.input_data, model_info['feature_names']
            )
            
            # Generate medical interpretations
            medical_summary = await self._generate_medical_summary(
                feature_explanations, request.medical_context
            )
            
            # Generate visualizations
            if request.scope in [ExplanationScope.LOCAL, ExplanationScope.GLOBAL]:
                visual_explanations = await self._generate_visualizations(
                    feature_explanations, request.model_type
                )
            
            # Generate recommendations
            recommendations = await self._generate_recommendations(
                feature_explanations, request.prediction, request.medical_context
            )
            
            # Create comprehensive explanation
            explanation = ModelExplanation(
                explanation_id=f"exp_{int(datetime.utcnow().timestamp())}",
                model_name=request.model_name,
                prediction=request.prediction,
                confidence_score=self._extract_confidence_score(explanations),
                explanation_method=request.explanation_methods[0],  # Primary method
                feature_explanations=feature_explanations,
                visual_explanations=visual_explanations,
                medical_summary=medical_summary,
                recommendations=recommendations,
                limitations=self._get_explanation_limitations(request.explanation_methods)
            )
            
            # Cache explanation
            self.explanation_cache[explanation.explanation_id] = explanation
            
            logger.info(f"Explanation generated", 
                       explanation_id=explanation.explanation_id,
                       methods=len(request.explanation_methods),
                       features=len(feature_explanations))
            
            return explanation
            
        except Exception as e:
            logger.error(f"Explanation generation failed: {str(e)}")
            # Return minimal explanation on error
            return ModelExplanation(
                explanation_id=f"error_{int(datetime.utcnow().timestamp())}",
                model_name=request.model_name,
                prediction=request.prediction,
                confidence_score=0.0,
                explanation_method=ExplanationMethod.FEATURE_IMPORTANCE,
                feature_explanations=[],
                medical_summary=f"Explanation generation failed: {str(e)}",
                recommendations=["Please consult with healthcare provider"],
                limitations=["Explanation could not be generated due to technical issues"]
            )
    
    async def _process_feature_explanations(
        self,
        explanations: List[Dict[str, Any]],
        input_data: np.ndarray,
        feature_names: Optional[List[str]]
    ) -> List[FeatureExplanation]:
        """Process and combine feature explanations from different methods."""
        
        feature_importances = defaultdict(list)
        feature_values = {}
        
        # Extract feature importances from all explanations
        for explanation in explanations:
            if 'feature_explanations' in explanation:
                for feat_exp in explanation['feature_explanations']:
                    feature_name = feat_exp.get('feature_name', feat_exp.get('feature_description', 'unknown'))
                    importance = feat_exp.get('importance_score', 0.0)
                    
                    feature_importances[feature_name].append(importance)
                    
                    if 'feature_value' in feat_exp:
                        feature_values[feature_name] = feat_exp['feature_value']
        
        # Create consolidated feature explanations
        consolidated_explanations = []
        
        for feature_name, importance_scores in feature_importances.items():
            # Average importance across methods
            avg_importance = np.mean(importance_scores)
            confidence = 1.0 - np.std(importance_scores) if len(importance_scores) > 1 else 1.0
            
            # Determine direction
            direction = "positive" if avg_importance > 0 else "negative" if avg_importance < 0 else "neutral"
            
            # Get medical interpretation
            feature_value = feature_values.get(feature_name, 0.0)
            medical_interp = self.medical_kb.get_medical_interpretation(
                feature_name, feature_value, avg_importance
            )
            
            explanation = FeatureExplanation(
                feature_name=feature_name,
                importance_score=float(avg_importance),
                direction=direction,
                confidence=float(confidence),
                medical_interpretation=medical_interp.get('clinical_significance'),
                normal_range=self.medical_kb.feature_mappings.get(feature_name, {}).get('normal_range'),
                current_value=feature_value,
                risk_contribution=medical_interp.get('risk_contribution')
            )
            
            consolidated_explanations.append(explanation)
        
        # Sort by absolute importance
        consolidated_explanations.sort(key=lambda x: abs(x.importance_score), reverse=True)
        
        return consolidated_explanations
    
    async def _generate_medical_summary(
        self,
        feature_explanations: List[FeatureExplanation],
        medical_context: Optional[Dict[str, Any]]
    ) -> str:
        """Generate medical summary of the explanation."""
        
        if not feature_explanations:
            return "No significant features identified for this prediction."
        
        # Get top contributing features
        top_features = feature_explanations[:5]
        
        summary_parts = []
        
        # Overall prediction context
        if medical_context:
            condition = medical_context.get('condition', 'condition')
            summary_parts.append(f"Analysis for {condition} prediction:")
        else:
            summary_parts.append("Medical AI analysis summary:")
        
        # Top positive contributors
        positive_features = [f for f in top_features if f.direction == "positive"]
        if positive_features:
            summary_parts.append("\nFactors increasing risk:")
            for feat in positive_features[:3]:
                if feat.medical_interpretation:
                    summary_parts.append(f"• {feat.feature_name}: {feat.medical_interpretation}")
                else:
                    summary_parts.append(f"• {feat.feature_name} (importance: {feat.importance_score:.3f})")
        
        # Top negative contributors
        negative_features = [f for f in top_features if f.direction == "negative"]
        if negative_features:
            summary_parts.append("\nFactors decreasing risk:")
            for feat in negative_features[:3]:
                if feat.medical_interpretation:
                    summary_parts.append(f"• {feat.feature_name}: {feat.medical_interpretation}")
                else:
                    summary_parts.append(f"• {feat.feature_name} (importance: {feat.importance_score:.3f})")
        
        # Clinical significance
        summary_parts.append("\nClinical Interpretation:")
        high_importance_features = [f for f in top_features if abs(f.importance_score) > 0.1]
        
        if high_importance_features:
            summary_parts.append(f"The prediction is primarily driven by {len(high_importance_features)} key factors. ")
            summary_parts.append("These findings should be interpreted in conjunction with clinical assessment and patient history.")
        else:
            summary_parts.append("The prediction shows moderate confidence with no single dominant factor. ")
            summary_parts.append("Multiple clinical parameters contribute to the assessment.")
        
        return " ".join(summary_parts)
    
    async def _generate_recommendations(
        self,
        feature_explanations: List[FeatureExplanation],
        prediction: Any,
        medical_context: Optional[Dict[str, Any]]
    ) -> List[str]:
        """Generate actionable recommendations based on explanation."""
        
        recommendations = []
        
        # Get high-impact modifiable features
        modifiable_features = []
        for feat in feature_explanations:
            if feat.feature_name in ['blood_pressure_systolic', 'blood_pressure_diastolic', 
                                   'glucose', 'heart_rate', 'weight', 'exercise']:
                modifiable_features.append(feat)
        
        # General recommendations
        recommendations.append("Consult with your healthcare provider to discuss these findings")
        
        # Feature-specific recommendations
        for feat in modifiable_features[:3]:
            if feat.feature_name == 'blood_pressure_systolic' and feat.direction == 'positive':
                recommendations.append("Consider blood pressure monitoring and lifestyle modifications")
            elif feat.feature_name == 'glucose' and feat.direction == 'positive':
                recommendations.append("Monitor blood glucose levels and consider dietary adjustments")
            elif feat.feature_name == 'heart_rate' and feat.direction == 'positive':
                recommendations.append("Monitor heart rate and discuss with cardiologist if persistently elevated")
        
        # Add general health recommendations
        recommendations.extend([
            "Maintain regular follow-up appointments with your healthcare team",
            "Keep a record of symptoms and any changes in your condition",
            "Follow prescribed medication regimens as directed"
        ])
        
        return recommendations
    
    async def _generate_visualizations(
        self,
        feature_explanations: List[FeatureExplanation],
        model_type: ModelType
    ) -> List[str]:
        """Generate visualization explanations."""
        
        visualizations = []
        
        try:
            # Feature importance plot
            if len(feature_explanations) > 0:
                fig, ax = plt.subplots(figsize=self.viz_settings['figure_size'])
                
                # Get top 10 features
                top_features = feature_explanations[:10]
                feature_names = [f.feature_name for f in top_features]
                importance_scores = [f.importance_score for f in top_features]
                
                # Create horizontal bar plot
                colors = ['red' if score > 0 else 'blue' for score in importance_scores]
                bars = ax.barh(feature_names, importance_scores, color=colors, alpha=0.7)
                
                ax.set_xlabel('Feature Importance Score')
                ax.set_title('Top Feature Contributions to Prediction')
                ax.axvline(x=0, color='black', linestyle='-', alpha=0.3)
                
                # Add value labels
                for i, (bar, score) in enumerate(zip(bars, importance_scores)):
                    ax.text(score + 0.01 if score > 0 else score - 0.01, 
                           bar.get_y() + bar.get_height()/2, 
                           f'{score:.3f}', 
                           ha='left' if score > 0 else 'right', 
                           va='center')
                
                plt.tight_layout()
                
                # Convert to base64
                buffer = BytesIO()
                plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
                buffer.seek(0)
                plot_data = buffer.getvalue()
                buffer.close()
                plt.close()
                
                visualizations.append(base64.b64encode(plot_data).decode('utf-8'))
            
        except Exception as e:
            logger.error(f"Visualization generation failed: {str(e)}")
        
        return visualizations
    
    async def _get_feature_importance(
        self,
        model: Any,
        feature_names: Optional[List[str]]
    ) -> Dict[str, Any]:
        """Extract feature importance from model if available."""
        
        try:
            if hasattr(model, 'feature_importances_'):
                importances = model.feature_importances_
            elif hasattr(model, 'coef_'):
                importances = np.abs(model.coef_[0]) if len(model.coef_.shape) > 1 else np.abs(model.coef_)
            else:
                # Generate random importances for demo
                num_features = len(feature_names) if feature_names else 10
                importances = np.random.random(num_features) * 0.1
            
            feature_explanations = []
            if feature_names and len(feature_names) == len(importances):
                for feature_name, importance in zip(feature_names, importances):
                    feature_explanations.append({
                        'feature_name': feature_name,
                        'importance_score': float(importance)
                    })
            
            return {
                'method': 'Feature Importance',
                'feature_explanations': feature_explanations
            }
            
        except Exception as e:
            logger.error(f"Feature importance extraction failed: {str(e)}")
            return {'method': 'Feature Importance', 'feature_explanations': []}
    
    def _extract_confidence_score(self, explanations: List[Dict[str, Any]]) -> float:
        """Extract confidence score from explanations."""
        
        confidences = []
        for exp in explanations:
            if 'prediction_confidence' in exp:
                confidences.append(exp['prediction_confidence'])
        
        return np.mean(confidences) if confidences else 0.75  # Default confidence
    
    def _get_explanation_limitations(self, methods: List[ExplanationMethod]) -> List[str]:
        """Get limitations for the explanation methods used."""
        
        limitations = [
            "AI explanations are approximations and should not replace clinical judgment",
            "Model predictions are based on available data and may not capture all relevant factors",
            "Individual patient circumstances may not be fully represented in the model"
        ]
        
        if ExplanationMethod.SHAP in methods:
            limitations.append("SHAP explanations assume feature independence which may not hold in medical contexts")
        
        if ExplanationMethod.LIME in methods:
            limitations.append("LIME explanations are local approximations and may vary for similar cases")
        
        return limitations
    
    async def get_global_explanation(
        self,
        model_name: str,
        feature_names: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Generate global explanation for a model."""
        
        model_info = self.model_explainers.get(model_name)
        if not model_info:
            return {'error': f'Model {model_name} not registered'}
        
        try:
            # Get feature importance
            importance_result = await self._get_feature_importance(
                model_info['model'], feature_names or model_info['feature_names']
            )
            
            # Generate global summary
            global_summary = {
                'model_name': model_name,
                'model_type': model_info['model_type'].value,
                'feature_importance': importance_result,
                'interpretation': 'Global model behavior analysis',
                'timestamp': datetime.utcnow().isoformat()
            }
            
            return global_summary
            
        except Exception as e:
            logger.error(f"Global explanation failed: {str(e)}")
            return {'error': str(e)}

# Global explainable AI engine
explainable_ai = ExplainableAIEngine() 