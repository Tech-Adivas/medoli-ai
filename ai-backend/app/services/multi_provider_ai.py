"""
Multi-Provider AI Service - Ensemble Methods for Increased Accuracy
Supports multiple AI providers with intelligent selection and consensus mechanisms
"""

import asyncio
import json
import time
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import structlog

# Core imports
import openai
import anthropic

# Optional imports for providers that might not be installed
try:
    import google.generativeai as genai
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False
    print("Warning: Google Generative AI library not available. Google provider will be disabled.")

try:
    import cohere
    COHERE_AVAILABLE = True
except ImportError:
    COHERE_AVAILABLE = False
    print("Warning: Cohere library not available. Cohere provider will be disabled.")

try:
    import mistralai
    from mistralai.client import MistralClient
    from mistralai.models.chat_completion import ChatMessage
    MISTRAL_AVAILABLE = True
except ImportError:
    MISTRAL_AVAILABLE = False
    print("Warning: Mistral AI library not available. Mistral provider will be disabled.")

try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False
    print("Warning: aiohttp library not available. Some features may be limited.")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    print("Warning: numpy library not available. Some features may be limited.")

from pydantic import BaseModel
import hashlib
import re

from app.core.config import settings

logger = structlog.get_logger()

class ModelProvider(Enum):
    """AI Model Providers"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    AZURE = "azure"
    COHERE = "cohere"
    MISTRAL = "mistral"
    FALLBACK = "fallback"

class ModelType(Enum):
    """AI Model Types"""
    CHAT = "chat"
    EMBEDDING = "embedding"
    IMAGE_ANALYSIS = "image_analysis"
    SPEECH_TO_TEXT = "speech_to_text"
    TEXT_TO_SPEECH = "text_to_speech"
    MEDICAL_ANALYSIS = "medical_analysis"
    SYMPTOM_ANALYSIS = "symptom_analysis"

class TaskCategory(Enum):
    """Task Categories for Provider Selection"""
    GENERAL_CHAT = "general_chat"
    MEDICAL_DIAGNOSIS = "medical_diagnosis"
    SYMPTOM_ANALYSIS = "symptom_analysis"
    IMAGE_ANALYSIS = "image_analysis"
    EMERGENCY = "emergency"
    NUTRITION = "nutrition"
    MENTAL_HEALTH = "mental_health"

@dataclass
class ModelConfig:
    """Model Configuration"""
    provider: ModelProvider
    model_name: str
    max_tokens: int = 1000
    temperature: float = 0.7
    timeout: int = 30
    retry_attempts: int = 3
    fallback_model: Optional[str] = None
    cost_per_1k_tokens: float = 0.0
    accuracy_score: float = 0.8
    latency_ms: float = 1000.0

@dataclass
class AIResponse:
    """Standardized AI Response"""
    content: str
    confidence: float
    model_used: str
    provider: str
    latency_ms: float
    tokens_used: Optional[int] = None
    cost_estimate: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    provider_rank: Optional[int] = None
    ensemble_score: Optional[float] = None

@dataclass
class EnsembleResponse:
    """Ensemble Response from Multiple Providers"""
    primary_response: AIResponse
    secondary_responses: List[AIResponse]
    consensus_score: float
    confidence_boost: float
    disagreement_detected: bool
    final_response: str
    provider_agreement: Dict[str, float]

class MultiProviderAIManager:
    """Manages multiple AI providers with ensemble methods for increased accuracy"""
    
    def __init__(self):
        self.clients: Dict[ModelProvider, Any] = {}
        self.model_configs: Dict[ModelType, List[ModelConfig]] = {}
        self.health_status: Dict[str, bool] = {}
        self.response_cache: Dict[str, AIResponse] = {}
        self.metrics: Dict[str, List[float]] = {
            "latency": [],
            "accuracy": [],
            "cost": [],
            "consensus_scores": []
        }
        self.initialized = False
        self.provider_rankings: Dict[TaskCategory, List[ModelProvider]] = {}
        self.ensemble_threshold = settings.ENSEMBLE_THRESHOLD
        
        # Initialize model configurations
        self._setup_model_configs()
        self._setup_provider_rankings()
    
    def _setup_model_configs(self):
        """Setup model configurations for multiple providers"""
        self.model_configs = {
            ModelType.CHAT: [
                ModelConfig(
                    provider=ModelProvider.OPENAI,
                    model_name=settings.PROVIDER_MODELS["openai"]["chat"],
                    cost_per_1k_tokens=0.03,
                    accuracy_score=0.92,
                    latency_ms=800
                ),
                ModelConfig(
                    provider=ModelProvider.ANTHROPIC,
                    model_name=settings.PROVIDER_MODELS["anthropic"]["chat"],
                    cost_per_1k_tokens=0.015,
                    accuracy_score=0.90,
                    latency_ms=1200
                ),
                ModelConfig(
                    provider=ModelProvider.GOOGLE,
                    model_name=settings.PROVIDER_MODELS["google"]["chat"],
                    cost_per_1k_tokens=0.01,
                    accuracy_score=0.88,
                    latency_ms=600
                )
            ],
            ModelType.MEDICAL_ANALYSIS: [
                ModelConfig(
                    provider=ModelProvider.OPENAI,
                    model_name=settings.PROVIDER_MODELS["openai"]["chat"],
                    temperature=0.3,
                    cost_per_1k_tokens=0.03,
                    accuracy_score=0.94,
                    latency_ms=1000
                ),
                ModelConfig(
                    provider=ModelProvider.ANTHROPIC,
                    model_name=settings.PROVIDER_MODELS["anthropic"]["chat"],
                    temperature=0.2,
                    cost_per_1k_tokens=0.015,
                    accuracy_score=0.93,
                    latency_ms=1200
                )
            ],
            ModelType.SYMPTOM_ANALYSIS: [
                ModelConfig(
                    provider=ModelProvider.OPENAI,
                    model_name=settings.PROVIDER_MODELS["openai"]["chat"],
                    temperature=0.4,
                    cost_per_1k_tokens=0.03,
                    accuracy_score=0.91,
                    latency_ms=900
                ),
                ModelConfig(
                    provider=ModelProvider.ANTHROPIC,
                    model_name=settings.PROVIDER_MODELS["anthropic"]["chat"],
                    temperature=0.3,
                    cost_per_1k_tokens=0.015,
                    accuracy_score=0.89,
                    latency_ms=1100
                )
            ],
            ModelType.IMAGE_ANALYSIS: [
                ModelConfig(
                    provider=ModelProvider.OPENAI,
                    model_name=settings.PROVIDER_MODELS["openai"]["vision"],
                    max_tokens=500,
                    temperature=0.3,
                    cost_per_1k_tokens=0.01,
                    accuracy_score=0.93,
                    latency_ms=1500
                )
            ]
        }
    
    def _setup_provider_rankings(self):
        """Setup provider rankings by task category"""
        self.provider_rankings = {
            TaskCategory.GENERAL_CHAT: [
                ModelProvider.OPENAI,
                ModelProvider.ANTHROPIC,
                ModelProvider.GOOGLE
            ],
            TaskCategory.MEDICAL_DIAGNOSIS: [
                ModelProvider.OPENAI,
                ModelProvider.ANTHROPIC
            ],
            TaskCategory.SYMPTOM_ANALYSIS: [
                ModelProvider.OPENAI,
                ModelProvider.ANTHROPIC
            ],
            TaskCategory.EMERGENCY: [
                ModelProvider.OPENAI,
                ModelProvider.ANTHROPIC,
                ModelProvider.FALLBACK
            ],
            TaskCategory.IMAGE_ANALYSIS: [
                ModelProvider.OPENAI
            ]
        }
    
    async def initialize(self):
        """Initialize all AI clients with health checks"""
        try:
            logger.info("Initializing Multi-Provider AI Manager")
            
            # Initialize fallback first (always available)
            self.clients[ModelProvider.FALLBACK] = self._create_fallback_client()
            self.health_status[ModelProvider.FALLBACK.value] = True
            
            # Initialize OpenAI
            if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "your_openai_api_key_here":
                self.clients[ModelProvider.OPENAI] = openai.AsyncOpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=settings.OPENAI_BASE_URL,
                    timeout=30.0
                )
                await self._test_client(ModelProvider.OPENAI)
                logger.info("OpenAI client initialized successfully")
            
            # Initialize Anthropic
            if settings.ANTHROPIC_API_KEY and settings.ANTHROPIC_API_KEY != "your_anthropic_api_key_here":
                self.clients[ModelProvider.ANTHROPIC] = anthropic.AsyncAnthropic(
                    api_key=settings.ANTHROPIC_API_KEY
                )
                await self._test_client(ModelProvider.ANTHROPIC)
                logger.info("Anthropic client initialized successfully")
            
            # Initialize Google (if available)
            if GOOGLE_AVAILABLE and settings.GOOGLE_API_KEY and settings.GOOGLE_API_KEY != "your_google_api_key_here":
                genai.configure(api_key=settings.GOOGLE_API_KEY)
                self.clients[ModelProvider.GOOGLE] = genai
                await self._test_client(ModelProvider.GOOGLE)
                logger.info("Google client initialized successfully")
            elif not GOOGLE_AVAILABLE:
                logger.warning("Google provider not available - library not installed")
            
            # Initialize Cohere (if available)
            if COHERE_AVAILABLE and settings.COHERE_API_KEY and settings.COHERE_API_KEY != "your_cohere_api_key_here":
                self.clients[ModelProvider.COHERE] = cohere.AsyncClient(settings.COHERE_API_KEY)
                await self._test_client(ModelProvider.COHERE)
                logger.info("Cohere client initialized successfully")
            elif not COHERE_AVAILABLE:
                logger.warning("Cohere provider not available - library not installed")
            
            # Initialize Mistral (if available)
            if MISTRAL_AVAILABLE and settings.MISTRAL_API_KEY and settings.MISTRAL_API_KEY != "your_mistral_api_key_here":
                self.clients[ModelProvider.MISTRAL] = MistralClient(api_key=settings.MISTRAL_API_KEY)
                await self._test_client(ModelProvider.MISTRAL)
                logger.info("Mistral client initialized successfully")
            elif not MISTRAL_AVAILABLE:
                logger.warning("Mistral provider not available - library not installed")
            
            self.initialized = True
            logger.info("Multi-Provider AI Manager initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize Multi-Provider AI Manager", error=str(e))
            # Ensure fallback is always available
            if ModelProvider.FALLBACK not in self.clients:
                self.clients[ModelProvider.FALLBACK] = self._create_fallback_client()
                self.health_status[ModelProvider.FALLBACK.value] = True
            self.initialized = True
    
    async def _test_client(self, provider: ModelProvider):
        """Test client connectivity"""
        try:
            if provider == ModelProvider.OPENAI:
                await self.clients[provider].models.list()
                self.health_status[provider.value] = True
            elif provider == ModelProvider.ANTHROPIC:
                await self.clients[provider].messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=10,
                    messages=[{"role": "user", "content": "test"}]
                )
                self.health_status[provider.value] = True
            elif provider == ModelProvider.GOOGLE and GOOGLE_AVAILABLE:
                model = self.clients[provider].GenerativeModel('gemini-pro')
                response = model.generate_content("test")
                self.health_status[provider.value] = True
            elif provider == ModelProvider.COHERE and COHERE_AVAILABLE:
                await self.clients[provider].generate(
                    model='command',
                    prompt='test',
                    max_tokens=10
                )
                self.health_status[provider.value] = True
            elif provider == ModelProvider.MISTRAL and MISTRAL_AVAILABLE:
                messages = [ChatMessage(role="user", content="test")]
                self.clients[provider].chat(
                    model="mistral-tiny",
                    messages=messages
                )
                self.health_status[provider.value] = True
            logger.info(f"{provider.value} client test successful")
        except Exception as e:
            logger.warning(f"{provider.value} client test failed", error=str(e))
            self.health_status[provider.value] = False
    
    def _create_fallback_client(self):
        """Create fallback client for offline mode"""
        return {
            "type": "fallback",
            "available": True,
            "responses": {
                "medical_emergency": "Please seek immediate medical attention. This is a critical situation that requires professional medical care.",
                "general_health": "For health concerns, please consult with a healthcare professional. I can provide general information but cannot diagnose medical conditions.",
                "nutrition": "For personalized nutrition advice, please consult with a registered dietitian or nutritionist.",
                "default": "I'm currently experiencing technical difficulties. Please try again later or contact support if this persists."
            }
        }
    
    async def generate_response(
        self,
        prompt: str,
        model_type: ModelType = ModelType.CHAT,
        context: Optional[Dict[str, Any]] = None,
        language: str = "en",
        user_id: Optional[str] = None,
        use_ensemble: Optional[bool] = None,
        task_category: Optional[TaskCategory] = None
    ) -> AIResponse:
        """Generate AI response using ensemble methods for increased accuracy"""
        if use_ensemble is None:
            use_ensemble = settings.ENABLE_ENSEMBLE_MODE
            
        start_time = time.time()
        
        try:
            # Check cache first
            cache_key = self._generate_cache_key(prompt, model_type, language, task_category)
            if cache_key in self.response_cache:
                cached_response = self.response_cache[cache_key]
                logger.info("Returning cached response", cache_key=cache_key)
                return cached_response
            
            # Determine task category if not provided
            if not task_category:
                task_category = self._classify_task(prompt, model_type)
            
            # Get available providers for this task
            available_configs = self._get_available_configs(model_type, task_category)
            
            if not available_configs:
                # Fallback to single provider
                return await self._generate_single_response(prompt, model_type, context, language, start_time)
            
            if use_ensemble and len(available_configs) > 1:
                # Use ensemble method
                ensemble_response = await self._generate_ensemble_response(
                    prompt, available_configs, model_type, context, language, task_category
                )
                return self._record_response(ensemble_response.primary_response, start_time, cache_key)
            else:
                # Use single best provider
                best_config = self._select_best_provider(available_configs, task_category)
                return await self._generate_single_response_with_config(
                    prompt, best_config, model_type, context, language, start_time, cache_key
                )
                
        except Exception as e:
            logger.error("Error generating response", error=str(e))
            return await self._generate_fallback_response(prompt, model_type, start_time)
    
    def _classify_task(self, prompt: str, model_type: ModelType) -> TaskCategory:
        """Classify the task type based on prompt content"""
        prompt_lower = prompt.lower()
        
        # Emergency detection (highest priority)
        emergency_keywords = ['emergency', 'urgent', 'critical', 'immediate', 'severe pain', 'chest pain', 'difficulty breathing', 'heart attack', 'stroke']
        if any(keyword in prompt_lower for keyword in emergency_keywords):
            return TaskCategory.EMERGENCY
        
        # Medical diagnosis
        diagnosis_keywords = ['diagnosis', 'diagnose', 'condition', 'disease', 'illness', 'medical condition', 'what is', 'what could be']
        if any(keyword in prompt_lower for keyword in diagnosis_keywords):
            return TaskCategory.MEDICAL_DIAGNOSIS
        
        # Symptom analysis
        symptom_keywords = ['symptoms', 'symptom', 'feeling', 'experiencing', 'pain', 'discomfort', 'tired', 'dizzy', 'nausea', 'headache']
        if any(keyword in prompt_lower for keyword in symptom_keywords):
            return TaskCategory.SYMPTOM_ANALYSIS
        
        # Image analysis
        if model_type == ModelType.IMAGE_ANALYSIS:
            return TaskCategory.IMAGE_ANALYSIS
        
        # Nutrition
        nutrition_keywords = ['nutrition', 'diet', 'food', 'eating', 'meal', 'calories', 'breakfast', 'lunch', 'dinner', 'snack']
        if any(keyword in prompt_lower for keyword in nutrition_keywords):
            return TaskCategory.NUTRITION
        
        return TaskCategory.GENERAL_CHAT
    
    def _get_available_configs(
        self,
        model_type: ModelType,
        task_category: TaskCategory
    ) -> List[ModelConfig]:
        """Get available model configurations for the task"""
        configs = self.model_configs.get(model_type, [])
        available_configs = []
        
        for config in configs:
            if self.health_status.get(config.provider.value, False):
                available_configs.append(config)
        
        # Sort by provider ranking for this task
        rankings = self.provider_rankings.get(task_category, [])
        available_configs.sort(
            key=lambda c: rankings.index(c.provider) if c.provider in rankings else len(rankings)
        )
        
        return available_configs
    
    def _select_best_provider(
        self,
        configs: List[ModelConfig],
        task_category: TaskCategory
    ) -> ModelConfig:
        """Select the best provider based on task category and performance"""
        if not configs:
            raise ValueError("No available providers")
        
        # For medical tasks, prioritize accuracy
        if task_category in [TaskCategory.MEDICAL_DIAGNOSIS, TaskCategory.SYMPTOM_ANALYSIS]:
            return max(configs, key=lambda c: c.accuracy_score)
        
        # For general tasks, balance accuracy and cost
        return max(configs, key=lambda c: c.accuracy_score / (c.cost_per_1k_tokens + 0.001))
    
    def _generate_cache_key(
        self,
        prompt: str,
        model_type: ModelType,
        language: str,
        task_category: Optional[TaskCategory] = None
    ) -> str:
        """Generate cache key for response caching"""
        key_data = f"{prompt}:{model_type.value}:{language}"
        if task_category:
            key_data += f":{task_category.value}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def _record_response(
        self,
        response: AIResponse,
        start_time: float,
        cache_key: Optional[str] = None
    ) -> AIResponse:
        """Record response metrics and cache if needed"""
        if cache_key:
            self.response_cache[cache_key] = response
        
        # Record metrics
        self.metrics["latency"].append(response.latency_ms)
        if response.cost_estimate:
            self.metrics["cost"].append(response.cost_estimate)
        
        # Convert provider enum to string for response
        response.provider = response.provider.value if isinstance(response.provider, ModelProvider) else str(response.provider)
        
        return response
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get health status of all providers"""
        return {
            "initialized": self.initialized,
            "total_providers": len(self.health_status),
            "available_providers": [p.value if isinstance(p, ModelProvider) else str(p) for p, status in self.health_status.items() if status],
            "unavailable_providers": [p.value if isinstance(p, ModelProvider) else str(p) for p, status in self.health_status.items() if not status],
            "ensemble_mode": settings.ENABLE_ENSEMBLE_MODE,
            "ensemble_threshold": self.ensemble_threshold
        }
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get performance metrics"""
        if NUMPY_AVAILABLE:
            avg_latency = np.mean(self.metrics["latency"]) if self.metrics["latency"] else 0
            avg_consensus = np.mean(self.metrics["consensus_scores"]) if self.metrics["consensus_scores"] else 0
        else:
            # Fallback calculation without numpy
            avg_latency = sum(self.metrics["latency"]) / len(self.metrics["latency"]) if self.metrics["latency"] else 0
            avg_consensus = sum(self.metrics["consensus_scores"]) / len(self.metrics["consensus_scores"]) if self.metrics["consensus_scores"] else 0
            
        return {
            "average_latency_ms": avg_latency,
            "total_responses": len(self.metrics["latency"]),
            "total_cost": sum(self.metrics["cost"]) if self.metrics["cost"] else 0,
            "average_consensus_score": avg_consensus
        }
    
    async def _generate_ensemble_response(
        self,
        prompt: str,
        configs: List[ModelConfig],
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str,
        task_category: TaskCategory
    ) -> EnsembleResponse:
        """Generate ensemble response from multiple providers"""
        tasks = []
        for config in configs[:settings.MAX_ENSEMBLE_PROVIDERS]:  # Use configured max providers
            task = self._call_provider_async(prompt, config, model_type, context, language)
            tasks.append(task)
        
        # Execute all providers concurrently
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter successful responses
        successful_responses = []
        for i, response in enumerate(responses):
            if isinstance(response, AIResponse):
                response.provider_rank = i + 1
                successful_responses.append(response)
        
        if not successful_responses:
            # All providers failed, use fallback
            fallback_response = await self._generate_fallback_response(prompt, model_type, time.time())
            return EnsembleResponse(
                primary_response=fallback_response,
                secondary_responses=[],
                consensus_score=0.0,
                confidence_boost=0.0,
                disagreement_detected=False,
                final_response=fallback_response.content,
                provider_agreement={}
            )
        
        # Analyze consensus and select best response
        primary_response = successful_responses[0]
        secondary_responses = successful_responses[1:]
        
        # Calculate consensus metrics
        consensus_score, confidence_boost, disagreement_detected = self._calculate_consensus(
            successful_responses, task_category
        )
        
        # Select final response based on consensus
        if consensus_score > self.ensemble_threshold:
            # High consensus - use weighted average
            final_response = self._weighted_consensus_response(successful_responses)
            primary_response.confidence = min(1.0, primary_response.confidence + confidence_boost)
        else:
            # Low consensus - use highest confidence response
            final_response = max(successful_responses, key=lambda r: r.confidence).content
            disagreement_detected = True
        
        primary_response.content = final_response
        primary_response.ensemble_score = consensus_score
        
        # Calculate provider agreement
        provider_agreement = self._calculate_provider_agreement(successful_responses)
        
        return EnsembleResponse(
            primary_response=primary_response,
            secondary_responses=secondary_responses,
            consensus_score=consensus_score,
            confidence_boost=confidence_boost,
            disagreement_detected=disagreement_detected,
            final_response=final_response,
            provider_agreement=provider_agreement
        )
    
    def _calculate_consensus(
        self,
        responses: List[AIResponse],
        task_category: TaskCategory
    ) -> Tuple[float, float, bool]:
        """Calculate consensus score, confidence boost, and disagreement detection"""
        if not responses:
            return 0.0, 0.0, True
        # Use Jaccard similarity for consensus
        texts = [r.content for r in responses]
        sets = [set(t.lower().split()) for t in texts]
        scores = []
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)):
                intersection = sets[i] & sets[j]
                union = sets[i] | sets[j]
                score = len(intersection) / len(union) if union else 0.0
                scores.append(score)
        if scores:
            if NUMPY_AVAILABLE:
                consensus_score = float(np.mean(scores))
            else:
                consensus_score = float(sum(scores) / len(scores))
        else:
            consensus_score = 1.0  # Only one response
        confidence_boost = 0.1 * consensus_score
        disagreement_detected = consensus_score < 0.5
        return consensus_score, confidence_boost, disagreement_detected
    
    def _weighted_consensus_response(self, responses: List[AIResponse]) -> str:
        """Generate weighted consensus response"""
        # Weight by confidence and provider accuracy
        weighted_responses = []
        total_weight = 0
        
        for response in responses:
            weight = response.confidence * 0.7 + 0.3  # Base weight of 0.3
            weighted_responses.append((response.content, weight))
            total_weight += weight
        
        if total_weight == 0:
            return responses[0].content
        
        # For now, return the highest confidence response
        # In a full implementation, this would use more sophisticated text fusion
        return max(responses, key=lambda r: r.confidence).content
    
    def _calculate_provider_agreement(self, responses: List[AIResponse]) -> Dict[str, float]:
        """Calculate agreement metrics between providers"""
        agreement = {}
        for response in responses:
            agreement[response.provider] = response.confidence
        return agreement
    
    async def _call_provider_async(
        self,
        prompt: str,
        config: ModelConfig,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str
    ) -> AIResponse:
        """Call a specific provider asynchronously"""
        try:
            if config.provider == ModelProvider.OPENAI:
                return await self._call_openai(prompt, config, model_type, context, language)
            elif config.provider == ModelProvider.ANTHROPIC:
                return await self._call_anthropic(prompt, config, model_type, context, language)
            elif config.provider == ModelProvider.GOOGLE:
                return await self._call_google(prompt, config, model_type, context, language)
            elif config.provider == ModelProvider.COHERE:
                return await self._call_cohere(prompt, config, model_type, context, language)
            elif config.provider == ModelProvider.MISTRAL:
                return await self._call_mistral(prompt, config, model_type, context, language)
            elif config.provider == ModelProvider.FALLBACK:
                logger.info("Calling fallback provider")
                return await self._call_fallback_provider(prompt, model_type, context)
            else:
                logger.warning(f"Unknown provider: {config.provider}, using fallback")
                return await self._call_fallback_provider(prompt, model_type, context)
        except Exception as e:
            provider_name = config.provider.value if isinstance(config.provider, ModelProvider) else str(config.provider)
            logger.error(f"Provider {provider_name} failed", error=str(e))
            # Don't re-raise the exception, just return fallback
            logger.info("Returning fallback response due to provider failure")
            return await self._call_fallback_provider(prompt, model_type, context)
    
    async def _call_openai(
        self,
        prompt: str,
        config: ModelConfig,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str
    ) -> AIResponse:
        """Call OpenAI API"""
        start_time = time.time()
        
        system_prompt = self._build_system_prompt(model_type, context, language)
        
        response = await self.clients[ModelProvider.OPENAI].chat.completions.create(
            model=config.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            max_tokens=config.max_tokens,
            temperature=config.temperature
        )
        
        content = response.choices[0].message.content
        latency_ms = (time.time() - start_time) * 1000
        
        return AIResponse(
            content=content,
            confidence=0.9,  # OpenAI typically high confidence
            model_used=config.model_name,
            provider=config.provider.value if isinstance(config.provider, ModelProvider) else str(config.provider),
            latency_ms=latency_ms,
            tokens_used=response.usage.total_tokens if response.usage else None,
            cost_estimate=self._estimate_cost(response.usage.total_tokens, config) if response.usage else None
        )
    
    async def _call_anthropic(
        self,
        prompt: str,
        config: ModelConfig,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str
    ) -> AIResponse:
        """Call Anthropic API"""
        start_time = time.time()
        
        system_prompt = self._build_system_prompt(model_type, context, language)
        
        response = await self.clients[ModelProvider.ANTHROPIC].messages.create(
            model=config.model_name,
            max_tokens=config.max_tokens,
            temperature=config.temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}]
        )
        
        content = response.content[0].text
        latency_ms = (time.time() - start_time) * 1000
        
        return AIResponse(
            content=content,
            confidence=0.88,  # Anthropic typically good confidence
            model_used=config.model_name,
            provider=config.provider.value if isinstance(config.provider, ModelProvider) else str(config.provider),
            latency_ms=latency_ms,
            tokens_used=response.usage.input_tokens + response.usage.output_tokens if response.usage else None,
            cost_estimate=self._estimate_cost(response.usage.input_tokens + response.usage.output_tokens, config) if response.usage else None
        )
    
    async def _call_google(
        self,
        prompt: str,
        config: ModelConfig,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str
    ) -> AIResponse:
        """Call Google AI API"""
        if not GOOGLE_AVAILABLE:
            raise ImportError("Google Generative AI library not available")
            
        start_time = time.time()
        
        system_prompt = self._build_system_prompt(model_type, context, language)
        full_prompt = f"{system_prompt}\n\nUser: {prompt}"
        
        model = self.clients[ModelProvider.GOOGLE].GenerativeModel(config.model_name)
        response = model.generate_content(full_prompt)
        
        content = response.text
        latency_ms = (time.time() - start_time) * 1000
        
        return AIResponse(
            content=content,
            confidence=0.85,  # Google typically good confidence
            model_used=config.model_name,
            provider=config.provider.value if isinstance(config.provider, ModelProvider) else str(config.provider),
            latency_ms=latency_ms,
            tokens_used=None,  # Google doesn't always provide token count
            cost_estimate=None
        )
    
    async def _call_cohere(
        self,
        prompt: str,
        config: ModelConfig,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str
    ) -> AIResponse:
        """Call Cohere API"""
        if not COHERE_AVAILABLE:
            raise ImportError("Cohere library not available")
            
        start_time = time.time()
        
        system_prompt = self._build_system_prompt(model_type, context, language)
        full_prompt = f"{system_prompt}\n\nUser: {prompt}"
        
        response = await self.clients[ModelProvider.COHERE].generate(
            model=config.model_name,
            prompt=full_prompt,
            max_tokens=config.max_tokens,
            temperature=config.temperature
        )
        
        content = response.generations[0].text
        latency_ms = (time.time() - start_time) * 1000
        
        return AIResponse(
            content=content,
            confidence=0.83,  # Cohere typically good confidence
            model_used=config.model_name,
            provider=config.provider.value if isinstance(config.provider, ModelProvider) else str(config.provider),
            latency_ms=latency_ms,
            tokens_used=None,
            cost_estimate=None
        )
    
    async def _call_mistral(
        self,
        prompt: str,
        config: ModelConfig,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str
    ) -> AIResponse:
        """Call Mistral API"""
        if not MISTRAL_AVAILABLE:
            raise ImportError("Mistral AI library not available")
            
        start_time = time.time()
        
        system_prompt = self._build_system_prompt(model_type, context, language)
        
        messages = [
            ChatMessage(role="system", content=system_prompt),
            ChatMessage(role="user", content=prompt)
        ]
        
        response = self.clients[ModelProvider.MISTRAL].chat(
            model=config.model_name,
            messages=messages,
            max_tokens=config.max_tokens,
            temperature=config.temperature
        )
        
        content = response.choices[0].message.content
        latency_ms = (time.time() - start_time) * 1000
        
        return AIResponse(
            content=content,
            confidence=0.86,  # Mistral typically good confidence
            model_used=config.model_name,
            provider=config.provider.value if isinstance(config.provider, ModelProvider) else str(config.provider),
            latency_ms=latency_ms,
            tokens_used=None,
            cost_estimate=None
        )
    
    async def _call_fallback_provider(
        self,
        prompt: str,
        model_type: ModelType,
        context: Optional[Dict[str, Any]]
    ) -> AIResponse:
        """Call fallback provider"""
        try:
            logger.info("Starting fallback provider call")
            start_time = time.time()
            
            # Check if fallback client exists
            if ModelProvider.FALLBACK not in self.clients:
                logger.error("Fallback client not found")
                raise Exception("Fallback client not initialized")
            
            fallback_client = self.clients[ModelProvider.FALLBACK]
            logger.info(f"Fallback client type: {type(fallback_client)}")
            
            # Simple keyword-based response
            prompt_lower = prompt.lower()
            
            if any(word in prompt_lower for word in ['emergency', 'urgent', 'critical']):
                content = fallback_client["responses"]["medical_emergency"]
            elif any(word in prompt_lower for word in ['nutrition', 'diet', 'food']):
                content = fallback_client["responses"]["nutrition"]
            elif any(word in prompt_lower for word in ['health', 'medical', 'symptom']):
                content = fallback_client["responses"]["general_health"]
            else:
                content = fallback_client["responses"]["default"]
            
            latency_ms = (time.time() - start_time) * 1000
            
            # Debug logging
            logger.info(f"Fallback response created with provider='fallback' (string)")
            
            response = AIResponse(
                content=content,
                confidence=0.5,  # Low confidence for fallback
                model_used="fallback",
                provider="fallback",  # Always a string
                latency_ms=latency_ms,
                tokens_used=None,
                cost_estimate=0.0
            )
            
            # Double-check provider is string
            if not isinstance(response.provider, str):
                response.provider = "fallback"
                logger.warning("Fixed provider field to be string")
            
            logger.info("Fallback provider call completed successfully")
            return response
            
        except Exception as e:
            logger.error(f"Fallback provider failed: {e}")
            # Create a basic fallback response even if the client fails
            return AIResponse(
                content="I'm currently experiencing technical difficulties. Please try again later or contact support if this persists.",
                confidence=0.3,
                model_used="fallback",
                provider="fallback",
                latency_ms=100,
                tokens_used=None,
                cost_estimate=0.0
            )
    
    async def _generate_single_response(
        self,
        prompt: str,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str,
        start_time: float
    ) -> AIResponse:
        """Generate response using single provider"""
        config = ModelConfig(
            provider=ModelProvider.FALLBACK,
            model_name="fallback",
            temperature=0.7
        )
        response = await self._generate_single_response_with_config(
            prompt, config, model_type, context, language, start_time
        )
        # Ensure provider is always a string
        if hasattr(response, 'provider') and not isinstance(response.provider, str):
            response.provider = str(response.provider.value) if hasattr(response.provider, 'value') else str(response.provider)
        return response
    
    async def _generate_single_response_with_config(
        self,
        prompt: str,
        config: ModelConfig,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str,
        start_time: float,
        cache_key: Optional[str] = None
    ) -> AIResponse:
        """Generate response using specific config"""
        response = await self._call_provider_async(prompt, config, model_type, context, language)
        # Ensure provider is always a string
        if hasattr(response, 'provider') and not isinstance(response.provider, str):
            response.provider = str(response.provider.value) if hasattr(response.provider, 'value') else str(response.provider)
        return self._record_response(response, start_time, cache_key)
    
    async def _generate_fallback_response(
        self,
        prompt: str,
        model_type: ModelType,
        start_time: float
    ) -> AIResponse:
        """Generate fallback response when all providers fail"""
        return await self._call_fallback_provider(prompt, model_type, None)
    
    def _build_system_prompt(
        self,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str
    ) -> str:
        """Build system prompt based on model type and context"""
        base_prompt = "You are Medora AI, a healthcare assistant. Provide accurate, helpful, and safe medical information."
        
        if model_type == ModelType.MEDICAL_ANALYSIS:
            base_prompt += " Focus on medical analysis and provide evidence-based recommendations."
        elif model_type == ModelType.SYMPTOM_ANALYSIS:
            base_prompt += " Analyze symptoms carefully and suggest appropriate next steps."
        elif model_type == ModelType.IMAGE_ANALYSIS:
            base_prompt += " Analyze medical images and provide detailed observations."
        
        if context and context.get('user_medical_history'):
            base_prompt += f" Consider user's medical history: {context['user_medical_history']}"
        
        if language != "en":
            base_prompt += f" Respond in {language} language."
        
        base_prompt += " Always prioritize patient safety and recommend professional medical consultation when appropriate."
        
        return base_prompt
    
    def _estimate_cost(self, tokens: int, config: ModelConfig) -> float:
        """Estimate cost based on tokens and model"""
        return (tokens / 1000) * config.cost_per_1k_tokens

    def _extract_medical_terms(self, responses: List[AIResponse]) -> List[str]:
        """Extract medical terms from responses for similarity calculation"""
        medical_terms = []
        medical_patterns = [
            r'\b(?:diabetes|hypertension|cardiac|respiratory|neurological|oncology|pediatric|geriatric)\b',
            r'\b(?:symptoms|diagnosis|treatment|medication|prescription|dosage|side effects)\b',
            r'\b(?:emergency|urgent|critical|severe|mild|moderate)\b',
            r'\b(?:consult|refer|specialist|primary care|emergency room|hospital)\b'
        ]
        
        for response in responses:
            for pattern in medical_patterns:
                terms = re.findall(pattern, response.content.lower())
                medical_terms.extend(terms)
        
        return list(set(medical_terms))

# Global instance
multi_provider_ai_manager = MultiProviderAIManager() 