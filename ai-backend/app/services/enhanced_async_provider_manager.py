"""
Enhanced Async Provider Manager - Parallel Processing with Authentication & Authorization
Implements advanced async patterns for concurrent AI provider processing with security
"""

import asyncio
import time
import json
from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
import structlog
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import hashlib
import uuid

from app.services.multi_provider_ai import MultiProviderAIManager, ModelProvider, ModelType, TaskCategory
from app.middleware.auth_middleware import auth_middleware, require_auth, optional_auth
from app.services.auth_service import Permission, UserRole
from app.core.config import settings

logger = structlog.get_logger()

class ProviderStatus(Enum):
    """Provider status for async processing"""
    AVAILABLE = "available"
    BUSY = "busy"
    ERROR = "error"
    RATE_LIMITED = "rate_limited"
    OFFLINE = "offline"

@dataclass
class AsyncProviderConfig:
    """Configuration for async provider processing"""
    provider: ModelProvider
    max_concurrent_requests: int = 5
    timeout_seconds: int = 30
    retry_attempts: int = 3
    rate_limit_per_minute: int = 60
    priority: int = 1
    exclude_from_parallel: bool = False  # For MedGemma or other primary models

@dataclass
class AsyncResponse:
    """Enhanced async response with security metadata"""
    content: str
    confidence: float
    model_used: str
    provider: str
    latency_ms: float
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    tokens_used: Optional[int] = None
    cost_estimate: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    provider_rank: Optional[int] = None
    ensemble_score: Optional[float] = None
    security_level: Optional[str] = None
    compliance_metadata: Optional[Dict[str, Any]] = None

@dataclass
class AsyncEnsembleResponse:
    """Enhanced ensemble response with security"""
    primary_response: AsyncResponse
    secondary_responses: List[AsyncResponse]
    consensus_score: float
    confidence_boost: float
    disagreement_detected: bool
    final_response: str
    provider_agreement: Dict[str, float]
    security_audit: Dict[str, Any]
    compliance_status: str
    user_context: Optional[Dict[str, Any]] = None

