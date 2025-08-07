"""
Mock Services for Development and Testing
Provides fallback responses when real AI services are not available
"""

import time
import random
from typing import Dict, Any, List, Optional
from datetime import datetime

class MockAIService:
    """Mock AI service for development and testing"""
    
    def __init__(self):
        self.name = "Mock AI Service"
        self.status = "available"
    
    async def send_message(self, message: str, language: str = "en") -> str:
        """Mock message response"""
        await self._simulate_delay()
        
        responses = [
            f"I understand you said: '{message}'. This is a mock response from the AI service.",
            f"Thank you for your message: '{message}'. I'm currently in mock mode.",
            f"Mock AI response to: '{message}'. Please configure real API keys for full functionality.",
            f"Processing your request: '{message}'. This is a development mock response."
        ]
        
        return random.choice(responses)
    
    async def analyze_symptoms(self, symptoms: str) -> Dict[str, Any]:
        """Mock symptom analysis"""
        await self._simulate_delay()
        
        return {
            "analysis": f"Based on your symptoms: '{symptoms}', I recommend consulting with a healthcare professional for proper diagnosis. This is a mock analysis.",
            "confidence": 0.6,
            "urgency": "medium",
            "recommendations": [
                "Consult a doctor",
                "Monitor symptoms",
                "Rest and hydrate",
                "This is a mock response - configure real AI services for accurate analysis"
            ],
            "timestamp": datetime.now().isoformat()
        }
    
    async def _simulate_delay(self, min_delay: float = 0.1, max_delay: float = 0.5):
        """Simulate processing delay"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)

class MockLangChainService:
    """Mock LangChain service for development and testing"""
    
    def __init__(self):
        self.name = "Mock LangChain Service"
        self.status = "available"
    
    async def get_service_status(self) -> Dict[str, Any]:
        """Mock service status"""
        return {
            "initialized": True,
            "langchain_available": True,
            "llm_models": ["mock-gpt-4", "mock-claude-3"],
            "chains": {
                "medical": ["mock-medical-chain"],
                "document": ["mock-document-chain"],
                "speaker": ["mock-speaker-chain"]
            },
            "agents": ["mock-medical-expert", "mock-document-processor"],
            "tools": ["mock-medical-tool", "mock-analysis-tool"],
            "vector_stores": ["mock-vector-store"],
            "memory_systems": ["mock-memory-system"]
        }
    
    async def medical_symptom_analysis(self, symptoms: str, context: str = "") -> Dict[str, Any]:
        """Mock medical symptom analysis"""
        await self._simulate_delay()
        
        return {
            "result": {
                "analysis": f"Mock LangChain analysis of symptoms: '{symptoms}'. This is a development response.",
                "recommendations": ["Mock recommendation 1", "Mock recommendation 2"]
            },
            "chain_used": "mock-medical-chain",
            "agent_used": "mock-medical-expert",
            "processing_time_ms": random.uniform(100, 500),
            "confidence": 0.7,
            "metadata": {
                "mock": True,
                "timestamp": datetime.now().isoformat()
            },
            "answer": f"Mock LangChain response to: {symptoms}",
            "analysis": f"Mock analysis of symptoms: {symptoms}"
        }
    
    async def _simulate_delay(self, min_delay: float = 0.1, max_delay: float = 0.3):
        """Simulate processing delay"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)

class MockRAGService:
    """Mock RAG service for development and testing"""
    
    def __init__(self):
        self.name = "Mock RAG Service"
        self.status = "available"
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Mock health status"""
        return {
            "initialized": True,
            "vector_store_available": True,
            "embedding_model_available": True,
            "document_count": 1000,
            "collections": ["mock-medical-docs", "mock-clinical-guidelines"]
        }
    
    async def query_medical_knowledge(self, query: str, **kwargs) -> Dict[str, Any]:
        """Mock medical knowledge query"""
        await self._simulate_delay()
        
        return {
            "query": query,
            "response": f"Mock RAG response to: '{query}'. This is a development response from the mock RAG service.",
            "confidence_score": random.uniform(0.6, 0.9),
            "sources_used": ["mock-medical-doc-1", "mock-clinical-guideline-2"],
            "processing_time_ms": random.uniform(200, 800),
            "retrieved_documents_count": random.randint(3, 8),
            "metadata": {
                "mock": True,
                "timestamp": datetime.now().isoformat(),
                "query_type": "mock-medical-query"
            }
        }
    
    async def _simulate_delay(self, min_delay: float = 0.2, max_delay: float = 0.6):
        """Simulate processing delay"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)

class MockWebSocketService:
    """Mock WebSocket service for development and testing"""
    
    def __init__(self):
        self.name = "Mock WebSocket Service"
        self.status = "available"
        self.connected = False
    
    async def connect(self) -> bool:
        """Mock connection"""
        await self._simulate_delay(0.1, 0.3)
        self.connected = True
        return True
    
    def is_connected(self) -> bool:
        """Check connection status"""
        return self.connected
    
    def disconnect(self):
        """Mock disconnection"""
        self.connected = False
    
    async def send_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Mock message sending"""
        await self._simulate_delay()
        
        return {
            "message": f"Mock WebSocket response to: {message.get('message', 'Unknown message')}",
            "session_id": message.get('sessionId', 'mock-session'),
            "timestamp": datetime.now().isoformat(),
            "mock": True
        }
    
    async def _simulate_delay(self, min_delay: float = 0.05, max_delay: float = 0.2):
        """Simulate processing delay"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)

# Create singleton instances
mock_ai_service = MockAIService()
mock_langchain_service = MockLangChainService()
mock_rag_service = MockRAGService()
mock_websocket_service = MockWebSocketService() 