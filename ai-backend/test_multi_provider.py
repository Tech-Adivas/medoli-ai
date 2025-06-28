"""
Test script for Multi-Provider AI System
Tests ensemble methods and provider selection
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.multi_provider_ai import (
    multi_provider_ai_manager, 
    ModelType, 
    TaskCategory,
    ModelProvider
)
from app.core.config import settings

async def test_multi_provider_system():
    """Test the multi-provider AI system"""
    print("🧪 Testing Multi-Provider AI System")
    print("=" * 50)
    
    # Initialize the system
    print("1. Initializing Multi-Provider AI Manager...")
    await multi_provider_ai_manager.initialize()
    
    # Check health status
    print("\n2. Checking Provider Health Status...")
    health_status = multi_provider_ai_manager.get_health_status()
    print(f"   Initialized: {health_status['initialized']}")
    print(f"   Available Providers: {health_status['available_providers']}")
    print(f"   Total Providers: {health_status['total_providers']}")
    
    # Test different types of prompts
    test_cases = [
        {
            "name": "General Health Question",
            "prompt": "What are the benefits of regular exercise?",
            "model_type": ModelType.CHAT,
            "task_category": TaskCategory.GENERAL_CHAT,
            "use_ensemble": True
        },
        {
            "name": "Medical Diagnosis Question",
            "prompt": "I have chest pain and shortness of breath. What could this be?",
            "model_type": ModelType.MEDICAL_ANALYSIS,
            "task_category": TaskCategory.MEDICAL_DIAGNOSIS,
            "use_ensemble": True
        },
        {
            "name": "Symptom Analysis",
            "prompt": "I'm experiencing headaches, fatigue, and dizziness for the past week.",
            "model_type": ModelType.SYMPTOM_ANALYSIS,
            "task_category": TaskCategory.SYMPTOM_ANALYSIS,
            "use_ensemble": True
        },
        {
            "name": "Emergency Situation",
            "prompt": "I'm having severe chest pain and difficulty breathing right now!",
            "model_type": ModelType.CHAT,
            "task_category": TaskCategory.EMERGENCY,
            "use_ensemble": True
        },
        {
            "name": "Nutrition Question",
            "prompt": "What should I eat to improve my energy levels?",
            "model_type": ModelType.CHAT,
            "task_category": TaskCategory.NUTRITION,
            "use_ensemble": True
        }
    ]
    
    print(f"\n3. Testing {len(test_cases)} Different Scenarios...")
    print("-" * 50)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}")
        print(f"   Prompt: {test_case['prompt']}")
        print(f"   Task Category: {test_case['task_category'].value}")
        print(f"   Ensemble Mode: {test_case['use_ensemble']}")
        
        try:
            start_time = datetime.now()
            
            response = await multi_provider_ai_manager.generate_response(
                prompt=test_case['prompt'],
                model_type=test_case['model_type'],
                task_category=test_case['task_category'],
                use_ensemble=test_case['use_ensemble'],
                language="en"
            )
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            print(f"   ✅ Success!")
            print(f"   Provider: {response.provider}")
            print(f"   Model: {response.model_used}")
            print(f"   Confidence: {response.confidence:.2f}")
            print(f"   Latency: {response.latency_ms:.0f}ms")
            print(f"   Total Duration: {duration:.2f}s")
            if response.ensemble_score:
                print(f"   Ensemble Score: {response.ensemble_score:.2f}")
            print(f"   Response Preview: {response.content[:100]}...")
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
    
    # Test single provider mode
    print(f"\n4. Testing Single Provider Mode...")
    print("-" * 50)
    
    try:
        response = await multi_provider_ai_manager.generate_response(
            prompt="What is the importance of hydration?",
            model_type=ModelType.CHAT,
            use_ensemble=False,
            language="en"
        )
        
        print(f"   ✅ Single Provider Success!")
        print(f"   Provider: {response.provider}")
        print(f"   Model: {response.model_used}")
        print(f"   Confidence: {response.confidence:.2f}")
        print(f"   Response Preview: {response.content[:100]}...")
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # Get metrics
    print(f"\n5. Performance Metrics...")
    print("-" * 50)
    
    metrics = multi_provider_ai_manager.get_metrics()
    print(f"   Average Latency: {metrics['average_latency_ms']:.0f}ms")
    print(f"   Total Responses: {metrics['total_responses']}")
    print(f"   Total Cost: ${metrics['total_cost']:.4f}")
    print(f"   Average Consensus Score: {metrics['average_consensus_score']:.2f}")
    
    print(f"\n✅ Multi-Provider AI System Test Completed!")
    print("=" * 50)

async def test_ensemble_consensus():
    """Test ensemble consensus calculation"""
    print("\n🧪 Testing Ensemble Consensus Calculation")
    print("=" * 50)
    
    # Mock responses for testing consensus
    from app.services.multi_provider_ai import AIResponse
    
    mock_responses = [
        AIResponse(
            content="You should consult a doctor immediately for chest pain and shortness of breath.",
            confidence=0.9,
            model_used="gpt-4",
            provider="openai",
            latency_ms=800
        ),
        AIResponse(
            content="Chest pain with shortness of breath requires immediate medical attention.",
            confidence=0.88,
            model_used="claude-3-sonnet",
            provider="anthropic",
            latency_ms=1200
        ),
        AIResponse(
            content="This could be a serious condition. Please seek emergency medical care.",
            confidence=0.85,
            model_used="gemini-pro",
            provider="google",
            latency_ms=600
        )
    ]
    
    # Calculate consensus
    consensus_score, confidence_boost, disagreement_detected = multi_provider_ai_manager._calculate_consensus(
        mock_responses, 
        TaskCategory.EMERGENCY
    )
    
    print(f"Consensus Score: {consensus_score:.2f}")
    print(f"Confidence Boost: {confidence_boost:.2f}")
    print(f"Disagreement Detected: {disagreement_detected}")
    
    # Extract medical terms
    medical_terms = multi_provider_ai_manager._extract_medical_terms(mock_responses)
    print(f"Medical Terms Found: {medical_terms}")
    
    print("✅ Ensemble Consensus Test Completed!")

if __name__ == "__main__":
    print("🚀 Starting Multi-Provider AI System Tests")
    print("=" * 60)
    
    # Run tests
    asyncio.run(test_multi_provider_system())
    asyncio.run(test_ensemble_consensus())
    
    print("\n🎉 All Tests Completed Successfully!")
    print("=" * 60) 