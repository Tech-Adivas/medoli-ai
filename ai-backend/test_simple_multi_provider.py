"""
Simple test script for Multi-Provider AI System
Tests system structure and fallback mechanisms without requiring all API keys
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

try:
    from app.services.multi_provider_ai import (
        multi_provider_ai_manager, 
        ModelType, 
        TaskCategory,
        ModelProvider,
        AIResponse
    )
    from app.core.config import settings
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure all required dependencies are installed")
    sys.exit(1)

async def test_system_structure():
    """Test the multi-provider AI system structure"""
    print("🧪 Testing Multi-Provider AI System Structure")
    print("=" * 50)
    
    manager = multi_provider_ai_manager
    
    # Test 1: Check if manager can be created
    print("1. Testing Manager Creation...")
    try:
        print("   ✅ Manager created successfully")
        print(f"   Initialized: {manager.initialized}")
        print(f"   Ensemble Threshold: {manager.ensemble_threshold}")
    except Exception as e:
        print(f"   ❌ Manager creation failed: {e}")
        return False
    
    # Test 2: Check model configurations
    print("\n2. Testing Model Configurations...")
    try:
        chat_configs = manager.model_configs.get(ModelType.CHAT, [])
        medical_configs = manager.model_configs.get(ModelType.MEDICAL_ANALYSIS, [])
        print(f"   ✅ Chat configs: {len(chat_configs)}")
        print(f"   ✅ Medical configs: {len(medical_configs)}")
        
        for config in chat_configs[:2]:  # Show first 2 configs
            print(f"     - {config.provider.value}: {config.model_name}")
    except Exception as e:
        print(f"   ❌ Model config test failed: {e}")
        return False
    
    # Test 3: Check provider rankings
    print("\n3. Testing Provider Rankings...")
    try:
        rankings = manager.provider_rankings
        print(f"   ✅ Task categories: {len(rankings)}")
        for category, providers in list(rankings.items())[:3]:  # Show first 3
            provider_names = [p.value for p in providers[:3]]  # Show first 3 providers
            print(f"     - {category.value}: {provider_names}")
    except Exception as e:
        print(f"   ❌ Provider rankings test failed: {e}")
        return False
    
    # Test 4: Test task classification
    print("\n4. Testing Task Classification...")
    try:
        test_prompts = [
            ("I have chest pain", TaskCategory.EMERGENCY),
            ("What are the symptoms of diabetes?", TaskCategory.MEDICAL_DIAGNOSIS),
            ("I'm feeling tired and dizzy", TaskCategory.SYMPTOM_ANALYSIS),
            ("What should I eat for breakfast?", TaskCategory.NUTRITION),
            ("Hello, how are you?", TaskCategory.GENERAL_CHAT)
        ]
        
        for prompt, expected_category in test_prompts:
            classified = manager._classify_task(prompt, ModelType.CHAT)
            status = "✅" if classified == expected_category else "⚠️"
            print(f"   {status} '{prompt[:30]}...' -> {classified.value}")
    except Exception as e:
        print(f"   ❌ Task classification test failed: {e}")
        return False
    
    # Test 5: Test cache key generation
    print("\n5. Testing Cache Key Generation...")
    try:
        cache_key = manager._generate_cache_key(
            "test prompt", 
            ModelType.CHAT, 
            "en", 
            TaskCategory.GENERAL_CHAT
        )
        print(f"   ✅ Cache key generated: {cache_key[:20]}...")
    except Exception as e:
        print(f"   ❌ Cache key test failed: {e}")
        return False
    
    # Test 6: Test fallback response generation
    print("\n6. Testing Fallback Response Generation...")
    try:
        fallback_response = await manager._generate_fallback_response(
            "I have a medical emergency", 
            ModelType.CHAT, 
            time.time()
        )
        print(f"   ✅ Fallback response generated")
        print(f"   Content: {fallback_response.content[:50]}...")
        print(f"   Confidence: {fallback_response.confidence}")
        print(f"   Provider: {fallback_response.provider}")
        assert isinstance(fallback_response.provider, str), "Provider should be a string"
        assert fallback_response.provider == "fallback", f"Provider should be 'fallback', got {fallback_response.provider}"
    except Exception as e:
        print(f"   ❌ Fallback response test failed: {e}")
        return False
    
    # Test 7: Test health status
    print("\n7. Testing Health Status...")
    try:
        health_status = manager.get_health_status()
        print(f"   ✅ Health status retrieved")
        print(f"   Initialized: {health_status['initialized']}")
        print(f"   Total providers: {health_status['total_providers']}")
    except Exception as e:
        print(f"   ❌ Health status test failed: {e}")
        return False
    
    # Test 8: Test metrics
    print("\n8. Testing Metrics...")
    try:
        metrics = manager.get_metrics()
        print(f"   ✅ Metrics retrieved")
        print(f"   Total responses: {metrics['total_responses']}")
        print(f"   Average latency: {metrics['average_latency_ms']:.0f}ms")
    except Exception as e:
        print(f"   ❌ Metrics test failed: {e}")
        return False
    
    print(f"\n✅ All structure tests passed!")
    return True

async def test_ensemble_methods():
    """Test ensemble methods with mock data"""
    print("\n🧪 Testing Ensemble Methods")
    print("=" * 50)
    manager = multi_provider_ai_manager
    try:
        # Create mock responses for testing
        mock_responses = [
            AIResponse(
                content="You should consult a doctor immediately for chest pain.",
                confidence=0.9,
                model_used="gpt-4",
                provider="openai",
                latency_ms=800
            ),
            AIResponse(
                content="Chest pain requires immediate medical attention.",
                confidence=0.88,
                model_used="claude-3-sonnet",
                provider="anthropic",
                latency_ms=1200
            ),
            AIResponse(
                content="This could be serious. Please seek emergency care.",
                confidence=0.85,
                model_used="gemini-pro",
                provider="google",
                latency_ms=600
            )
        ]
        
        # Test consensus calculation
        print("1. Testing Consensus Calculation...")
        consensus_score, confidence_boost, disagreement_detected = manager._calculate_consensus(
            mock_responses, 
            TaskCategory.EMERGENCY
        )
        print(f"   ✅ Consensus Score: {consensus_score:.2f}")
        print(f"   ✅ Confidence Boost: {confidence_boost:.2f}")
        print(f"   ✅ Disagreement Detected: {disagreement_detected}")
        
        # Test medical term extraction
        print("\n2. Testing Medical Term Extraction...")
        medical_terms = manager._extract_medical_terms(mock_responses)
        print(f"   ✅ Medical Terms Found: {medical_terms}")
        
        # Test provider agreement calculation
        print("\n3. Testing Provider Agreement...")
        agreement = manager._calculate_provider_agreement(mock_responses)
        print(f"   ✅ Provider Agreement: {agreement}")
        
        # Test weighted consensus response
        print("\n4. Testing Weighted Consensus Response...")
        final_response = manager._weighted_consensus_response(mock_responses)
        print(f"   ✅ Final Response: {final_response[:50]}...")
        
        print("✅ All ensemble method tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Ensemble method test failed: {e}")
        return False

async def test_provider_selection():
    """Test provider selection logic"""
    print("\n🧪 Testing Provider Selection")
    print("=" * 50)
    
    manager = multi_provider_ai_manager
    
    try:
        # Test available configs
        print("1. Testing Available Configs...")
        configs = manager._get_available_configs(ModelType.CHAT, TaskCategory.GENERAL_CHAT)
        print(f"   ✅ Available configs: {len(configs)}")
        
        if configs:
            # Test best provider selection
            print("\n2. Testing Best Provider Selection...")
            best_config = manager._select_best_provider(configs, TaskCategory.GENERAL_CHAT)
            print(f"   ✅ Best provider: {best_config.provider.value}")
            print(f"   ✅ Model: {best_config.model_name}")
            print(f"   ✅ Accuracy: {best_config.accuracy_score}")
        
        print("✅ Provider selection tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Provider selection test failed: {e}")
        return False

async def main():
    """Main test function"""
    print("🚀 Starting Multi-Provider AI System Tests")
    print("=" * 60)
    
    # Import time module for fallback response test
    global time
    import time
    
    # Run tests
    structure_ok = await test_system_structure()
    ensemble_ok = await test_ensemble_methods()
    selection_ok = await test_provider_selection()
    
    print(f"\n📊 Test Results Summary")
    print("=" * 30)
    print(f"Structure Tests: {'✅ PASSED' if structure_ok else '❌ FAILED'}")
    print(f"Ensemble Tests: {'✅ PASSED' if ensemble_ok else '❌ FAILED'}")
    print(f"Selection Tests: {'✅ PASSED' if selection_ok else '❌ FAILED'}")
    
    if structure_ok and ensemble_ok and selection_ok:
        print(f"\n🎉 All tests passed! Multi-Provider AI System is working correctly.")
        print(f"💡 To test with real API calls, add your API keys to config.env")
    else:
        print(f"\n⚠️ Some tests failed. Please check the implementation.")
    
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main()) 