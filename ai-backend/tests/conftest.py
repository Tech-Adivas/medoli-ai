"""
Test configuration and fixtures for the Medoli AI backend
"""

import pytest
import asyncio
import tempfile
import shutil
import jwt
import aiohttp
import redis
import structlog
from datetime import datetime, timedelta
from typing import Dict, Any, AsyncGenerator, Generator
from unittest.mock import Mock, AsyncMock
from fastapi.testclient import TestClient
from fastapi import FastAPI

from app.main import create_app

logger = structlog.get_logger()

# Test configuration
pytest_plugins = ["pytest_asyncio"]

# Configure test logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.testing.LogCapture(),
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def test_app() -> FastAPI:
    """Create test FastAPI application instance."""
    app = create_app(testing=True)
    return app

@pytest.fixture
async def test_client(test_app: FastAPI) -> TestClient:
    """Create test client for API testing."""
    # Ensure test_app is awaited if it's a coroutine
    if asyncio.iscoroutine(test_app):
        app = await test_app
    else:
        app = test_app
    return TestClient(app)

@pytest.fixture
async def async_client(test_app: FastAPI) -> AsyncGenerator[aiohttp.ClientSession, None]:
    """Create async client for testing async endpoints."""
    async with aiohttp.ClientSession() as session:
        yield session

@pytest.fixture(scope="session")
async def test_redis() -> AsyncGenerator[redis.Redis, None]:
    """Create test Redis instance."""
    try:
        redis_client = redis.from_url("redis://localhost:6379/15")  # Use test database
        
        # Test connection
        await redis_client.ping()
        
        # Clear test database
        await redis_client.flushdb()
        
        yield redis_client
        
        # Cleanup
        await redis_client.flushdb()
        await redis_client.close()
    except Exception as e:
        # If Redis is not available, create a mock Redis client
        logger.warning(f"Redis not available, using mock: {str(e)}")
        
        class MockRedis:
            def __init__(self):
                self.data = {}
            
            async def get(self, key):
                return self.data.get(key)
            
            async def setex(self, key, ttl, value):
                self.data[key] = value
                return True
            
            async def flushdb(self):
                self.data.clear()
            
            async def close(self):
                pass
        
        mock_redis = MockRedis()
        yield mock_redis

