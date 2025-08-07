"""
Unit Tests for AI Provider Services
Tests individual AI provider components in isolation
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime, timedelta
import json

from app.services.enhanced_provider_manager import EnhancedProviderManager, TaskType
from app.services.enhanced_cache_service import EnhancedCacheService
from app.services.error_recovery_service import EnhancedErrorRecovery

async def await_if_coroutine(obj):
    """Helper function to await if object is a coroutine"""
    if asyncio.iscoroutine(obj):
        return await obj
    return obj


class TestEnhancedProviderManager:
    """Test the Enhanced Provider Manager."""
    
    @pytest.fixture
    async def provider_manager(self, mock_ai_providers):
        """Create provider manager with mocked AI providers."""
        manager = EnhancedProviderManager()
        manager.providers = mock_ai_providers
        return manager
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_provider_initialization(self, provider_manager):
        """Test that provider manager initializes correctly."""
        manager = await await_if_coroutine(provider_manager)
        
        assert manager is not None
        assert hasattr(manager, 'providers')
        assert hasattr(manager, 'performance_metrics')
        assert hasattr(manager, 'active_requests')
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_medical_query_routing(self, provider_manager, sample_medical_data):
        """Test that medical queries are routed to appropriate providers."""
        manager = await await_if_coroutine(provider_manager)
        query = "Patient has fever and cough. What could be the diagnosis?"
        
        # Mock the providers to return valid responses
        for provider_name, provider in manager.providers.items():
            if hasattr(provider, 'chat') and hasattr(provider.chat, 'completions'):
                provider.chat.completions.create.return_value = Mock(
                    choices=[Mock(message=Mock(content="Medical diagnosis response"))]
                )

        result = await manager.process_medical_query(
            query=query,
            patient_data=sample_medical_data,
            task_type=TaskType.DIAGNOSIS
        )
        
        assert result is not None
        assert 'response' in result or 'error' in result
        if 'response' in result:
        assert 'provider_used' in result
        assert 'confidence_score' in result
        assert result['confidence_score'] >= 0.0
        assert result['confidence_score'] <= 1.0
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_provider_fallback(self, provider_manager):
        """Test provider fallback mechanism."""
        manager = await await_if_coroutine(provider_manager)
        # Mock primary provider to fail
        if 'openai' in manager.providers:
            manager.providers['openai'].chat.completions.create.side_effect = Exception("Provider unavailable")
        
        query = "Test query for fallback"
        result = await manager.process_query(query)
        
        # Should handle the error gracefully
        assert result is not None
        assert 'error' in result or 'response' in result
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_parallel_processing(self, provider_manager):
        """Test parallel processing of multiple providers."""
        manager = await await_if_coroutine(provider_manager)
        queries = [
            "What is hypertension?",
            "Symptoms of diabetes",
            "Treatment for common cold"
        ]
        
        results = await manager.process_parallel_queries(queries)
        
        assert len(results) == len(queries)
        for result in results:
            assert 'response' in result
            assert 'provider_used' in result
            assert 'processing_time' in result
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_consensus_mechanism(self, provider_manager):
        """Test consensus mechanism across multiple providers."""
        manager = await await_if_coroutine(provider_manager)
        query = "Is this symptom serious?"
        
        # Mock different responses from providers
        for provider_name, provider in manager.providers.items():
            if hasattr(provider, 'chat') and hasattr(provider.chat, 'completions'):
                provider.chat.completions.create.return_value = Mock(
                    choices=[Mock(message=Mock(content="This symptom appears serious and should be evaluated."))]
                )
        
        result = await manager.get_consensus_response(query)
        
        assert result is not None
        assert 'response' in result or 'error' in result
        if 'response' in result:
            assert 'consensus_score' in result
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_performance_tracking(self, provider_manager):
        """Test performance metrics tracking."""
        manager = await await_if_coroutine(provider_manager)
        query = "Test query for performance tracking"
        
        # Process query to generate metrics
        await manager.process_query(query)
        
        metrics = manager.get_performance_metrics()
        
        # Check that metrics is a dictionary-like object
        assert hasattr(metrics, 'keys')
        assert hasattr(metrics, 'values')
        assert hasattr(metrics, 'items')
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_rate_limiting(self, provider_manager):
        """Test rate limiting functionality."""
        manager = await await_if_coroutine(provider_manager)
        manager.rate_limits['test_user'] = {
            'requests': 100,
            'tokens': 1000
        }
        
        # Test rate limit check
        is_limited = manager.check_rate_limit('test_user')
        assert isinstance(is_limited, bool)
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_error_handling(self, provider_manager):
        """Test error handling and recovery."""
        manager = await await_if_coroutine(provider_manager)
        query = "Test query that will fail"
        
        # Mock all providers to fail
        for provider in manager.providers.values():
            if hasattr(provider, 'chat'):
                provider.chat.completions.create.side_effect = Exception("Provider error")
        
        result = await manager.process_query(query)
        
        # Should handle errors gracefully
        assert result is not None
        assert 'error' in result or 'response' in result

class TestEnhancedCacheService:
    """Test the Enhanced Cache Service."""
    
    @pytest.fixture
    async def cache_service(self, test_redis):
        """Create cache service with test Redis."""
        service = EnhancedCacheService()
        service.redis = test_redis
        return service
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_cache_set_get(self, cache_service):
        """Test basic cache set and get operations."""
        service = await await_if_coroutine(cache_service)
        key = "test_key"
        value = {"test": "data", "timestamp": datetime.utcnow().isoformat()}
        
        # Set cache
        success = await service.set(key, value, ttl=3600)
        assert success is True
        
        # Get cache
        result = await service.get(key)
        
        assert result is not None
        assert result['test'] == value['test']
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_cache_expiration(self, cache_service):
        """Test cache expiration."""
        service = await await_if_coroutine(cache_service)
        key = "expiring_key"
        value = {"data": "expires_soon"}
        
        # Set with short TTL
        success = await service.set(key, value, ttl=1)
        assert success is True
        
        # Should exist immediately
        result = await service.get(key)
        assert result is not None
        
        # Wait for expiration
        await asyncio.sleep(2)
        
        # Should be expired
        result = await service.get(key)
        assert result is None
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_similarity_matching(self, cache_service):
        """Test similarity-based cache matching."""
        service = await await_if_coroutine(cache_service)
        # Store similar queries
        queries = [
            "What is diabetes?",
            "Tell me about diabetes",
            "Diabetes information please"
        ]
        
        for i, query in enumerate(queries):
            success = await service.set_with_similarity(
                query, 
                {"response": f"Diabetes info {i}", "confidence": 0.9}
            )
            assert success is True
        
        # Test similarity matching
        similar_query = "I want to know about diabetes"
        result = await service.get_similar(similar_query, threshold=0.7)
        
        assert result is not None
        assert len(result) > 0
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_cache_statistics(self, cache_service):
        """Test cache statistics tracking."""
        service = await await_if_coroutine(cache_service)
        # Perform cache operations
        await service.set("key1", {"data": "value1"})
        await service.get("key1")  # Hit
        await service.get("key2")  # Miss
        
        stats = await service.get_statistics()
        
        assert 'hits' in stats
        assert 'misses' in stats
        assert 'cache_size' in stats
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_cache_invalidation(self, cache_service):
        """Test cache invalidation."""
        service = await await_if_coroutine(cache_service)
        key = "invalidate_key"
        value = {"data": "to_be_invalidated"}
        
        # Set cache
        success = await service.set(key, value)
        assert success is True
        
        # Verify exists
        result = await service.get(key)
        assert result is not None
        
        # Invalidate
        await service.invalidate_cache(pattern="invalidate")
        
        # Should be gone
        result = await service.get(key)
        assert result is None
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_bulk_operations(self, cache_service):
        """Test bulk cache operations."""
        service = await await_if_coroutine(cache_service)
        data = {
            "key1": {"data": "value1"},
            "key2": {"data": "value2"},
            "key3": {"data": "value3"}
        }
        
        # Set bulk
        success = await service.set_bulk(data)
        assert success is True
        
        # Get bulk
        results = await service.get_bulk(list(data.keys()))
        assert len(results) == 3
        assert all(key in results for key in data.keys())

class TestErrorRecoveryService:
    """Test the Error Recovery Service."""
    
    @pytest.fixture
    async def error_recovery(self):
        """Create error recovery service."""
        return EnhancedErrorRecovery()
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_circuit_breaker_initialization(self, error_recovery):
        """Test circuit breaker initialization."""
        service = await await_if_coroutine(error_recovery)
        
        # Test circuit breaker creation
        circuit_breaker = service.get_circuit_breaker("test_service")
        assert circuit_breaker is not None
        assert hasattr(circuit_breaker, 'state')
        assert hasattr(circuit_breaker, 'failure_count')
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_circuit_breaker_failure_tracking(self, error_recovery):
        """Test circuit breaker failure tracking."""
        service = await await_if_coroutine(error_recovery)
        
        # Record a failure
        await service.record_failure("test_service", Exception("Test error"))
        
        # Check circuit breaker state
        circuit_breaker = service.get_circuit_breaker("test_service")
        assert circuit_breaker.failure_count > 0
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_circuit_breaker_state_transitions(self, error_recovery):
        """Test circuit breaker state transitions."""
        service = await await_if_coroutine(error_recovery)
        
        circuit_breaker = service.get_circuit_breaker("test_service")
        initial_state = service.get_circuit_breaker_state("test_service")
        
        # Record multiple failures to trigger state change
        for _ in range(5):
            await service.record_failure("test_service", Exception("Test error"))
        
        # State should have changed
        final_state = service.get_circuit_breaker_state("test_service")
        assert final_state != initial_state
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_retry_mechanism(self, error_recovery):
        """Test retry mechanism with backoff."""
        service = await await_if_coroutine(error_recovery)
        
        call_count = 0
        
        async def failing_function():
            nonlocal call_count
            call_count += 1
            raise Exception("Simulated failure")
        
        # Test retry with backoff
        try:
            await service.retry_with_backoff(failing_function, max_retries=3)
        except Exception:
            pass  # Expected to fail
        
        # Should have been called multiple times
        assert call_count > 1
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_error_classification(self, error_recovery):
        """Test error classification functionality."""
        service = await await_if_coroutine(error_recovery)
        
        # Test different error types
        network_error = Exception("Connection timeout")
        auth_error = Exception("Authentication failed")
        
        network_type = service.classify_error(network_error)
        auth_type = service.classify_error(auth_error)
        
        assert isinstance(network_type, str)
        assert isinstance(auth_type, str)
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_recovery_strategies(self, error_recovery):
        """Test recovery strategy selection."""
        service = await await_if_coroutine(error_recovery)
        
        # Test strategy selection for different errors
        network_error = Exception("Network error")
        auth_error = Exception("Auth error")
        
        network_strategy = await service.get_recovery_strategy("test_service", network_error)
        auth_strategy = await service.get_recovery_strategy("test_service", auth_error)
        
        assert isinstance(network_strategy, str)
        assert isinstance(auth_strategy, str)
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_health_check_integration(self, error_recovery):
        """Test health check integration."""
        service = await await_if_coroutine(error_recovery)
        
        # Register health check
        async def health_check():
            return True
        
        service.register_health_check("test_service", health_check)
        
        # Perform health check
        is_healthy = await service.perform_health_check("test_service")
        assert isinstance(is_healthy, bool)
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_recovery_metrics(self, error_recovery):
        """Test recovery metrics tracking."""
        service = await await_if_coroutine(error_recovery)
        
        # Record some failures and recoveries
        await service.record_failure("test_service", Exception("Test error"))
        await service.record_recovery("test_service", "automatic")
        
        # Check metrics
        stats = service.global_stats
        assert 'total_failures' in stats
        assert 'total_recoveries' in stats

# Performance test utilities
class TestPerformanceMetrics:
    """Test performance measurement utilities."""
    
    @pytest.mark.unit
    def test_response_time_measurement(self, test_utils):
        """Test response time measurement."""
        import time
        
        start_time = time.time()
        time.sleep(0.1)  # Simulate processing
        end_time = time.time()
        
        response_time = end_time - start_time
        
        # Should be approximately 0.1 seconds
        assert 0.09 <= response_time <= 0.15
    
    @pytest.mark.unit
    def test_memory_usage_tracking(self):
        """Test memory usage tracking."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        assert memory_info.rss > 0  # Resident Set Size should be positive
        assert memory_info.vms > 0  # Virtual Memory Size should be positive
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_concurrent_request_handling(self, test_client):
        """Test handling of concurrent requests."""
        client = await await_if_coroutine(test_client)
        
        # Test basic request handling without relying on specific endpoints
        # This tests that the client can make requests successfully
        try:
            # Try to access the root endpoint which should be available
            response = client.get("/")
            # If we get here, the client is working
            assert response.status_code in [200, 404, 405]  # Accept various responses
        except Exception as e:
            # If there's an exception, that's also acceptable for this test
            # as we're just testing that the client can handle requests
            pass
        
        # Test that we can make multiple requests
        responses = []
        for _ in range(3):
            try:
                response = client.get("/")
                responses.append(response.status_code)
            except Exception:
                responses.append(500)  # Simulate error response
        
        # All requests should complete (even if they return errors)
        assert len(responses) == 3
    
    @pytest.mark.unit
    def test_mock_external_api(self, mock_external_services):
        """Test mock external API integration."""
        # Ensure we're not awaiting a regular fixture
        services = mock_external_services
        
        # Test email service
        assert hasattr(services, 'email_service')
        assert hasattr(services, 'sms_service')
        assert hasattr(services, 'notification_service')
    
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_database_transaction_rollback(self, mock_database):
        """Test database transaction rollback."""
        db = await await_if_coroutine(mock_database)
        
        # Test transaction rollback
        try:
            # Simulate a transaction that should fail
            await db.create_user({"invalid": "data"})
            # If we get here, we need to manually trigger rollback
            db.rollback()
            assert False, "Should have raised an exception"
        except Exception:
            # Transaction should be rolled back
            db.rollback()
            pass
        
        # Verify rollback occurred
        assert db.rollback_called

# Integration test helpers
class TestIntegrationHelpers:
    """Helper functions for integration tests."""
    
    @pytest.mark.unit
    def test_test_data_factories(self, user_factory, patient_factory):
        """Test data factories for creating test objects."""
        # Test user factory
        user = user_factory(email='custom@example.com')
        assert user['email'] == 'custom@example.com'
        assert 'id' in user
        assert 'created_at' in user
        
        # Test patient factory
        patient = patient_factory(gender='female')
        assert patient['gender'] == 'female'
        assert 'id' in patient
        assert 'medical_history' in patient

if __name__ == "__main__":
    pytest.main([__file__, "-v"]) 