"""
Medical AI Service
Handles medical image analysis, symptom detection, and nutrition suggestions
"""

import asyncio
import base64
import io
from typing import Dict, List, Any, Optional
from datetime import datetime
import structlog

import cv2
import numpy as np
from PIL import Image
import torch
import torchvision.transforms as transforms
from transformers import AutoImageProcessor, AutoModelForImageClassification
import openai
import anthropic

from app.core.config import settings
from app.models.medical import MedicalAnalysis, SymptomAnalysis, NutritionSuggestion
from app.services.compliance_audit import ComplianceAuditService

logger = structlog.get_logger()

class MedicalAIService:
    """Medical AI Service for image analysis and symptom detection"""
    
    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
        self.image_models = {}
        self.symptom_models = {}
        self.nutrition_models = {}
        self.initialized = False
        
        # Medical image analysis models
        self.medical_models = {
            "xray": {
                "model_name": "microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224",
                "processor": None,
                "model": None
            },
            "ecg": {
                "model_name": "cardiology-ai/ecg-classifier",
                "processor": None,
                "model": None
            },
            "ultrasound": {
                "model_name": "ultrasound-ai/ultrasound-classifier",
                "processor": None,
                "model": None
            }
        }
        
        # Symptom detection models for different languages
        self.symptom_models = {
            "en": "medical-ai/symptom-detector-en",
            "hi": "medical-ai/symptom-detector-hi",
            "ta": "medical-ai/symptom-detector-ta",
            "te": "medical-ai/symptom-detector-te",
            "bn": "medical-ai/symptom-detector-bn",
            "mr": "medical-ai/symptom-detector-mr",
            "gu": "medical-ai/symptom-detector-gu",
            "kn": "medical-ai/symptom-detector-kn",
            "ml": "medical-ai/symptom-detector-ml",
            "pa": "medical-ai/symptom-detector-pa",
            "or": "medical-ai/symptom-detector-or",
            "as": "medical-ai/symptom-detector-as"
        }
    
    async def initialize(self):
        """Initialize medical AI models"""
        try:
            logger.info("Initializing Medical AI Service")
            
            # Initialize AI clients
            self.openai_client = openai.AsyncOpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_BASE_URL
            )
            
            self.anthropic_client = anthropic.AsyncAnthropic(
                api_key=settings.ANTHROPIC_API_KEY
            )
            
            # Load medical image models
            await self._load_medical_models()
            
            # Load symptom detection models
            await self._load_symptom_models()
            
            # Load nutrition models
            await self._load_nutrition_models()
            
            self.initialized = True
            logger.info("Medical AI Service initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize Medical AI Service", error=str(e))
            raise
    
    async def _load_medical_models(self):
        """Load medical image analysis models"""
        try:
            for model_type, config in self.medical_models.items():
                logger.info(f"Loading {model_type} model")
                
                # Load processor and model
                processor = AutoImageProcessor.from_pretrained(config["model_name"])
                model = AutoModelForImageClassification.from_pretrained(config["model_name"])
                
                config["processor"] = processor
                config["model"] = model
                
                logger.info(f"{model_type} model loaded successfully")
                
        except Exception as e:
            logger.error("Failed to load medical models", error=str(e))
    
    async def _load_symptom_models(self):
        """Load symptom detection models"""
        try:
            for language, model_name in self.symptom_models.items():
                logger.info(f"Loading symptom model for {language}")
                
                # Load model for each language
                processor = AutoImageProcessor.from_pretrained(model_name)
                model = AutoModelForImageClassification.from_pretrained(model_name)
                
                self.symptom_models[language] = {
                    "processor": processor,
                    "model": model
                }
                
        except Exception as e:
            logger.error("Failed to load symptom models", error=str(e))
    
    async def _load_nutrition_models(self):
        """Load nutrition suggestion models"""
        try:
            # Load nutrition models for different dietary requirements
            nutrition_model_names = [
                "nutrition-ai/diabetes-diet",
                "nutrition-ai/heart-healthy",
                "nutrition-ai/weight-management",
                "nutrition-ai/pregnancy-nutrition",
                "nutrition-ai/elderly-nutrition"
            ]
            
            for model_name in nutrition_model_names:
                logger.info(f"Loading nutrition model: {model_name}")
                
                processor = AutoImageProcessor.from_pretrained(model_name)
                model = AutoModelForImageClassification.from_pretrained(model_name)
                
                self.nutrition_models[model_name] = {
                    "processor": processor,
                    "model": model
                }
                
        except Exception as e:
            logger.error("Failed to load nutrition models", error=str(e))
    
    async def analyze_medical_image(
        self, 
        image_data: str, 
        image_type: str, 
        user_id: str
    ) -> MedicalAnalysis:
        """Analyze medical image using AI"""
        try:
            # Decode base64 image
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            # Preprocess image
            processed_image = await self._preprocess_medical_image(image, image_type)
            
            # Get model for image type
            model_config = self.medical_models.get(image_type.lower())
            if not model_config:
                raise ValueError(f"Unsupported image type: {image_type}")
            
            # Analyze image
            analysis_result = await self._analyze_image_with_model(
                processed_image, 
                model_config, 
                image_type
            )
            
            # Get AI explanation
            ai_explanation = await self._get_ai_explanation(
                analysis_result, 
                image_type, 
                user_id
            )
            
            # Create medical analysis object
            medical_analysis = MedicalAnalysis(
                image_type=image_type,
                analysis_result=analysis_result,
                ai_explanation=ai_explanation,
                confidence_score=analysis_result.get("confidence", 0.0),
                severity_level=analysis_result.get("severity", "normal"),
                recommendations=analysis_result.get("recommendations", []),
                timestamp=datetime.utcnow(),
                user_id=user_id
            )
            
            return medical_analysis
            
        except Exception as e:
            logger.error("Medical image analysis failed", error=str(e))
            raise
    
    async def _preprocess_medical_image(self, image: Image.Image, image_type: str) -> torch.Tensor:
        """Preprocess medical image for AI analysis"""
        try:
            # Convert to RGB if needed
            if image.mode != "RGB":
                image = image.convert("RGB")
            
            # Resize image
            image = image.resize((224, 224))
            
            # Convert to tensor
            transform = transforms.Compose([
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
            ])
            
            tensor = transform(image)
            return tensor.unsqueeze(0)  # Add batch dimension
            
        except Exception as e:
            logger.error("Image preprocessing failed", error=str(e))
            raise
    
    async def _analyze_image_with_model(
        self, 
        image_tensor: torch.Tensor, 
        model_config: Dict, 
        image_type: str
    ) -> Dict[str, Any]:
        """Analyze image using specific model"""
        try:
            model = model_config["model"]
            processor = model_config["processor"]
            
            # Process image with model
            with torch.no_grad():
                outputs = model(image_tensor)
                probabilities = torch.softmax(outputs.logits, dim=1)
                
                # Get top predictions
                top_probs, top_indices = torch.topk(probabilities, k=3)
                
                # Get class labels
                class_labels = model.config.id2label
                
                # Build result
                result = {
                    "predictions": [],
                    "confidence": float(top_probs[0][0]),
                    "severity": "normal",
                    "recommendations": []
                }
                
                for i in range(len(top_indices[0])):
                    label_id = top_indices[0][i].item()
                    probability = top_probs[0][i].item()
                    label = class_labels.get(label_id, f"class_{label_id}")
                    
                    result["predictions"].append({
                        "label": label,
                        "probability": probability
                    })
                
                # Determine severity based on predictions
                result["severity"] = self._determine_severity(result["predictions"], image_type)
                
                # Generate recommendations
                result["recommendations"] = self._generate_recommendations(
                    result["predictions"], 
                    result["severity"], 
                    image_type
                )
                
                return result
                
        except Exception as e:
            logger.error("Image analysis failed", error=str(e))
            raise
    
    def _determine_severity(self, predictions: List[Dict], image_type: str) -> str:
        """Determine severity level based on predictions"""
        try:
            # Define severity thresholds for different image types
            severity_thresholds = {
                "xray": {
                    "critical": ["pneumonia", "tuberculosis", "lung_cancer", "pneumothorax"],
                    "severe": ["bronchitis", "pleural_effusion", "atelectasis"],
                    "moderate": ["normal", "mild_inflammation"]
                },
                "ecg": {
                    "critical": ["myocardial_infarction", "ventricular_fibrillation", "complete_heart_block"],
                    "severe": ["atrial_fibrillation", "bundle_branch_block", "tachycardia"],
                    "moderate": ["normal", "sinus_bradycardia", "premature_beats"]
                },
                "ultrasound": {
                    "critical": ["tumor", "aneurysm", "organ_failure"],
                    "severe": ["inflammation", "fluid_accumulation", "structural_abnormality"],
                    "moderate": ["normal", "mild_enlargement"]
                }
            }
            
            thresholds = severity_thresholds.get(image_type.lower(), {})
            
            for prediction in predictions:
                label = prediction["label"].lower()
                probability = prediction["probability"]
                
                # Check critical conditions
                if label in thresholds.get("critical", []) and probability > 0.7:
                    return "critical"
                
                # Check severe conditions
                if label in thresholds.get("severe", []) and probability > 0.6:
                    return "severe"
                
                # Check moderate conditions
                if label in thresholds.get("moderate", []) and probability > 0.5:
                    return "moderate"
            
            return "normal"
            
        except Exception as e:
            logger.error("Severity determination failed", error=str(e))
            return "normal"
    
    def _generate_recommendations(
        self, 
        predictions: List[Dict], 
        severity: str, 
        image_type: str
    ) -> List[str]:
        """Generate recommendations based on analysis"""
        try:
            recommendations = []
            
            if severity == "critical":
                recommendations.extend([
                    "Seek immediate emergency medical attention",
                    "Contact emergency services immediately",
                    "Do not delay treatment"
                ])
            elif severity == "severe":
                recommendations.extend([
                    "Consult a doctor within 24 hours",
                    "Monitor symptoms closely",
                    "Avoid strenuous activities"
                ])
            elif severity == "moderate":
                recommendations.extend([
                    "Schedule a doctor appointment soon",
                    "Continue monitoring symptoms",
                    "Follow up with healthcare provider"
                ])
            else:
                recommendations.extend([
                    "Continue regular health monitoring",
                    "Maintain healthy lifestyle",
                    "Schedule routine checkup"
                ])
            
            return recommendations
            
        except Exception as e:
            logger.error("Recommendation generation failed", error=str(e))
            return ["Consult healthcare provider for proper evaluation"]
    
    async def _get_ai_explanation(
        self, 
        analysis_result: Dict, 
        image_type: str, 
        user_id: str
    ) -> str:
        """Get AI explanation of medical analysis"""
        try:
            prompt = f"""
            You are a medical AI assistant explaining {image_type.upper()} analysis results.
            
            Analysis Results:
            - Predictions: {analysis_result.get('predictions', [])}
            - Confidence: {analysis_result.get('confidence', 0.0)}
            - Severity: {analysis_result.get('severity', 'normal')}
            
            Please provide a clear, compassionate explanation of these results in simple language.
            Remember:
            1. Be empathetic and reassuring
            2. Use simple medical terms
            3. Explain what the results mean
            4. Emphasize the importance of consulting healthcare professionals
            5. Do not provide definitive diagnoses
            
            Provide the explanation in a helpful, supportive tone.
            """
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error("AI explanation generation failed", error=str(e))
            return "Please consult a healthcare professional for proper interpretation of these results."
    
    async def analyze_symptoms(
        self, 
        symptoms: str, 
        language: str, 
        user_id: str
    ) -> SymptomAnalysis:
        """Analyze symptoms using AI"""
        try:
            # Get symptom model for language
            symptom_model = self.symptom_models.get(language)
            if not symptom_model:
                # Fallback to English model
                symptom_model = self.symptom_models.get("en")
            
            # Analyze symptoms with AI
            analysis_result = await self._analyze_symptoms_with_ai(
                symptoms, 
                language, 
                symptom_model
            )
            
            # Get AI explanation
            ai_explanation = await self._get_symptom_explanation(
                symptoms, 
                analysis_result, 
                language
            )
            
            # Create symptom analysis object
            symptom_analysis = SymptomAnalysis(
                symptoms=symptoms,
                analysis_result=analysis_result,
                ai_explanation=ai_explanation,
                confidence_score=analysis_result.get("confidence", 0.0),
                severity_level=analysis_result.get("severity", "normal"),
                possible_conditions=analysis_result.get("possible_conditions", []),
                recommendations=analysis_result.get("recommendations", []),
                language=language,
                timestamp=datetime.utcnow(),
                user_id=user_id
            )
            
            return symptom_analysis
            
        except Exception as e:
            logger.error("Symptom analysis failed", error=str(e))
            raise
    
    async def _analyze_symptoms_with_ai(
        self, 
        symptoms: str, 
        language: str, 
        model_config: Dict
    ) -> Dict[str, Any]:
        """Analyze symptoms using AI model"""
        try:
            # Use AI to analyze symptoms
            prompt = f"""
            Analyze these symptoms: "{symptoms}"
            Language: {language}
            
            Please provide:
            1. Possible conditions (with confidence levels)
            2. Severity assessment (normal, mild, moderate, severe, critical)
            3. Urgency level (routine, soon, urgent, emergency)
            4. Recommended actions
            5. When to seek medical attention
            
            Format as JSON with keys: possible_conditions, severity, urgency, recommendations, confidence
            """
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.3
            )
            
            # Parse JSON response
            import json
            result = json.loads(response.choices[0].message.content)
            
            return result
            
        except Exception as e:
            logger.error("AI symptom analysis failed", error=str(e))
            return {
                "possible_conditions": [],
                "severity": "normal",
                "urgency": "routine",
                "recommendations": ["Consult healthcare provider"],
                "confidence": 0.5
            }
    
    async def _get_symptom_explanation(
        self, 
        symptoms: str, 
        analysis_result: Dict, 
        language: str
    ) -> str:
        """Get AI explanation of symptom analysis"""
        try:
            prompt = f"""
            Explain this symptom analysis in {language}:
            
            Symptoms: {symptoms}
            Analysis: {analysis_result}
            
            Provide a clear, compassionate explanation that:
            1. Acknowledges the patient's concerns
            2. Explains possible causes in simple terms
            3. Provides guidance on next steps
            4. Emphasizes when to seek medical attention
            5. Is culturally appropriate for Indian context
            
            Keep the explanation supportive and informative.
            """
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error("Symptom explanation generation failed", error=str(e))
            return "Please consult a healthcare professional for proper evaluation of your symptoms."
    
    async def get_nutrition_suggestions(
        self, 
        user_profile: Dict[str, Any], 
        language: str, 
        user_id: str
    ) -> NutritionSuggestion:
        """Get AI-powered nutrition suggestions"""
        try:
            # Analyze user profile for nutrition needs
            nutrition_analysis = await self._analyze_nutrition_needs(
                user_profile, 
                language
            )
            
            # Get personalized nutrition plan
            nutrition_plan = await self._generate_nutrition_plan(
                nutrition_analysis, 
                language
            )
            
            # Create nutrition suggestion object
            nutrition_suggestion = NutritionSuggestion(
                user_profile=user_profile,
                nutrition_analysis=nutrition_analysis,
                nutrition_plan=nutrition_plan,
                recommendations=nutrition_plan.get("recommendations", []),
                meal_suggestions=nutrition_plan.get("meals", []),
                language=language,
                timestamp=datetime.utcnow(),
                user_id=user_id
            )
            
            return nutrition_suggestion
            
        except Exception as e:
            logger.error("Nutrition suggestions failed", error=str(e))
            raise
    
    async def _analyze_nutrition_needs(
        self, 
        user_profile: Dict[str, Any], 
        language: str
    ) -> Dict[str, Any]:
        """Analyze user's nutrition needs"""
        try:
            prompt = f"""
            Analyze nutrition needs for this user profile:
            {user_profile}
            
            Language: {language}
            
            Consider:
            1. Age, gender, weight, height
            2. Health conditions (diabetes, hypertension, etc.)
            3. Dietary restrictions (vegetarian, allergies, etc.)
            4. Activity level
            5. Cultural preferences
            6. Local food availability
            
            Provide analysis in JSON format with:
            - calorie_needs
            - macronutrient_ratios
            - micronutrient_focus
            - dietary_restrictions
            - health_considerations
            """
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
                temperature=0.3
            )
            
            import json
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error("Nutrition needs analysis failed", error=str(e))
            return {
                "calorie_needs": 2000,
                "macronutrient_ratios": {"protein": 0.2, "carbs": 0.5, "fat": 0.3},
                "micronutrient_focus": ["vitamin_d", "iron", "calcium"],
                "dietary_restrictions": [],
                "health_considerations": []
            }
    
    async def _generate_nutrition_plan(
        self, 
        nutrition_analysis: Dict[str, Any], 
        language: str
    ) -> Dict[str, Any]:
        """Generate personalized nutrition plan"""
        try:
            prompt = f"""
            Generate a personalized nutrition plan based on this analysis:
            {nutrition_analysis}
            
            Language: {language}
            
            Provide:
            1. Daily meal plan (breakfast, lunch, dinner, snacks)
            2. Local food recommendations
            3. Affordable meal options
            4. Cultural considerations
            5. Health-focused recommendations
            
            Format as JSON with:
            - meals (daily meal plan)
            - recommendations (general advice)
            - local_foods (locally available options)
            - budget_tips (affordable alternatives)
            """
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=600,
                temperature=0.7
            )
            
            import json
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error("Nutrition plan generation failed", error=str(e))
            return {
                "meals": [],
                "recommendations": ["Consult a nutritionist for personalized advice"],
                "local_foods": [],
                "budget_tips": []
            } 