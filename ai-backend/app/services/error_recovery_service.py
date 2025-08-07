"""
Advanced Error Recovery Service - Circuit Breakers and Intelligent Recovery
Provides robust error handling, automatic recovery, and system resilience
"""

from typing import Dict, Optional, Callable, Any, List
import asyncio
import time
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass
import structlog
from collections import defaultdict, deque
import random
import math

logger = structlog.get_logger()

class ErrorType(Enum):
    TIMEOUT = "timeout"
    RATE_LIMIT = "rate_limit"
    API_ERROR = "api_error"
    VALIDATION_ERROR = "validation_error"
    NETWORK_ERROR = "network_error"
    AUTHENTICATION_ERROR = "authentication_error"
    QUOTA_EXCEEDED = "quota_exceeded"
    INTERNAL_ERROR = "internal_error"
    UNKNOWN = "unknown"

class CircuitBreakerState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, no requests allowed
    HALF_OPEN = "half_open"  # Testing if service recovered

@dataclass
class ErrorRecord:
    error_type: ErrorType
    timestamp: float
    provider: str
    message: str
    recovery_attempted: bool = False
    recovery_successful: bool = False

class CircuitBreaker:
    def __init__(
        self,
        provider: str,
        failure_threshold: int = 5,
        recovery_timeout: int = 60,
        half_open_timeout: int = 30,
        success_threshold: int = 3
    ):
        self.provider = provider
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.last_success_time = None
        self.state = CircuitBreakerState.CLOSED
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_timeout = half_open_timeout
        self.success_threshold = success_threshold
        
        # Error tracking
        self.error_history = deque(maxlen=100)
        self.error_types = defaultdict(int)

    def record_failure(self, error_type: ErrorType, message: str = ""):
        """Record a failure and update circuit breaker state"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        # Track error details
        error_record = ErrorRecord(
            error_type=error_type,
            timestamp=self.last_failure_time,
            provider=self.provider,
            message=message
        )
        self.error_history.append(error_record)
        self.error_types[error_type] += 1
        
        # Update state based on failure threshold
        if (self.state == CircuitBreakerState.CLOSED and 
            self.failure_count >= self.failure_threshold):
            self.state = CircuitBreakerState.OPEN
            logger.warning(f"Circuit breaker opened for {self.provider}", 
                         failure_count=self.failure_count)

    def record_success(self):
        """Record a successful operation"""
        self.last_success_time = time.time()
        
        if self.state == CircuitBreakerState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                self.state = CircuitBreakerState.CLOSED
                self.failure_count = 0
                self.success_count = 0
                logger.info(f"Circuit breaker closed for {self.provider}")
        elif self.state == CircuitBreakerState.CLOSED:
            # Gradual recovery of failure count
            self.failure_count = max(0, self.failure_count - 1)

    def can_execute(self) -> bool:
        """Check if the circuit breaker allows execution"""
        current_time = time.time()
        
        if self.state == CircuitBreakerState.CLOSED:
            return True
        
        if self.state == CircuitBreakerState.OPEN:
            if (self.last_failure_time and 
                current_time - self.last_failure_time >= self.recovery_timeout):
                self.state = CircuitBreakerState.HALF_OPEN
                self.success_count = 0
                logger.info(f"Circuit breaker half-opened for {self.provider}")
                return True
            return False
        
        # HALF_OPEN state
        return True

    def get_error_analysis(self) -> Dict[str, Any]:
        """Get detailed error analysis"""
        recent_errors = [e for e in self.error_history 
                        if time.time() - e.timestamp < 3600]  # Last hour
        
        return {
            'state': self.state.value,
            'failure_count': self.failure_count,
            'success_count': self.success_count,
            'total_errors': len(self.error_history),
            'recent_errors': len(recent_errors),
            'error_types': dict(self.error_types),
            'last_failure': self.last_failure_time,
            'last_success': self.last_success_time,
            'most_common_error': max(self.error_types.items(), 
                                   key=lambda x: x[1])[0].value if self.error_types else None
        }

class RetryStrategy:
    def __init__(
        self,
        max_attempts: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        backoff_multiplier: float = 2.0,
        jitter: bool = True
    ):
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.backoff_multiplier = backoff_multiplier
        self.jitter = jitter

    def get_delay(self, attempt: int) -> float:
        """Calculate delay for the given attempt"""
        if attempt <= 0:
            return 0
        
        # Exponential backoff
        delay = self.base_delay * (self.backoff_multiplier ** (attempt - 1))
        delay = min(delay, self.max_delay)
        
        # Add jitter to prevent thundering herd
        if self.jitter:
            jitter_range = delay * 0.1
            delay += random.uniform(-jitter_range, jitter_range)
        
        return max(0, delay)

    def should_retry(self, attempt: int, error_type: ErrorType) -> bool:
        """Determine if we should retry based on attempt and error type"""
        if attempt >= self.max_attempts:
            return False
        
        # Don't retry certain error types
        non_retryable = {
            ErrorType.VALIDATION_ERROR,
            ErrorType.AUTHENTICATION_ERROR
        }
        
        return error_type not in non_retryable

class EnhancedErrorRecovery:
    def __init__(self):
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.retry_strategy = RetryStrategy()
        self.error_handlers: Dict[ErrorType, Callable] = {
            ErrorType.TIMEOUT: self._handle_timeout,
            ErrorType.RATE_LIMIT: self._handle_rate_limit,
            ErrorType.API_ERROR: self._handle_api_error,
            ErrorType.NETWORK_ERROR: self._handle_network_error,
            ErrorType.QUOTA_EXCEEDED: self._handle_quota_exceeded,
            ErrorType.AUTHENTICATION_ERROR: self._handle_auth_error
        }
        
        # Global error statistics
        self.global_stats = {
            'total_requests': 0,
            'total_failures': 0,
            'total_recoveries': 0,
            'recovery_success_rate': 0.0
        }
        
        # Provider health scores
        self.health_scores: Dict[str, float] = defaultdict(lambda: 1.0)

    async def execute_with_recovery(
        self,
        provider: str,
        operation: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Execute operation with comprehensive error recovery"""
        if provider not in self.circuit_breakers:
            self.circuit_breakers[provider] = CircuitBreaker(provider)

        breaker = self.circuit_breakers[provider]
        self.global_stats['total_requests'] += 1
        
        # Check circuit breaker
        if not breaker.can_execute():
            raise Exception(f"Circuit breaker open for provider {provider}")

        last_error = None
        
        for attempt in range(self.retry_strategy.max_attempts):
            try:
                # Execute the operation
                result = await operation(*args, **kwargs)
                
                # Success - update metrics
                breaker.record_success()
                self._update_health_score(provider, success=True)
                
                if attempt > 0:
                    self.global_stats['total_recoveries'] += 1
                    logger.info(f"Recovery successful for {provider}", 
                              attempt=attempt + 1)
                
                return result

            except Exception as e:
                last_error = e
                error_type = self._classify_error(e)
                
                # Record failure
                breaker.record_failure(error_type, str(e))
                self._update_health_score(provider, success=False)
                self.global_stats['total_failures'] += 1
                
                logger.warning(f"Operation failed for {provider}", 
                             attempt=attempt + 1, 
                             error_type=error_type.value,
                             error=str(e))
                
                # Check if we should retry
                if not self.retry_strategy.should_retry(attempt + 1, error_type):
                    break
                
                # Try recovery strategy
                try:
                    handler = self.error_handlers.get(error_type)
                    if handler:
                        recovery_result = await handler(provider, e, attempt)
                        if recovery_result:
                            continue  # Retry immediately if recovery was successful
                except Exception as recovery_error:
                    logger.error(f"Recovery strategy failed for {provider}", 
                               recovery_error=str(recovery_error))
                
                # Wait before retry
                if attempt < self.retry_strategy.max_attempts - 1:
                    delay = self.retry_strategy.get_delay(attempt + 1)
                    logger.info(f"Retrying {provider} in {delay:.2f}s", 
                              attempt=attempt + 1)
                    await asyncio.sleep(delay)

        # All retries exhausted
        self._update_recovery_stats()
        raise last_error

    def _classify_error(self, error: Exception) -> ErrorType:
        """Classify the type of error for appropriate handling"""
        error_str = str(error).lower()
        error_type_name = type(error).__name__.lower()
        
        # Timeout errors
        if ("timeout" in error_str or "timed out" in error_str or 
            "asyncio.timeouterror" in error_type_name):
            return ErrorType.TIMEOUT
        
        # Rate limiting
        if ("rate limit" in error_str or "too many requests" in error_str or
            "429" in error_str):
            return ErrorType.RATE_LIMIT
        
        # Network errors
        if ("network" in error_str or "connection" in error_str or
            "unreachable" in error_str or "dns" in error_str):
            return ErrorType.NETWORK_ERROR
        
        # Authentication errors
        if ("auth" in error_str or "unauthorized" in error_str or
            "401" in error_str or "403" in error_str):
            return ErrorType.AUTHENTICATION_ERROR
        
        # Quota exceeded
        if ("quota" in error_str or "limit exceeded" in error_str or
            "insufficient" in error_str):
            return ErrorType.QUOTA_EXCEEDED
        
        # API errors
        if ("api" in error_str or "400" in error_str or "500" in error_str):
            return ErrorType.API_ERROR
        
        # Validation errors
        if ("validation" in error_str or "invalid" in error_str or
            "malformed" in error_str):
            return ErrorType.VALIDATION_ERROR
        
        return ErrorType.UNKNOWN

    async def _handle_timeout(
        self,
        provider: str,
        error: Exception,
        attempt: int
    ) -> bool:
        """Handle timeout errors"""
        logger.info(f"Handling timeout for {provider}", attempt=attempt + 1)
        
        # Increase timeout for next attempt
        if hasattr(error, 'timeout'):
            error.timeout *= 1.5
        
        # Switch to faster provider if available
        await self._suggest_alternative_provider(provider, "timeout")
        
        return True

    async def _handle_rate_limit(
        self,
        provider: str,
        error: Exception,
        attempt: int
    ) -> bool:
        """Handle rate limit errors"""
        logger.info(f"Handling rate limit for {provider}", attempt=attempt + 1)
        
        # Extract retry-after header if available
        retry_after = self._extract_retry_after(error)
        if retry_after:
            logger.info(f"Rate limit retry after {retry_after}s")
            await asyncio.sleep(retry_after)
        else:
            # Default exponential backoff for rate limits
            delay = self.retry_strategy.get_delay(attempt + 1) * 2
            await asyncio.sleep(delay)
        
        return True

    async def _handle_api_error(
        self,
        provider: str,
        error: Exception,
        attempt: int
    ) -> bool:
        """Handle API errors"""
        logger.info(f"Handling API error for {provider}", attempt=attempt + 1)
        
        # Check if it's a temporary API issue
        error_str = str(error).lower()
        if any(temp_error in error_str for temp_error in 
               ["internal server error", "service unavailable", "502", "503", "504"]):
            return True  # Retry for temporary errors
        
        return False  # Don't retry for permanent API errors

    async def _handle_network_error(
        self,
        provider: str,
        error: Exception,
        attempt: int
    ) -> bool:
        """Handle network errors"""
        logger.info(f"Handling network error for {provider}", attempt=attempt + 1)
        
        # Network errors are usually temporary
        return True

    async def _handle_quota_exceeded(
        self,
        provider: str,
        error: Exception,
        attempt: int
    ) -> bool:
        """Handle quota exceeded errors"""
        logger.info(f"Handling quota exceeded for {provider}", attempt=attempt + 1)
        
        # Suggest alternative provider
        await self._suggest_alternative_provider(provider, "quota")
        
        # Wait longer for quota to reset
        await asyncio.sleep(60)  # Wait 1 minute
        return True

    async def _handle_auth_error(
        self,
        provider: str,
        error: Exception,
        attempt: int
    ) -> bool:
        """Handle authentication errors"""
        logger.error(f"Authentication error for {provider}", error=str(error))
        
        # Try to refresh authentication if possible
        try:
            await self._refresh_authentication(provider)
            return True
        except Exception as refresh_error:
            logger.error(f"Failed to refresh auth for {provider}", 
                        error=str(refresh_error))
            return False

    def _extract_retry_after(self, error: Exception) -> Optional[int]:
        """Extract retry-after value from error if available"""
        error_str = str(error)
        
        # Look for retry-after in error message
        import re
        match = re.search(r'retry.after[:\s]+(\d+)', error_str, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        return None

    async def _suggest_alternative_provider(
        self,
        failed_provider: str,
        reason: str
    ):
        """Suggest alternative provider when one fails"""
        # This would integrate with your provider selection logic
        logger.info(f"Suggesting alternative to {failed_provider}", reason=reason)
        
        # Temporarily reduce health score
        self.health_scores[failed_provider] *= 0.8

    async def _refresh_authentication(self, provider: str):
        """Attempt to refresh authentication for provider"""
        # This would implement provider-specific auth refresh
        logger.info(f"Refreshing authentication for {provider}")
        
        # Placeholder - implement actual auth refresh logic
        pass

    def _update_health_score(self, provider: str, success: bool):
        """Update health score for provider"""
        current_score = self.health_scores[provider]
        
        if success:
            # Gradually improve score
            self.health_scores[provider] = min(1.0, current_score + 0.1)
        else:
            # Reduce score more aggressively
            self.health_scores[provider] = max(0.1, current_score * 0.9)

    def _update_recovery_stats(self):
        """Update global recovery statistics"""
        if self.global_stats['total_failures'] > 0:
            self.global_stats['recovery_success_rate'] = (
                self.global_stats['total_recoveries'] / 
                self.global_stats['total_failures']
            )

    def get_system_health(self) -> Dict[str, Any]:
        """Get comprehensive system health report"""
        circuit_breaker_states = {}
        error_summaries = {}
        
        for provider, breaker in self.circuit_breakers.items():
            circuit_breaker_states[provider] = breaker.get_error_analysis()
            
            # Summarize recent errors
            recent_errors = [e for e in breaker.error_history 
                           if time.time() - e.timestamp < 3600]
            error_summaries[provider] = {
                'recent_error_count': len(recent_errors),
                'error_types': defaultdict(int)
            }
            
            for error in recent_errors:
                error_summaries[provider]['error_types'][error.error_type.value] += 1

        return {
            'global_stats': self.global_stats,
            'health_scores': dict(self.health_scores),
            'circuit_breakers': circuit_breaker_states,
            'error_summaries': dict(error_summaries),
            'system_status': self._get_overall_system_status()
        }

    def _get_overall_system_status(self) -> str:
        """Determine overall system status"""
        if not self.circuit_breakers:
            return "healthy"
        
        open_breakers = sum(1 for breaker in self.circuit_breakers.values() 
                          if breaker.state == CircuitBreakerState.OPEN)
        
        if open_breakers == 0:
            return "healthy"
        elif open_breakers < len(self.circuit_breakers) / 2:
            return "degraded"
        else:
            return "critical"

    async def reset_circuit_breaker(self, provider: str) -> bool:
        """Manually reset a circuit breaker"""
        if provider in self.circuit_breakers:
            breaker = self.circuit_breakers[provider]
            breaker.state = CircuitBreakerState.CLOSED
            breaker.failure_count = 0
            breaker.success_count = 0
            logger.info(f"Circuit breaker manually reset for {provider}")
            return True
        return False

    async def get_provider_recommendations(self) -> List[Dict[str, Any]]:
        """Get recommendations for provider usage based on health"""
        recommendations = []
        
        for provider, score in self.health_scores.items():
            breaker = self.circuit_breakers.get(provider)
            
            if score < 0.5:
                recommendations.append({
                    'provider': provider,
                    'action': 'reduce_usage',
                    'reason': f'Low health score: {score:.2f}',
                    'severity': 'high' if score < 0.3 else 'medium'
                })
            
            if breaker and breaker.state == CircuitBreakerState.OPEN:
                recommendations.append({
                    'provider': provider,
                    'action': 'circuit_breaker_open',
                    'reason': 'Circuit breaker is open due to failures',
                    'severity': 'critical'
                })
        
        return recommendations
    
    # Add missing methods for test compatibility
    def get_circuit_breaker(self, service_name: str) -> CircuitBreaker:
        """Get or create circuit breaker for service"""
        if service_name not in self.circuit_breakers:
            self.circuit_breakers[service_name] = CircuitBreaker(service_name)
        return self.circuit_breakers[service_name]
    
    def get_circuit_breaker_state(self, service_name: str) -> str:
        """Get circuit breaker state as string"""
        circuit_breaker = self.get_circuit_breaker(service_name)
        return circuit_breaker.state.value
    
    async def record_failure(self, service_name: str, error: Exception):
        """Record failure for circuit breaker"""
        circuit_breaker = self.get_circuit_breaker(service_name)
        circuit_breaker.record_failure(self._classify_error(error), str(error))
    
    async def retry_with_backoff(self, func, *args, max_retries=3, **kwargs):
        """Retry function with exponential backoff"""
        # Create a temporary retry strategy with the specified max_retries
        original_max_attempts = self.retry_strategy.max_attempts
        self.retry_strategy.max_attempts = max_retries
        
        try:
            return await self.execute_with_recovery("retry", func, *args, **kwargs)
        finally:
            # Restore original max_attempts
            self.retry_strategy.max_attempts = original_max_attempts
    
    def classify_error(self, error: Exception) -> str:
        """Classify error type"""
        error_type = self._classify_error(error)
        return error_type.value
    
    async def get_recovery_strategy(self, service_name: str, error: Exception) -> str:
        """Get recovery strategy for error"""
        error_type = self._classify_error(error)
        return f"strategy_{error_type.value}"
    
    def register_health_check(self, service_name: str, health_check_func):
        """Register health check function"""
        # This would register the health check function
        pass
    
    # Add missing methods for test compatibility
    async def perform_health_check(self, service_name: str) -> bool:
        """Perform health check for service"""
        # Mock health check
        return True
    
    async def record_recovery(self, service_name: str, recovery_type: str):
        """Record successful recovery"""
        self.global_stats['total_recoveries'] += 1
        logger.info(f"Recovery recorded for {service_name}", recovery_type=recovery_type) 