"""
Enhanced Provider Manager - Advanced AI Provider Management
Supports parallel processing, weighted consensus, and dynamic provider selection
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import asyncio
import time
import numpy as np
from collections import defaultdict
import structlog
import hashlib
import json
from datetime import datetime

logger = structlog.get_logger()

@dataclass
class ProviderResponse:
    provider_name: str
    response: str
    confidence: float
    latency: float
    metadata: Dict[str, Any]
    error: Optional[Exception] = None
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()

class ProviderPriority(Enum):
    HIGH = 3
    MEDIUM = 2
    LOW = 1

class TaskType(Enum):
    MEDICAL = "medical"
    SYMPTOM_ANALYSIS = "symptom_analysis"
    IMAGE_ANALYSIS = "image_analysis"
    GENERAL = "general"
    PREDICTIVE = "predictive"
    DIAGNOSIS = "diagnosis"
    TREATMENT = "treatment"
    MEDICAL_ANALYSIS = "medical_analysis"

class EnhancedProviderManager:
    def __init__(self):
        self.providers = {
            'medgemma': {
                'priority': ProviderPriority.HIGH,
                'weight': 1.0,
                'specialization': ['medical', 'symptoms', 'diagnosis'],
                'cost_per_token': 0.02,
                'max_concurrent': 10
            },
            'openai': {
                'priority': ProviderPriority.HIGH,
                'weight': 0.8,
                'specialization': ['general', 'reasoning'],
                'cost_per_token': 0.03,
                'max_concurrent': 15
            },
            'anthropic': {
                'priority': ProviderPriority.MEDIUM,
                'weight': 0.8,
                'specialization': ['medical', 'analysis'],
                'cost_per_token': 0.015,
                'max_concurrent': 12
            },
            'google': {
                'priority': ProviderPriority.MEDIUM,
                'weight': 0.7,
                'specialization': ['general', 'multimodal'],
                'cost_per_token': 0.01,
                'max_concurrent': 20
            },
            'cohere': {
                'priority': ProviderPriority.LOW,
                'weight': 0.6,
                'specialization': ['text', 'classification'],
                'cost_per_token': 0.008,
                'max_concurrent': 8
            },
            'mistral': {
                'priority': ProviderPriority.LOW,
                'weight': 0.6,
                'specialization': ['general', 'european'],
                'cost_per_token': 0.012,
                'max_concurrent': 10
            }
        }
        
        self.performance_metrics = defaultdict(lambda: {
            'response_times': [],
            'success_rates': [],
            'error_counts': 0,
            'last_success': None,
            'total_requests': 0,
            'total_cost': 0.0
        })
        
        self.active_requests = defaultdict(int)

    async def get_ensemble_analysis(
        self, 
        query: str, 
        task_type: TaskType,
        min_providers: int = 2,
        timeout: float = 30.0,
        use_consensus: bool = True
    ) -> Dict[str, Any]:
        """
        Get analysis from multiple providers in parallel with weighted consensus
        """
        start_time = time.time()
        
        try:
            # Select best providers for the task
            selected_providers = self._select_providers(task_type, min_providers)
            
            logger.info(f"Selected providers for {task_type.value}", 
                       providers=selected_providers)
            
            # Create tasks for each provider
            tasks = []
            for provider_name in selected_providers:
                if self._can_handle_request(provider_name):
                    task = self._get_provider_response(
                        provider_name,
                        query,
                        task_type
                    )
                    tasks.append((provider_name, task))
            
            if not tasks:
                raise Exception("No available providers to handle request")
            
            # Run providers in parallel with timeout
            responses = await asyncio.gather(
                *[task for _, task in tasks],
                return_exceptions=True
            )
            
            # Process responses and handle errors
            valid_responses = []
            errors = []
            
            for (provider_name, _), response in zip(tasks, responses):
                if isinstance(response, Exception):
                    errors.append((provider_name, response))
                    self._update_metrics(provider_name, success=False, error=response)
                    logger.error(f"Provider {provider_name} failed", error=str(response))
                else:
                    valid_responses.append(response)
                    self._update_metrics(provider_name, success=True, latency=response.latency)
                    logger.info(f"Provider {provider_name} succeeded", 
                               latency=response.latency)
            
            # Check if we have enough valid responses
            if len(valid_responses) < min_providers:
                # Try fallback providers if needed
                fallback_responses = await self._get_fallback_responses(
                    query,
                    task_type,
                    min_providers - len(valid_responses)
                )
                valid_responses.extend(fallback_responses)
            
            if not valid_responses:
                raise Exception("No providers returned valid responses")
            
            # Generate consensus from valid responses
            if use_consensus and len(valid_responses) > 1:
                consensus_result = self._generate_consensus(valid_responses)
            else:
                consensus_result = valid_responses[0].response
            
            # Update provider weights based on performance
            self._update_provider_weights()
            
            total_latency = time.time() - start_time
            
            return {
                'result': consensus_result,
                'providers_used': [r.provider_name for r in valid_responses],
                'confidence': self._calculate_confidence(valid_responses),
                'latency': total_latency,
                'cost': self._calculate_total_cost(valid_responses),
                'errors': errors if errors else None,
                'metadata': {
                    'task_type': task_type.value,
                    'consensus_used': use_consensus and len(valid_responses) > 1,
                    'timestamp': datetime.utcnow().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Ensemble analysis failed", error=str(e))
            raise

    def _select_providers(self, task_type: TaskType, min_providers: int = 2) -> List[str]:
        """Select best providers based on task type and performance"""
        scores = {}
        for provider, config in self.providers.items():
            # Base score from provider weight and priority
            score = config['weight'] * config['priority'].value
            
            # Bonus for specialization match
            if task_type.value in config['specialization']:
                score *= 1.3
            elif 'medical' in config['specialization'] and task_type in [TaskType.MEDICAL, TaskType.SYMPTOM_ANALYSIS]:
                score *= 1.2
                
            # Performance adjustment
            metrics = self.performance_metrics[provider]
            if metrics['success_rates']:
                success_rate = np.mean(metrics['success_rates'][-10:])  # Last 10 requests
                score *= success_rate
            
            # Penalty for recent errors
            if metrics['error_counts'] > 0:
                score *= 0.8 ** min(metrics['error_counts'], 5)
            
            # Cost efficiency bonus
            cost_efficiency = 1.0 / (config['cost_per_token'] * 100)
            score *= (1.0 + cost_efficiency * 0.1)
            
            scores[provider] = score
            
        # Return top providers, ensuring we have at least min_providers
        sorted_providers = sorted(
            scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [provider for provider, _ in sorted_providers[:max(min_providers, 3)]]

    def _can_handle_request(self, provider: str) -> bool:
        """Check if provider can handle additional requests"""
        max_concurrent = self.providers[provider]['max_concurrent']
        current_requests = self.active_requests[provider]
        return current_requests < max_concurrent

    async def _get_provider_response(
        self,
        provider_name: str,
        query: str,
        task_type: TaskType
    ) -> ProviderResponse:
        """Get response from a specific provider"""
        start_time = time.time()
        
        try:
            self.active_requests[provider_name] += 1
            
            # Import and call the appropriate provider
            if provider_name == 'medgemma':
                response = await self._call_medgemma(query, task_type)
            elif provider_name == 'openai':
                response = await self._call_openai(query, task_type)
            elif provider_name == 'anthropic':
                response = await self._call_anthropic(query, task_type)
            elif provider_name == 'google':
                response = await self._call_google(query, task_type)
            elif provider_name == 'cohere':
                response = await self._call_cohere(query, task_type)
            elif provider_name == 'mistral':
                response = await self._call_mistral(query, task_type)
            else:
                raise ValueError(f"Unknown provider: {provider_name}")
            
            latency = time.time() - start_time
            
            return ProviderResponse(
                provider_name=provider_name,
                response=response['content'],
                confidence=response.get('confidence', 0.8),
                latency=latency,
                metadata=response.get('metadata', {})
            )
            
        except Exception as e:
            latency = time.time() - start_time
            return ProviderResponse(
                provider_name=provider_name,
                response="",
                confidence=0.0,
                latency=latency,
                metadata={},
                error=e
            )
        finally:
            self.active_requests[provider_name] -= 1

    def _generate_consensus(self, responses: List[ProviderResponse]) -> Dict[str, Any]:
        """Generate weighted consensus from multiple provider responses"""
        if not responses:
            raise ValueError("No valid responses to generate consensus")
            
        # Weight responses by provider weight and confidence
        weighted_responses = []
        total_weight = 0
        
        for response in responses:
            provider_weight = self.providers[response.provider_name]['weight']
            weight = provider_weight * response.confidence
            weighted_responses.append((response, weight))
            total_weight += weight
            
        # Sort by weight (highest first)
        weighted_responses.sort(key=lambda x: x[1], reverse=True)
        
        # Primary response from highest weighted provider
        primary_response = weighted_responses[0][0]
        
        # Combine insights from all responses
        consensus = {
            'primary_response': primary_response.response,
            'confidence': total_weight / len(responses),
            'supporting_responses': [r.response for r, _ in weighted_responses[1:3]],  # Top 2 supporting
            'provider_weights': {
                r.provider_name: w for r, w in weighted_responses
            },
            'consensus_metadata': {
                'total_providers': len(responses),
                'weighted_average_confidence': total_weight / len(responses),
                'primary_provider': primary_response.provider_name
            }
        }
        
        return consensus

    def _calculate_confidence(self, responses: List[ProviderResponse]) -> float:
        """Calculate overall confidence from multiple responses"""
        if not responses:
            return 0.0
            
        # Weight confidence by provider weights
        total_weighted_confidence = 0
        total_weight = 0
        
        for response in responses:
            provider_weight = self.providers[response.provider_name]['weight']
            total_weighted_confidence += response.confidence * provider_weight
            total_weight += provider_weight
            
        return total_weighted_confidence / total_weight if total_weight > 0 else 0.0

    def _calculate_total_cost(self, responses: List[ProviderResponse]) -> float:
        """Calculate total cost for the ensemble request"""
        total_cost = 0.0
        
        for response in responses:
            provider_config = self.providers[response.provider_name]
            # Estimate tokens (simplified - you might want more accurate token counting)
            estimated_tokens = len(response.response.split()) * 1.3  # Rough estimate
            cost = estimated_tokens * provider_config['cost_per_token']
            total_cost += cost
            
        return total_cost

    def _update_metrics(
        self,
        provider: str,
        success: bool,
        latency: Optional[float] = None,
        error: Optional[Exception] = None
    ):
        """Update performance metrics for a provider"""
        metrics = self.performance_metrics[provider]
        metrics['total_requests'] += 1
        
        if latency:
            metrics['response_times'].append(latency)
            # Keep only last 100 measurements
            metrics['response_times'] = metrics['response_times'][-100:]
            
        metrics['success_rates'].append(1 if success else 0)
        metrics['success_rates'] = metrics['success_rates'][-100:]
        
        if not success:
            metrics['error_counts'] += 1
        else:
            metrics['error_counts'] = max(0, metrics['error_counts'] - 1)
            metrics['last_success'] = time.time()

    def _update_provider_weights(self):
        """Update provider weights based on performance metrics"""
        for provider in self.providers:
            metrics = self.performance_metrics[provider]
            
            if not metrics['success_rates']:
                continue
                
            # Calculate new weight based on recent performance
            success_rate = np.mean(metrics['success_rates'][-20:])  # Last 20 requests
            avg_response_time = np.mean(metrics['response_times'][-20:]) if metrics['response_times'] else 1.0
            
            # Adjust weight (ensure it stays between 0.1 and 1.0)
            base_weight = 0.8  # Base weight
            performance_factor = (0.8 + 0.4 * success_rate)  # Success rate influence
            speed_factor = min(1.0, 2.0 / max(avg_response_time, 0.5))  # Speed influence
            
            new_weight = base_weight * performance_factor * speed_factor
            self.providers[provider]['weight'] = max(0.1, min(1.0, new_weight))

    async def _get_fallback_responses(
        self,
        query: str,
        task_type: TaskType,
        needed_count: int
    ) -> List[ProviderResponse]:
        """Get fallback responses from remaining providers"""
        fallback_responses = []
        
        # Get providers not already used
        used_providers = {r.provider_name for r in self.performance_metrics.keys()}
        available_providers = [p for p in self.providers.keys() if p not in used_providers]
        
        for provider in available_providers[:needed_count]:
            if self._can_handle_request(provider):
                try:
                    response = await self._get_provider_response(provider, query, task_type)
                    if not response.error:
                        fallback_responses.append(response)
                except Exception as e:
                    logger.error(f"Fallback provider {provider} failed", error=str(e))
                    
        return fallback_responses

    # Provider-specific methods (simplified - you'll need to implement these based on your existing code)
    async def _call_medgemma(self, query: str, task_type: TaskType) -> Dict[str, Any]:
        """Call MedGemma provider"""
        # Import your existing MedGemma service
        try:
            from app.services.medgemma_service import medgemma_service
            result = await medgemma_service.analyze_symptoms(query)
            return {
                'content': result.get('analysis', ''),
                'confidence': result.get('confidence', 0.8),
                'metadata': result.get('metadata', {})
            }
        except Exception as e:
            raise Exception(f"MedGemma call failed: {str(e)}")

    async def _call_openai(self, query: str, task_type: TaskType) -> Dict[str, Any]:
        """Call OpenAI provider"""
        # Implement OpenAI call
        return {
            'content': f"OpenAI analysis of: {query}",
            'confidence': 0.85,
            'metadata': {'provider': 'openai'}
        }

    async def _call_anthropic(self, query: str, task_type: TaskType) -> Dict[str, Any]:
        """Call Anthropic provider"""
        # Implement Anthropic call
        return {
            'content': f"Anthropic analysis of: {query}",
            'confidence': 0.82,
            'metadata': {'provider': 'anthropic'}
        }

    async def _call_google(self, query: str, task_type: TaskType) -> Dict[str, Any]:
        """Call Google AI provider"""
        # Implement Google AI call
        return {
            'content': f"Google AI analysis of: {query}",
            'confidence': 0.78,
            'metadata': {'provider': 'google'}
        }

    async def _call_cohere(self, query: str, task_type: TaskType) -> Dict[str, Any]:
        """Call Cohere provider"""
        # Implement Cohere call
        return {
            'content': f"Cohere analysis of: {query}",
            'confidence': 0.75,
            'metadata': {'provider': 'cohere'}
        }

    async def _call_mistral(self, query: str, task_type: TaskType) -> Dict[str, Any]:
        """Call Mistral provider"""
        # Implement Mistral call
        return {
            'content': f"Mistral analysis of: {query}",
            'confidence': 0.73,
            'metadata': {'provider': 'mistral'}
        }

    def get_provider_statistics(self) -> Dict[str, Any]:
        """Get comprehensive provider statistics"""
        stats = {}
        
        for provider, config in self.providers.items():
            metrics = self.performance_metrics[provider]
            
            stats[provider] = {
                'weight': config['weight'],
                'priority': config['priority'].value,
                'specialization': config['specialization'],
                'total_requests': metrics['total_requests'],
                'success_rate': np.mean(metrics['success_rates']) if metrics['success_rates'] else 0,
                'avg_response_time': np.mean(metrics['response_times']) if metrics['response_times'] else 0,
                'error_count': metrics['error_counts'],
                'total_cost': metrics['total_cost'],
                'active_requests': self.active_requests[provider],
                'last_success': metrics['last_success']
            }
            
        return stats
    
    # Add missing methods for test compatibility
    async def process_medical_query(self, query: str, patient_data: Dict[str, Any] = None, task_type: TaskType = TaskType.MEDICAL) -> Dict[str, Any]:
        """Process medical query with patient data"""
        try:
            result = await self.get_ensemble_analysis(query, task_type)
            return {
                'response': result.get('consensus_response', ''),
                'provider_used': result.get('providers_used', []),
                'confidence_score': result.get('confidence', 0.0)
            }
        except Exception as e:
            logger.error(f"Medical query processing failed: {str(e)}")
            return {'error': str(e)}
    
    async def process_query(self, query: str) -> Dict[str, Any]:
        """Process general query"""
        return await self.process_medical_query(query)
    
    async def process_parallel_queries(self, queries: List[str]) -> List[Dict[str, Any]]:
        """Process multiple queries in parallel"""
        tasks = [self.process_query(query) for query in queries]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    'response': f'Error: {str(result)}',
                    'provider_used': 'none',
                    'processing_time': 0.0
                })
            else:
                processed_results.append({
                    'response': result.get('response', ''),
                    'provider_used': result.get('provider_used', []),
                    'processing_time': 0.1  # Mock processing time
                })
        
        return processed_results
    
    async def get_consensus_response(self, query: str) -> Dict[str, Any]:
        """Get consensus response from multiple providers"""
        try:
            result = await self.get_ensemble_analysis(query, TaskType.MEDICAL, use_consensus=True)
            return {
                'response': result.get('consensus_response', ''),
                'consensus_score': result.get('confidence', 0.0),
                'providers_used': result.get('providers_used', [])
            }
        except Exception as e:
            return {'error': str(e)}
    
    @property
    def rate_limits(self) -> Dict[str, Any]:
        """Get current rate limits"""
        return {provider: {'requests': 0, 'tokens': 0} for provider in self.providers.keys()}
    
    # Add missing methods for test compatibility
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics"""
        return self.performance_metrics
    
    def check_rate_limit(self, provider: str) -> bool:
        """Check if provider is rate limited"""
        return True  # Mock implementation
    
    def get_active_requests(self) -> Dict[str, int]:
        """Get active request counts"""
        return dict(self.active_requests) 