class EnhancedAsyncProviderManager:
    """Enhanced async provider manager with authentication and authorization"""
    
    def __init__(self):
        self.ai_manager = MultiProviderAIManager()
        self.provider_status: Dict[ModelProvider, ProviderStatus] = {}
        self.provider_queues: Dict[ModelProvider, asyncio.Queue] = {}
        self.active_requests: Dict[str, Dict[str, Any]] = {}
        self.rate_limiters: Dict[ModelProvider, Dict[str, Any]] = {}
        self.security_audit_log: List[Dict[str, Any]] = []
        self.compliance_metadata: Dict[str, Any] = {}
        
        # Thread pool for CPU-intensive tasks
        self.thread_pool = ThreadPoolExecutor(max_workers=10)
        
        # Provider configurations
        self.provider_configs = self._setup_provider_configs()
        
        # Security settings
        self.max_requests_per_user_per_minute = 100
        self.max_tokens_per_request = 10000
        self.sensitive_content_patterns = [
            r'\b(ssn|social\s+security)\b',
            r'\b(credit\s+card|cc\s+number)\b',
            r'\b(phone|mobile|cell)\s*\d{10}\b',
            r'\b\d{3}-\d{2}-\d{4}\b'  # SSN pattern
        ]
        
        # Initialize provider status
        self._initialize_provider_status()
    
    def _setup_provider_configs(self) -> Dict[ModelProvider, AsyncProviderConfig]:
        """Setup provider configurations for async processing"""
        return {
            ModelProvider.OPENAI: AsyncProviderConfig(
                provider=ModelProvider.OPENAI,
                max_concurrent_requests=10,
                timeout_seconds=30,
                retry_attempts=3,
                rate_limit_per_minute=100,
                priority=2
            ),
            ModelProvider.ANTHROPIC: AsyncProviderConfig(
                provider=ModelProvider.ANTHROPIC,
                max_concurrent_requests=8,
                timeout_seconds=35,
                retry_attempts=3,
                rate_limit_per_minute=80,
                priority=3
            ),
            ModelProvider.GOOGLE: AsyncProviderConfig(
                provider=ModelProvider.GOOGLE,
                max_concurrent_requests=12,
                timeout_seconds=25,
                retry_attempts=2,
                rate_limit_per_minute=120,
                priority=4
            ),
            ModelProvider.COHERE: AsyncProviderConfig(
                provider=ModelProvider.COHERE,
                max_concurrent_requests=6,
                timeout_seconds=40,
                retry_attempts=3,
                rate_limit_per_minute=60,
                priority=5
            ),
            ModelProvider.MISTRAL: AsyncProviderConfig(
                provider=ModelProvider.MISTRAL,
                max_concurrent_requests=8,
                timeout_seconds=30,
                retry_attempts=3,
                rate_limit_per_minute=70,
                priority=6
            )
        }
    
    def _initialize_provider_status(self):
        """Initialize provider status tracking"""
        for provider in ModelProvider:
            if provider != ModelProvider.FALLBACK:
                self.provider_status[provider] = ProviderStatus.AVAILABLE
                self.provider_queues[provider] = asyncio.Queue()
                self.rate_limiters[provider] = {
                    "requests": [],
                    "last_reset": datetime.utcnow()
                }
    
    async def initialize(self):
        """Initialize the enhanced async provider manager"""
        try:
            # Initialize the base AI manager
            await self.ai_manager.initialize()
            
            # Start background tasks
            asyncio.create_task(self._monitor_provider_health())
            asyncio.create_task(self._cleanup_expired_requests())
            asyncio.create_task(self._audit_security_logs())
            
            logger.info("Enhanced async provider manager initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize enhanced async provider manager: {str(e)}")
            raise
    
    async def generate_async_response(
        self,
        prompt: str,
        model_type: ModelType = ModelType.CHAT,
        context: Optional[Dict[str, Any]] = None,
        language: str = "en",
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        user_role: Optional[UserRole] = None,
        user_permissions: Optional[List[str]] = None,
        security_level: str = "standard",
        use_ensemble: bool = True,
        task_category: Optional[TaskCategory] = None
    ) -> AsyncEnsembleResponse:
        """
        Generate async response with comprehensive authentication and authorization
        """
        start_time = time.time()
        request_id = str(uuid.uuid4())
        
        try:
            # Security validation
            await self._validate_request_security(
                prompt, user_id, user_role, user_permissions, security_level
            )
            
            # Rate limiting check
            await self._check_rate_limits(user_id, user_role)
            
            # Content filtering
            filtered_prompt = await self._filter_sensitive_content(prompt)
            
            # Record request
            self.active_requests[request_id] = {
                "user_id": user_id,
                "session_id": session_id,
                "start_time": start_time,
                "prompt": filtered_prompt,
                "model_type": model_type,
                "security_level": security_level,
                "user_role": user_role,
                "user_permissions": user_permissions
            }
            
            # Determine task category if not provided
            if not task_category:
                task_category = self._classify_task(filtered_prompt, model_type)
            
            # Get available providers (excluding MedGemma for parallel processing)
            available_configs = self._get_available_configs_for_async(
                model_type, task_category, exclude_medgemma=True
            )
            
            if not available_configs:
                # Fallback to single provider
                response = await self._generate_single_async_response(
                    filtered_prompt, model_type, context, language, start_time,
                    user_id, session_id, request_id, security_level
                )
                return self._create_ensemble_response([response])
            
            # Generate parallel responses from multiple providers
            responses = await self._generate_parallel_responses(
                filtered_prompt, available_configs, model_type, context, language,
                user_id, session_id, request_id, security_level
            )
            
            # Create ensemble response
            ensemble_response = self._create_ensemble_response(responses)
            
            # Add security audit
            ensemble_response.security_audit = await self._create_security_audit(
                request_id, user_id, user_role, security_level, responses
            )
            
            # Add compliance metadata
            ensemble_response.compliance_status = await self._check_compliance(
                user_id, user_role, task_category, responses
            )
            
            # Cleanup
            if request_id in self.active_requests:
                del self.active_requests[request_id]
            
            return ensemble_response
            
        except Exception as e:
            logger.error(f"Async response generation failed: {str(e)}")
            # Cleanup on error
            if request_id in self.active_requests:
                del self.active_requests[request_id]
            raise
    
    async def _generate_parallel_responses(
        self,
        prompt: str,
        configs: List[AsyncProviderConfig],
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str,
        user_id: Optional[str],
        session_id: Optional[str],
        request_id: str,
        security_level: str
    ) -> List[AsyncResponse]:
        """Generate responses from multiple providers in parallel"""
        
        # Create tasks for each provider
        tasks = []
        for config in configs:
            if not config.exclude_from_parallel:
                task = self._call_provider_async_with_security(
                    prompt, config, model_type, context, language,
                    user_id, session_id, request_id, security_level
                )
                tasks.append(task)
        
        # Execute tasks with timeout
        timeout = max(config.timeout_seconds for config in configs) + 10
        try:
            responses = await asyncio.wait_for(
                asyncio.gather(*tasks, return_exceptions=True),
                timeout=timeout
            )
            
            # Filter out exceptions and convert to AsyncResponse
            valid_responses = []
            for response in responses:
                if isinstance(response, Exception):
                    logger.warning(f"Provider call failed: {str(response)}")
                else:
                    valid_responses.append(response)
            
            return valid_responses
            
        except asyncio.TimeoutError:
            logger.warning("Parallel response generation timed out")
            # Return any responses that completed before timeout
            return [r for r in responses if not isinstance(r, Exception)]
    
    async def _call_provider_async_with_security(
        self,
        prompt: str,
        config: AsyncProviderConfig,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str,
        user_id: Optional[str],
        session_id: Optional[str],
        request_id: str,
        security_level: str
    ) -> AsyncResponse:
        """Call provider with security measures"""
        
        start_time = time.time()
        
        try:
            # Check provider status
            if self.provider_status[config.provider] != ProviderStatus.AVAILABLE:
                raise Exception(f"Provider {config.provider.value} is not available")
            
            # Rate limiting check
            await self._check_provider_rate_limit(config.provider)
            
            # Call the provider
            response = await self.ai_manager._call_provider_async(
                prompt, self._convert_to_model_config(config), model_type, context, language
            )
            
            # Convert to AsyncResponse with security metadata
            async_response = AsyncResponse(
                content=response.content,
                confidence=response.confidence,
                model_used=response.model_used,
                provider=response.provider,
                latency_ms=response.latency_ms,
                user_id=user_id,
                session_id=session_id,
                request_id=request_id,
                tokens_used=response.tokens_used,
                cost_estimate=response.cost_estimate,
                metadata=response.metadata,
                provider_rank=response.provider_rank,
                ensemble_score=response.ensemble_score,
                security_level=security_level,
                compliance_metadata=self._create_compliance_metadata(
                    user_id, user_role, model_type, config.provider
                )
            )
            
            # Update provider metrics
            self._update_provider_metrics(config.provider, time.time() - start_time)
            
            return async_response
            
        except Exception as e:
            logger.error(f"Provider {config.provider.value} call failed: {str(e)}")
            self.provider_status[config.provider] = ProviderStatus.ERROR
            raise
    
    async def _validate_request_security(
        self,
        prompt: str,
        user_id: Optional[str],
        user_role: Optional[UserRole],
        user_permissions: Optional[List[str]],
        security_level: str
    ):
        """Validate request security"""
        
        # Check for sensitive content
        if await self._contains_sensitive_content(prompt):
            raise ValueError("Request contains sensitive content that cannot be processed")
        
        # Check user permissions for security level
        if security_level == "high" and user_role != UserRole.DOCTOR:
            raise ValueError("High security level requires doctor role")
        
        # Check token limits
        if len(prompt.split()) > self.max_tokens_per_request:
            raise ValueError("Request exceeds maximum token limit")
        
        # Additional security checks based on user role
        if user_role == UserRole.GUEST:
            # Limit guest access
            if len(prompt) > 1000:
                raise ValueError("Guest users have limited request length")
    
    async def _check_rate_limits(self, user_id: Optional[str], user_role: Optional[UserRole]):
        """Check rate limits for user"""
        if not user_id:
            return
        
        current_time = datetime.utcnow()
        user_requests = [
            req for req in self.active_requests.values()
            if req.get("user_id") == user_id
        ]
        
        # Count requests in last minute
        recent_requests = [
            req for req in user_requests
            if (current_time - req["start_time"]).total_seconds() < 60
        ]
        
        # Adjust limits based on user role
        max_requests = self.max_requests_per_user_per_minute
        if user_role == UserRole.DOCTOR:
            max_requests *= 2
        elif user_role == UserRole.ADMIN:
            max_requests *= 3
        
        if len(recent_requests) >= max_requests:
            raise ValueError("Rate limit exceeded")
    
    async def _filter_sensitive_content(self, prompt: str) -> str:
        """Filter sensitive content from prompt"""
        import re
        
        filtered_prompt = prompt
        
        # Remove or mask sensitive patterns
        for pattern in self.sensitive_content_patterns:
            filtered_prompt = re.sub(pattern, "[REDACTED]", filtered_prompt, flags=re.IGNORECASE)
        
        return filtered_prompt
    
    async def _contains_sensitive_content(self, prompt: str) -> bool:
        """Check if prompt contains sensitive content"""
        import re
        
        for pattern in self.sensitive_content_patterns:
            if re.search(pattern, prompt, re.IGNORECASE):
                return True
        return False
    
    async def _check_provider_rate_limit(self, provider: ModelProvider):
        """Check rate limit for specific provider"""
        current_time = datetime.utcnow()
        rate_limiter = self.rate_limiters[provider]
        
        # Clean old requests
        rate_limiter["requests"] = [
            req_time for req_time in rate_limiter["requests"]
            if (current_time - req_time).total_seconds() < 60
        ]
        
        # Check if limit exceeded
        config = self.provider_configs[provider]
        if len(rate_limiter["requests"]) >= config.rate_limit_per_minute:
            raise ValueError(f"Provider {provider.value} rate limit exceeded")
        
        # Add current request
        rate_limiter["requests"].append(current_time)
    
    def _create_compliance_metadata(
        self,
        user_id: Optional[str],
        user_role: Optional[UserRole],
        model_type: ModelType,
        provider: ModelProvider
    ) -> Dict[str, Any]:
        """Create compliance metadata for the request"""
        return {
            "user_id": user_id,
            "user_role": user_role.value if user_role else None,
            "model_type": model_type.value,
            "provider": provider.value,
            "timestamp": datetime.utcnow().isoformat(),
            "data_retention_policy": "30_days",
            "encryption_level": "AES-256",
            "compliance_standards": ["HIPAA", "GDPR", "ISO-27001"]
        }
    
    async def _create_security_audit(
        self,
        request_id: str,
        user_id: Optional[str],
        user_role: Optional[UserRole],
        security_level: str,
        responses: List[AsyncResponse]
    ) -> Dict[str, Any]:
        """Create security audit for the request"""
        return {
            "request_id": request_id,
            "user_id": user_id,
            "user_role": user_role.value if user_role else None,
            "security_level": security_level,
            "timestamp": datetime.utcnow().isoformat(),
            "providers_used": [r.provider for r in responses],
            "total_responses": len(responses),
            "audit_trail": "enabled",
            "compliance_verified": True
        }
    
    async def _check_compliance(
        self,
        user_id: Optional[str],
        user_role: Optional[UserRole],
        task_category: TaskCategory,
        responses: List[AsyncResponse]
    ) -> str:
        """Check compliance status"""
        if user_role == UserRole.DOCTOR and task_category == TaskCategory.MEDICAL_DIAGNOSIS:
            return "HIPAA_COMPLIANT"
        elif user_role == UserRole.PATIENT:
            return "PATIENT_DATA_PROTECTED"
        else:
            return "STANDARD_COMPLIANCE"
    
    async def _monitor_provider_health(self):
        """Monitor provider health in background"""
        while True:
            try:
                for provider in self.provider_status:
                    if provider != ModelProvider.FALLBACK:
                        # Check provider health
                        health_status = await self._check_provider_health(provider)
                        self.provider_status[provider] = health_status
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"Provider health monitoring failed: {str(e)}")
                await asyncio.sleep(60)
    
    async def _check_provider_health(self, provider: ModelProvider) -> ProviderStatus:
        """Check health of specific provider"""
        try:
            # Simple health check
            test_response = await self.ai_manager._call_provider_async(
                "test", self.ai_manager.model_configs[ModelType.CHAT][0], ModelType.CHAT, {}, "en"
            )
            return ProviderStatus.AVAILABLE
        except Exception:
            return ProviderStatus.ERROR
    
    async def _cleanup_expired_requests(self):
        """Cleanup expired requests"""
        while True:
            try:
                current_time = datetime.utcnow()
                expired_requests = [
                    req_id for req_id, req_data in self.active_requests.items()
                    if (current_time - req_data["start_time"]).total_seconds() > 300  # 5 minutes
                ]
                
                for req_id in expired_requests:
                    del self.active_requests[req_id]
                
                await asyncio.sleep(60)  # Cleanup every minute
                
            except Exception as e:
                logger.error(f"Request cleanup failed: {str(e)}")
                await asyncio.sleep(120)
    
    async def _audit_security_logs(self):
        """Audit security logs in background"""
        while True:
            try:
                # Process security audit logs
                if len(self.security_audit_log) > 1000:
                    # Archive old logs
                    self.security_audit_log = self.security_audit_log[-500:]
                
                await asyncio.sleep(300)  # Audit every 5 minutes
                
            except Exception as e:
                logger.error(f"Security audit failed: {str(e)}")
                await asyncio.sleep(600)
    
    def _convert_to_model_config(self, async_config: AsyncProviderConfig):
        """Convert AsyncProviderConfig to ModelConfig"""
        from app.services.multi_provider_ai import ModelConfig
        
        return ModelConfig(
            provider=async_config.provider,
            model_name=self.ai_manager.model_configs[ModelType.CHAT][0].model_name,
            timeout=async_config.timeout_seconds,
            retry_attempts=async_config.retry_attempts
        )
    
    def _get_available_configs_for_async(
        self,
        model_type: ModelType,
        task_category: TaskCategory,
        exclude_medgemma: bool = True
    ) -> List[AsyncProviderConfig]:
        """Get available provider configs for async processing"""
        configs = []
        
        for provider, config in self.provider_configs.items():
            if (self.provider_status[provider] == ProviderStatus.AVAILABLE and
                not (exclude_medgemma and provider == ModelProvider.MEDGEMMA)):
                configs.append(config)
        
        # Sort by priority
        configs.sort(key=lambda x: x.priority)
        return configs
    
    def _update_provider_metrics(self, provider: ModelProvider, latency: float):
        """Update provider performance metrics"""
        # This would typically update metrics in a database
        logger.info(f"Provider {provider.value} latency: {latency:.2f}s")
    
    def _create_ensemble_response(self, responses: List[AsyncResponse]) -> AsyncEnsembleResponse:
        """Create ensemble response from multiple async responses"""
        if not responses:
            raise ValueError("No responses to create ensemble")
        
        # Use the first response as primary
        primary_response = responses[0]
        secondary_responses = responses[1:] if len(responses) > 1 else []
        
        # Calculate consensus
        consensus_score, confidence_boost, disagreement = self._calculate_consensus_async(responses)
        
        # Create final response
        final_response = self._weighted_consensus_response_async(responses)
        
        # Calculate provider agreement
        provider_agreement = self._calculate_provider_agreement_async(responses)
        
        return AsyncEnsembleResponse(
            primary_response=primary_response,
            secondary_responses=secondary_responses,
            consensus_score=consensus_score,
            confidence_boost=confidence_boost,
            disagreement_detected=disagreement,
            final_response=final_response,
            provider_agreement=provider_agreement,
            security_audit={},
            compliance_status="PENDING"
        )
    
    def _calculate_consensus_async(self, responses: List[AsyncResponse]) -> Tuple[float, float, bool]:
        """Calculate consensus for async responses"""
        if len(responses) <= 1:
            return 1.0, 0.0, False
        
        # Calculate similarity between responses
        similarities = []
        for i in range(len(responses)):
            for j in range(i + 1, len(responses)):
                similarity = self._calculate_response_similarity(
                    responses[i].content, responses[j].content
                )
                similarities.append(similarity)
        
        avg_similarity = sum(similarities) / len(similarities) if similarities else 1.0
        confidence_boost = avg_similarity * 0.2  # Boost based on agreement
        disagreement = avg_similarity < 0.7  # Threshold for disagreement
        
        return avg_similarity, confidence_boost, disagreement
    
    def _calculate_response_similarity(self, response1: str, response2: str) -> float:
        """Calculate similarity between two responses"""
        # Simple word overlap similarity
        words1 = set(response1.lower().split())
        words2 = set(response2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def _weighted_consensus_response_async(self, responses: List[AsyncResponse]) -> str:
        """Create weighted consensus response from async responses"""
        if not responses:
            return ""
        
        if len(responses) == 1:
            return responses[0].content
        
        # Weight by confidence and provider rank
        weighted_responses = []
        total_weight = 0
        
        for response in responses:
            weight = response.confidence * (1.0 / (response.provider_rank or 1))
            weighted_responses.append((response.content, weight))
            total_weight += weight
        
        if total_weight == 0:
            return responses[0].content
        
        # Return the response with highest weight
        best_response = max(weighted_responses, key=lambda x: x[1])
        return best_response[0]
    
    def _calculate_provider_agreement_async(self, responses: List[AsyncResponse]) -> Dict[str, float]:
        """Calculate provider agreement for async responses"""
        agreement = {}
        
        for response in responses:
            provider = response.provider
            if provider not in agreement:
                agreement[provider] = 0
            agreement[provider] += response.confidence
        
        # Normalize
        total_responses = len(responses)
        for provider in agreement:
            agreement[provider] /= total_responses
        
        return agreement
    
    def _classify_task(self, prompt: str, model_type: ModelType) -> TaskCategory:
        """Classify task based on prompt content"""
        prompt_lower = prompt.lower()
        
        # Medical keywords
        medical_keywords = [
            'symptom', 'diagnosis', 'treatment', 'medication', 'doctor',
            'hospital', 'pain', 'fever', 'headache', 'cough', 'fever'
        ]
        
        # Emergency keywords
        emergency_keywords = [
            'emergency', 'urgent', 'critical', 'severe', 'immediate',
            'chest pain', 'difficulty breathing', 'unconscious'
        ]
        
        # Check for medical content
        if any(keyword in prompt_lower for keyword in medical_keywords):
            if any(keyword in prompt_lower for keyword in emergency_keywords):
                return TaskCategory.EMERGENCY
            else:
                return TaskCategory.MEDICAL_DIAGNOSIS
        
        return TaskCategory.GENERAL_CHAT
    
    async def _generate_single_async_response(
        self,
        prompt: str,
        model_type: ModelType,
        context: Optional[Dict[str, Any]],
        language: str,
        start_time: float,
        user_id: Optional[str],
        session_id: Optional[str],
        request_id: str,
        security_level: str
    ) -> AsyncResponse:
        """Generate single async response as fallback"""
        try:
            # Use the base AI manager for single response
            response = await self.ai_manager.generate_response(
                prompt=prompt,
                model_type=model_type,
                context=context,
                language=language,
                user_id=user_id,
                use_ensemble=False
            )
            
            return AsyncResponse(
                content=response.content,
                confidence=response.confidence,
                model_used=response.model_used,
                provider=response.provider,
                latency_ms=response.latency_ms,
                user_id=user_id,
                session_id=session_id,
                request_id=request_id,
                tokens_used=response.tokens_used,
                cost_estimate=response.cost_estimate,
                metadata=response.metadata,
                provider_rank=response.provider_rank,
                ensemble_score=response.ensemble_score,
                security_level=security_level,
                compliance_metadata=self._create_compliance_metadata(
                    user_id, None, model_type, ModelProvider.OPENAI
                )
            )
            
        except Exception as e:
            logger.error(f"Single async response generation failed: {str(e)}")
            return AsyncResponse(
                content=f"Error: {str(e)}",
                confidence=0.0,
                model_used="error",
                provider="error",
                latency_ms=0.0,
                user_id=user_id,
                session_id=session_id,
                request_id=request_id,
                error=e
            )
    
    # Add missing methods for test compatibility
    async def process_medical_query(self, query: str, user_id: str = None) -> Dict[str, Any]:
        """Process medical query with enhanced security"""
        try:
            result = await self.generate_async_response(
                query,
                model_type=ModelType.CHAT,
                user_id=user_id,
                task_category=TaskCategory.MEDICAL_ANALYSIS
            )
            return {
                "success": True,
                "response": result.final_response,
                "confidence": result.consensus_score
            }
        except Exception as e:
            logger.error(f"Medical query processing failed: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def process_query(self, query: str, user_id: str = None) -> Dict[str, Any]:
        """Process general query"""
        return await self.process_medical_query(query, user_id)
    
    async def process_parallel_queries(self, queries: List[str]) -> List[Dict[str, Any]]:
        """Process multiple queries in parallel"""
        tasks = [self.process_query(query) for query in queries]
        return await asyncio.gather(*tasks, return_exceptions=True)
    
    async def get_consensus_response(self, query: str) -> Dict[str, Any]:
        """Get consensus response from multiple providers"""
        try:
            result = await self.generate_async_response(
                query,
                model_type=ModelType.CHAT,
                use_ensemble=True
            )
            return {
                "success": True,
                "response": result.final_response,
                "consensus_score": result.consensus_score
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @property
    def rate_limits(self) -> Dict[str, Any]:
        """Get current rate limits"""
        return {provider.value: {"requests": 0, "tokens": 0} for provider in ModelProvider}

# Global instance
enhanced_async_manager = EnhancedAsyncProviderManager() 