@pytest.fixture
def temp_dir() -> Generator[str, None, None]:
    """Create temporary directory for test files."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)

@pytest.fixture
def mock_ai_providers() -> Dict[str, Mock]:
    """Mock AI provider responses for testing."""
    providers = {}
    
    # OpenAI Mock
    openai_mock = AsyncMock()
    openai_mock.chat.completions.create.return_value = Mock(
        choices=[Mock(message=Mock(content="Mock AI response from OpenAI"))]
    )
    providers['openai'] = openai_mock
    
    # Anthropic Mock
    anthropic_mock = AsyncMock()
    anthropic_mock.messages.create.return_value = Mock(
        content=[Mock(text="Mock AI response from Anthropic")]
    )
    providers['anthropic'] = anthropic_mock
    
    # Google AI Mock
    google_mock = AsyncMock()
    google_mock.generate_content.return_value = Mock(
        text="Mock AI response from Google"
    )
    providers['google'] = google_mock
    
    return providers

@pytest.fixture
def auth_headers() -> Dict[str, str]:
    """Generate authentication headers for testing."""
    # Create test JWT token
    payload = {
        'user_id': 'test_user_123',
        'email': 'test@example.com',
        'role': 'doctor',
        'permissions': ['view_patient_data', 'create_diagnosis'],
        'exp': datetime.utcnow() + timedelta(hours=1)
    }
    
    token = jwt.encode(payload, 'test_secret_key', algorithm='HS256')
    
    return {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }

@pytest.fixture
def sample_medical_data() -> Dict[str, Any]:
    """Sample medical data for testing."""
    return {
        'patient_id': 'P001',
        'symptoms': ['fever', 'cough', 'fatigue'],
        'vital_signs': {
            'temperature': 101.5,
            'heart_rate': 95,
            'blood_pressure': '120/80',
            'respiratory_rate': 18
        },
        'medical_history': ['hypertension', 'diabetes'],
        'medications': ['metformin', 'lisinopril'],
        'allergies': ['penicillin'],
        'age': 45,
        'gender': 'male'
    }

@pytest.fixture
def sample_image_data() -> bytes:
    """Sample medical image data for testing."""
    # Create a simple test image (1x1 pixel PNG)
    return b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\tpHYs\x00\x00\x0b\x13\x00\x00\x0b\x13\x01\x00\x9a\x9c\x18\x00\x00\x00\nIDATx\x9cc\xf8\x00\x00\x00\x01\x00\x01\x00\x00\x00\x00IEND\xaeB`\x82'

@pytest.fixture
async def mock_database():
    """Mock database for testing."""
    class MockDatabase:
        def __init__(self):
            self.users = {}
            self.patients = {}
            self.conversations = {}
            self.analytics = {}
            self.rollback_called = False
        
        async def create_user(self, user_data: Dict[str, Any]) -> str:
            user_id = f"user_{len(self.users) + 1}"
            self.users[user_id] = user_data
            return user_id
        
        async def get_user(self, user_id: str) -> Dict[str, Any]:
            return self.users.get(user_id)
        
        async def create_patient(self, patient_data: Dict[str, Any]) -> str:
            patient_id = f"patient_{len(self.patients) + 1}"
            self.patients[patient_id] = patient_data
            return patient_id
        
        async def get_patient(self, patient_id: str) -> Dict[str, Any]:
            return self.patients.get(patient_id)
        
        async def store_conversation(self, conversation_data: Dict[str, Any]) -> str:
            conv_id = f"conv_{len(self.conversations) + 1}"
            self.conversations[conv_id] = conversation_data
            return conv_id
        
        async def get_conversation(self, conv_id: str) -> Dict[str, Any]:
            return self.conversations.get(conv_id)
        
        def rollback(self):
            """Mock rollback method"""
            self.rollback_called = True
    
    return MockDatabase()

@pytest.fixture
def performance_test_config() -> Dict[str, Any]:
    """Configuration for performance testing."""
    return {
        'concurrent_users': 100,
        'test_duration': 60,  # seconds
        'ramp_up_time': 10,   # seconds
        'response_time_threshold': 2.0,  # seconds
        'error_rate_threshold': 0.01,    # 1%
        'throughput_threshold': 50       # requests/second
    }

@pytest.fixture
def security_test_payloads() -> Dict[str, Any]:
    """Security test payloads for vulnerability testing."""
    return {
        'sql_injection': [
            "'; DROP TABLE users; --",
            "' OR '1'='1",
            "UNION SELECT * FROM users",
            "'; INSERT INTO users VALUES ('hacker', 'password'); --"
        ],
        'xss': [
            "<script>alert('XSS')</script>",
            "javascript:alert('XSS')",
            "<img src=x onerror=alert('XSS')>",
            "<svg onload=alert('XSS')>"
        ],
        'path_traversal': [
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32\\config\\sam",
            "....//....//....//etc/passwd"
        ],
        'command_injection': [
            "; ls -la",
            "| cat /etc/passwd",
            "& whoami",
            "`id`"
        ],
        'nosql_injection': [
            "'; return true; var dummy='",
            "'; return this.password.match(/.*/)//+%00",
            "admin'||'1'=='1"
        ]
    }

@pytest.fixture
def mock_external_services():
    """Mock external services for isolated testing."""
    class MockExternalServices:
        def __init__(self):
            self.email_service = AsyncMock()
            self.sms_service = AsyncMock()
            self.file_storage = AsyncMock()
            self.notification_service = AsyncMock()
            
        async def send_email(self, to: str, subject: str, body: str) -> bool:
            return True
            
        async def send_sms(self, to: str, message: str) -> bool:
            return True
            
        async def upload_file(self, file_data: bytes, filename: str) -> str:
            return f"https://storage.example.com/{filename}"
            
        async def send_notification(self, user_id: str, message: str) -> bool:
            return True
    
    return MockExternalServices()

@pytest.fixture
def test_metrics_collector():
    """Collect metrics during testing."""
    class MetricsCollector:
        def __init__(self):
            self.metrics = {
                'response_times': [],
                'error_counts': {},
                'request_counts': {},
                'memory_usage': [],
                'cpu_usage': []
            }
        
        def record_response_time(self, endpoint: str, time: float):
            self.metrics['response_times'].append({
                'endpoint': endpoint,
                'time': time,
                'timestamp': datetime.utcnow()
            })
        
        def record_error(self, endpoint: str, error_type: str):
            key = f"{endpoint}:{error_type}"
            self.metrics['error_counts'][key] = self.metrics['error_counts'].get(key, 0) + 1
        
        def record_request(self, endpoint: str, method: str):
            key = f"{method} {endpoint}"
            self.metrics['request_counts'][key] = self.metrics['request_counts'].get(key, 0) + 1
        
        def get_summary(self) -> Dict[str, Any]:
            avg_response_time = sum(m['time'] for m in self.metrics['response_times']) / len(self.metrics['response_times']) if self.metrics['response_times'] else 0
            
            return {
                'total_requests': sum(self.metrics['request_counts'].values()),
                'total_errors': sum(self.metrics['error_counts'].values()),
                'average_response_time': avg_response_time,
                'endpoints_tested': len(set(m['endpoint'] for m in self.metrics['response_times']))
            }
    
    return MetricsCollector()

# Test data generators
@pytest.fixture
def user_factory():
    """Factory for creating test users."""
    def create_user(**kwargs):
        defaults = {
            'id': f'user_{datetime.utcnow().timestamp()}',
            'email': 'test@example.com',
            'username': 'testuser',
            'full_name': 'Test User',
            'role': 'patient',
            'is_active': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        defaults.update(kwargs)
        return defaults
    
    return create_user

@pytest.fixture
def patient_factory():
    """Factory for creating test patients."""
    def create_patient(**kwargs):
        defaults = {
            'id': f'patient_{datetime.utcnow().timestamp()}',
            'user_id': 'user_123',
            'date_of_birth': '1980-01-01',
            'gender': 'male',
            'phone': '+1234567890',
            'address': '123 Test St, Test City, TC 12345',
            'emergency_contact': 'Emergency Contact',
            'insurance_info': {'provider': 'Test Insurance', 'policy_number': '12345'},
            'medical_history': [],
            'allergies': [],
            'current_medications': []
        }
        defaults.update(kwargs)
        return defaults
    
    return create_patient

# Cleanup fixtures
@pytest.fixture(autouse=True)
async def cleanup_test_data():
    """Cleanup test data after each test."""
    yield
    # Cleanup logic here if needed
    pass

# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "performance: mark test as a performance test"
    )
    config.addinivalue_line(
        "markers", "security: mark test as a security test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )

def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers based on test paths."""
    for item in items:
        # Add markers based on test file location
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "performance" in str(item.fspath):
            item.add_marker(pytest.mark.performance)
        elif "security" in str(item.fspath):
            item.add_marker(pytest.mark.security)

