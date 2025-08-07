"""
Performance Tests - Load Testing and Benchmarking
Tests system performance under various load conditions
"""

import pytest
import asyncio
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any
import aiohttp
import psutil
import os
from dataclasses import dataclass
import json

@dataclass
class PerformanceMetrics:
    """Container for performance test metrics."""
    response_times: List[float]
    success_count: int
    error_count: int
    throughput: float
    cpu_usage: List[float]
    memory_usage: List[float]
    
    @property
    def average_response_time(self) -> float:
        return statistics.mean(self.response_times) if self.response_times else 0
    
    @property
    def p95_response_time(self) -> float:
        return statistics.quantiles(self.response_times, n=20)[18] if len(self.response_times) >= 20 else 0
    
    @property
    def p99_response_time(self) -> float:
        return statistics.quantiles(self.response_times, n=100)[98] if len(self.response_times) >= 100 else 0
    
    @property
    def success_rate(self) -> float:
        total = self.success_count + self.error_count
        return (self.success_count / total) * 100 if total > 0 else 0
    
    @property
    def average_cpu_usage(self) -> float:
        return statistics.mean(self.cpu_usage) if self.cpu_usage else 0
    
    @property
    def average_memory_usage(self) -> float:
        return statistics.mean(self.memory_usage) if self.memory_usage else 0