# Custom test utilities
class TestUtils:
    """Utility functions for testing."""
    
    @staticmethod
    def assert_response_time(response_time: float, threshold: float = 2.0):
        """Assert that response time is within acceptable limits."""
        assert response_time < threshold, f"Response time {response_time}s exceeds threshold {threshold}s"
    
    @staticmethod
    def assert_no_sensitive_data(response_data: Any):
        """Assert that response doesn't contain sensitive information."""
        response_str = str(response_data).lower()
        sensitive_patterns = ['password', 'secret', 'key', 'token', 'ssn', 'credit_card']
        
        for pattern in sensitive_patterns:
            assert pattern not in response_str, f"Response contains sensitive data: {pattern}"
    
    @staticmethod
    def assert_sql_injection_safe(response_data: Any):
        """Assert that response is safe from SQL injection."""
        response_str = str(response_data).lower()
        sql_patterns = ['drop table', 'delete from', 'insert into', 'update set']
        
        for pattern in sql_patterns:
            assert pattern not in response_str, f"Response may indicate SQL injection vulnerability: {pattern}"

# Make TestUtils available globally
@pytest.fixture
def test_utils():
    """Provide test utilities."""
    return TestUtils()

@pytest.fixture
def sample_patient_context() -> Dict[str, Any]:
    """Sample patient context for testing."""
    return {
        "patient_id": "PAT001",
        "name": "John Doe",
        "age": 45,
        "gender": "male",
        "medical_history": {
            "conditions": ["hypertension", "diabetes"],
            "medications": ["metformin", "lisinopril"],
            "allergies": ["penicillin"]
        },
        "vital_signs": {
            "blood_pressure": "140/90",
            "heart_rate": 85,
            "temperature": 98.6
        }
    }

@pytest.fixture
def sample_clinical_findings() -> Dict[str, Any]:
    """Sample clinical findings for testing."""
    return {
        "chief_complaint": "Chest pain and shortness of breath",
        "symptoms": ["chest pain", "shortness of breath", "fatigue"],
        "examination": {
            "general": "Patient appears in mild distress",
            "cardiovascular": "Regular rate and rhythm, no murmurs",
            "respiratory": "Clear breath sounds bilaterally",
            "abdomen": "Soft, non-tender, non-distended"
        },
        "assessment": "Stable angina",
        "plan": "Continue current medications, follow up in 1 week"
    } 