class PerformanceTestRunner:
    """Runner for performance tests."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.process = psutil.Process(os.getpid())
    
    async def run_load_test(
        self,
        endpoint: str,
        concurrent_users: int,
        duration_seconds: int,
        request_data: Dict[str, Any] = None,
        headers: Dict[str, str] = None
    ) -> PerformanceMetrics:
        """Run load test against specified endpoint."""
        
        response_times = []
        success_count = 0
        error_count = 0
        cpu_usage = []
        memory_usage = []
        
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        # Monitor system resources
        async def monitor_resources():
            while time.time() < end_time:
                cpu_usage.append(self.process.cpu_percent())
                memory_usage.append(self.process.memory_info().rss / 1024 / 1024)  # MB
                await asyncio.sleep(1)
        
        # Create concurrent requests
        async def make_request(session: aiohttp.ClientSession):
            while time.time() < end_time:
                request_start = time.time()
                try:
                    if request_data:
                        async with session.post(
                            f"{self.base_url}{endpoint}",
                            json=request_data,
                            headers=headers
                        ) as response:
                            await response.text()
                            if response.status < 400:
                                success_count += 1
                            else:
                                error_count += 1
                    else:
                        async with session.get(
                            f"{self.base_url}{endpoint}",
                            headers=headers
                        ) as response:
                            await response.text()
                            if response.status < 400:
                                success_count += 1
                            else:
                                error_count += 1
                    
                    response_times.append(time.time() - request_start)
                    
                except Exception as e:
                    error_count += 1
                    response_times.append(time.time() - request_start)
                
                # Small delay to prevent overwhelming
                await asyncio.sleep(0.01)
        
        # Start monitoring and requests
        connector = aiohttp.TCPConnector(limit=concurrent_users * 2)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = [
                asyncio.create_task(monitor_resources()),
                *[asyncio.create_task(make_request(session)) for _ in range(concurrent_users)]
            ]
            
            await asyncio.gather(*tasks, return_exceptions=True)
        
        # Calculate throughput
        total_time = time.time() - start_time
        throughput = (success_count + error_count) / total_time
        
        return PerformanceMetrics(
            response_times=response_times,
            success_count=success_count,
            error_count=error_count,
            throughput=throughput,
            cpu_usage=cpu_usage,
            memory_usage=memory_usage
        )
    
    async def run_stress_test(
        self,
        endpoint: str,
        max_users: int,
        ramp_up_duration: int,
        test_duration: int
    ) -> Dict[int, PerformanceMetrics]:
        """Run stress test with gradually increasing load."""
        
        results = {}
        user_increments = [10, 25, 50, 100, 200, 500, 1000]
        user_increments = [u for u in user_increments if u <= max_users]
        user_increments.append(max_users)
        
        for user_count in user_increments:
            print(f"Testing with {user_count} concurrent users...")
            
            metrics = await self.run_load_test(
                endpoint=endpoint,
                concurrent_users=user_count,
                duration_seconds=test_duration
            )
            
            results[user_count] = metrics
            
            # Break if error rate is too high
            if metrics.success_rate < 95:
                print(f"High error rate detected at {user_count} users. Stopping stress test.")
                break
            
            # Cool down between tests
            await asyncio.sleep(5)
        
        return results

@pytest.mark.performance
class TestAPIPerformance:
    """Test API endpoint performance."""
    
    @pytest.fixture
    def performance_runner(self):
        """Create performance test runner."""
        return PerformanceTestRunner()
    
    @pytest.mark.asyncio
    async def test_health_endpoint_performance(self, performance_runner):
        """Test health endpoint performance."""
        metrics = await performance_runner.run_load_test(
            endpoint="/health",
            concurrent_users=50,
            duration_seconds=30
        )
        
        # Assertions
        assert metrics.success_rate >= 99.0, f"Success rate {metrics.success_rate}% is below 99%"
        assert metrics.average_response_time <= 0.1, f"Average response time {metrics.average_response_time}s exceeds 0.1s"
        assert metrics.p95_response_time <= 0.2, f"P95 response time {metrics.p95_response_time}s exceeds 0.2s"
        assert metrics.throughput >= 100, f"Throughput {metrics.throughput} req/s is below 100 req/s"
    
    @pytest.mark.asyncio
    async def test_ai_query_performance(self, performance_runner, auth_headers, sample_medical_data):
        """Test AI query endpoint performance."""
        request_data = {
            "query": "What could be causing these symptoms?",
            "patient_data": sample_medical_data,
            "analysis_type": "symptom_analysis"
        }
        
        metrics = await performance_runner.run_load_test(
            endpoint="/api/v2/ai-analysis",
            concurrent_users=20,
            duration_seconds=60,
            request_data=request_data,
            headers=auth_headers
        )
        
        # AI endpoints have different performance expectations
        assert metrics.success_rate >= 95.0, f"Success rate {metrics.success_rate}% is below 95%"
        assert metrics.average_response_time <= 5.0, f"Average response time {metrics.average_response_time}s exceeds 5s"
        assert metrics.p95_response_time <= 10.0, f"P95 response time {metrics.p95_response_time}s exceeds 10s"
        assert metrics.throughput >= 2, f"Throughput {metrics.throughput} req/s is below 2 req/s"
    
    @pytest.mark.asyncio
    async def test_authentication_performance(self, performance_runner):
        """Test authentication endpoint performance."""
        request_data = {
            "email": "test@example.com",
            "password": "testpassword123"
        }
        
        metrics = await performance_runner.run_load_test(
            endpoint="/api/auth/login",
            concurrent_users=100,
            duration_seconds=30,
            request_data=request_data
        )
        
        assert metrics.success_rate >= 98.0, f"Success rate {metrics.success_rate}% is below 98%"
        assert metrics.average_response_time <= 1.0, f"Average response time {metrics.average_response_time}s exceeds 1s"
        assert metrics.p95_response_time <= 2.0, f"P95 response time {metrics.p95_response_time}s exceeds 2s"
    
    @pytest.mark.slow
    @pytest.mark.asyncio
    async def test_file_upload_performance(self, performance_runner, auth_headers, sample_image_data):
        """Test file upload performance."""
        # This would test multipart file upload performance
        # Skipping actual implementation for brevity
        pass
    
    @pytest.mark.slow
    @pytest.mark.asyncio
    async def test_websocket_performance(self, performance_runner):
        """Test WebSocket connection performance."""
        # This would test WebSocket connection and message throughput
        # Skipping actual implementation for brevity
        pass

@pytest.mark.performance
class TestStressTests:
    """Stress testing to find system limits."""
    
    @pytest.fixture
    def performance_runner(self):
        """Create performance test runner."""
        return PerformanceTestRunner()
    
    @pytest.mark.slow
    @pytest.mark.asyncio
    async def test_api_stress_test(self, performance_runner):
        """Run stress test to find API limits."""
        results = await performance_runner.run_stress_test(
            endpoint="/health",
            max_users=1000,
            ramp_up_duration=60,
            test_duration=30
        )
        
        # Analyze results
        max_successful_users = 0
        for user_count, metrics in results.items():
            if metrics.success_rate >= 95:
                max_successful_users = user_count
        
        print(f"Maximum successful concurrent users: {max_successful_users}")
        assert max_successful_users >= 100, f"System can only handle {max_successful_users} users"
    
    @pytest.mark.slow
    @pytest.mark.asyncio
    async def test_memory_stress_test(self, performance_runner):
        """Test system under memory stress."""
        # Create large request payloads
        large_data = {
            "query": "Large query " * 1000,
            "patient_data": {
                "history": ["condition " * 100 for _ in range(100)],
                "medications": ["medication " * 50 for _ in range(50)]
            }
        }
        
        metrics = await performance_runner.run_load_test(
            endpoint="/api/v2/ai-analysis",
            concurrent_users=10,
            duration_seconds=60,
            request_data=large_data
        )
        
        # Memory usage should remain reasonable
        assert metrics.average_memory_usage <= 1024, f"Memory usage {metrics.average_memory_usage}MB is too high"
        assert metrics.success_rate >= 90, f"Success rate {metrics.success_rate}% under memory stress"

@pytest.mark.performance
class TestDatabasePerformance:
    """Test database performance under load."""
    
    @pytest.mark.asyncio
    async def test_concurrent_database_operations(self, mock_database):
        """Test database performance with concurrent operations."""
        async def create_user_operation():
            user_data = {
                'email': f'user_{time.time()}@example.com',
                'username': f'user_{time.time()}',
                'full_name': 'Test User'
            }
            return await mock_database.create_user(user_data)
        
        # Run 100 concurrent database operations
        tasks = [create_user_operation() for _ in range(100)]
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = time.time()
        
        # Check results
        successful_operations = len([r for r in results if not isinstance(r, Exception)])
        total_time = end_time - start_time
        
        assert successful_operations >= 95, f"Only {successful_operations}/100 database operations succeeded"
        assert total_time <= 10, f"Database operations took {total_time}s, exceeding 10s limit"
    
    @pytest.mark.asyncio
    async def test_database_query_performance(self, mock_database):
        """Test database query performance."""
        # Create test data
        user_ids = []
        for i in range(100):
            user_id = await mock_database.create_user({
                'email': f'user{i}@example.com',
                'username': f'user{i}',
                'full_name': f'User {i}'
            })
            user_ids.append(user_id)
        
        # Test query performance
        start_time = time.time()
        for user_id in user_ids:
            await mock_database.get_user(user_id)
        end_time = time.time()
        
        query_time = end_time - start_time
        queries_per_second = len(user_ids) / query_time
        
        assert queries_per_second >= 50, f"Database queries: {queries_per_second} QPS is below 50 QPS"

@pytest.mark.performance
class TestCachePerformance:
    """Test cache system performance."""
    
    @pytest.mark.asyncio
    async def test_cache_throughput(self, cache_service):
        """Test cache read/write throughput."""
        # Warm up cache
        for i in range(1000):
            await cache_service.set(f"key_{i}", {"data": f"value_{i}"})
        
        # Test read throughput
        start_time = time.time()
        for i in range(1000):
            await cache_service.get(f"key_{i}")
        end_time = time.time()
        
        read_time = end_time - start_time
        reads_per_second = 1000 / read_time
        
        assert reads_per_second >= 500, f"Cache reads: {reads_per_second} RPS is below 500 RPS"
    
    @pytest.mark.asyncio
    async def test_cache_concurrent_access(self, cache_service):
        """Test cache under concurrent access."""
        async def cache_operation(operation_id: int):
            key = f"concurrent_key_{operation_id % 100}"
            value = {"operation_id": operation_id, "timestamp": time.time()}
            
            # Mix of reads and writes
            if operation_id % 3 == 0:
                await cache_service.set(key, value)
            else:
                await cache_service.get(key)
        
        # Run 1000 concurrent cache operations
        tasks = [cache_operation(i) for i in range(1000)]
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = time.time()
        
        # Check performance
        successful_operations = len([r for r in results if not isinstance(r, Exception)])
        total_time = end_time - start_time
        operations_per_second = successful_operations / total_time
        
        assert successful_operations >= 950, f"Only {successful_operations}/1000 cache operations succeeded"
        assert operations_per_second >= 200, f"Cache operations: {operations_per_second} OPS is below 200 OPS"

@pytest.mark.performance
class TestResourceUtilization:
    """Test system resource utilization."""
    
    def test_cpu_usage_under_load(self):
        """Test CPU usage under computational load."""
        import multiprocessing
        
        def cpu_intensive_task():
            # Simulate CPU-intensive work
            total = 0
            for i in range(1000000):
                total += i ** 2
            return total
        
        # Monitor CPU usage
        process = psutil.Process()
        cpu_usage_before = process.cpu_percent()
        
        # Run CPU-intensive tasks
        with ThreadPoolExecutor(max_workers=multiprocessing.cpu_count()) as executor:
            futures = [executor.submit(cpu_intensive_task) for _ in range(multiprocessing.cpu_count())]
            for future in as_completed(futures):
                future.result()
        
        cpu_usage_after = process.cpu_percent()
        
        # CPU usage should increase under load but not exceed reasonable limits
        assert cpu_usage_after > cpu_usage_before, "CPU usage did not increase under load"
        # Note: Actual CPU usage limits depend on system configuration
    
    def test_memory_usage_patterns(self):
        """Test memory usage patterns and garbage collection."""
        import gc
        
        process = psutil.Process()
        initial_memory = process.memory_info().rss
        
        # Create and destroy large objects
        large_objects = []
        for _ in range(100):
            large_objects.append([0] * 100000)  # Large list
        
        peak_memory = process.memory_info().rss
        
        # Clear objects and force garbage collection
        large_objects.clear()
        gc.collect()
        
        final_memory = process.memory_info().rss
        
        # Memory should be reclaimed after garbage collection
        memory_increase = peak_memory - initial_memory
        memory_decrease = peak_memory - final_memory
        
        assert memory_increase > 0, "Memory usage did not increase when creating large objects"
        assert memory_decrease > memory_increase * 0.5, "Memory was not properly reclaimed after garbage collection"

class PerformanceReporter:
    """Generate performance test reports."""
    
    @staticmethod
    def generate_report(metrics: Dict[str, PerformanceMetrics]) -> str:
        """Generate performance test report."""
        report = ["Performance Test Report", "=" * 50, ""]
        
        for test_name, metric in metrics.items():
            report.extend([
                f"Test: {test_name}",
                f"  Success Rate: {metric.success_rate:.2f}%",
                f"  Average Response Time: {metric.average_response_time:.3f}s",
                f"  P95 Response Time: {metric.p95_response_time:.3f}s",
                f"  P99 Response Time: {metric.p99_response_time:.3f}s",
                f"  Throughput: {metric.throughput:.2f} req/s",
                f"  Average CPU Usage: {metric.average_cpu_usage:.2f}%",
                f"  Average Memory Usage: {metric.average_memory_usage:.2f}MB",
                ""
            ])
        
        return "\n".join(report)
    
    @staticmethod
    def save_metrics_to_file(metrics: Dict[str, PerformanceMetrics], filename: str):
        """Save performance metrics to JSON file."""
        serializable_metrics = {}
        
        for test_name, metric in metrics.items():
            serializable_metrics[test_name] = {
                'success_rate': metric.success_rate,
                'average_response_time': metric.average_response_time,
                'p95_response_time': metric.p95_response_time,
                'p99_response_time': metric.p99_response_time,
                'throughput': metric.throughput,
                'average_cpu_usage': metric.average_cpu_usage,
                'average_memory_usage': metric.average_memory_usage,
                'total_requests': metric.success_count + metric.error_count
            }
        
        with open(filename, 'w') as f:
            json.dump(serializable_metrics, f, indent=2)

if __name__ == "__main__":
    # Run performance tests
    pytest.main([__file__, "-v", "-m", "performance"]) 