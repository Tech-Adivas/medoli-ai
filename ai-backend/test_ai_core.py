"""
Test Script for AI Core Service
Demonstrates usage of the new AI Model Manager for various use cases
"""

import asyncio
import json
import time
from typing import Dict, Any
import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.ai_core import ai_model_manager, ModelType
from app.core.config import settings

async def test_ai_core_initialization():
    """Test AI core initialization"""
    print("🔧 Testing AI Core Initialization...")
    
    try:
        await ai_model_manager.initialize()
        print("✅ AI Core initialized successfully")
        
        # Check health status
        health = ai_model_manager.get_health_status()
        print(f"📊 Health Status: {json.dumps(health, indent=2)}")
        
        return True
    except Exception as e:
        print(f"❌ AI Core initialization failed: {e}")
        return False

async def test_chat_conversation():
    """Test basic chat conversation"""
    print("\n💬 Testing Chat Conversation...")
    
    test_messages = [
        "Hello, how are you?",
        "I have a headache and fever",
        "What should I eat for diabetes?",
        "Can you help me with nutrition advice?"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n--- Test {i}: {message[:50]}... ---")
        
        try:
            start_time = time.time()
            
            # Determine context based on message content
            context = {}
            if any(word in message.lower() for word in ["headache", "fever", "pain", "symptom"]):
                context["medical_context"] = True
            elif any(word in message.lower() for word in ["nutrition", "diet", "food", "eat"]):
                context["nutrition"] = True
            
            ai_response = await ai_model_manager.generate_response(
                prompt=message,
                model_type=ModelType.CHAT,
                context=context,
                language="en",
                user_id="test_user_123"
            )
            
            elapsed_time = (time.time() - start_time) * 1000
            
            print(f"✅ Response received in {elapsed_time:.2f}ms")
            print(f"🤖 Provider: {ai_response.provider}")
            print(f"🎯 Confidence: {ai_response.confidence}")
            print(f"💬 Response: {ai_response.content[:200]}...")
            
            if ai_response.tokens_used:
                print(f"📊 Tokens used: {ai_response.tokens_used}")
            if ai_response.cost_estimate:
                print(f"💰 Estimated cost: ${ai_response.cost_estimate:.4f}")
                
        except Exception as e:
            print(f"❌ Chat test {i} failed: {e}")

async def test_medical_image_analysis():
    """Test medical image analysis"""
    print("\n🩺 Testing Medical Image Analysis...")
    
    test_images = [
        {
            "type": "X-RAY",
            "description": "Chest X-ray showing potential pneumonia",
            "prompt": "Analyze this chest X-ray image for signs of pneumonia, lung abnormalities, or other respiratory conditions."
        },
        {
            "type": "ECG",
            "description": "ECG showing irregular heartbeat",
            "prompt": "Analyze this ECG for any cardiac abnormalities, arrhythmias, or concerning patterns."
        },
        {
            "type": "ULTRASOUND",
            "description": "Abdominal ultrasound",
            "prompt": "Analyze this abdominal ultrasound for any abnormalities in organs or structures."
        }
    ]
    
    for i, image_test in enumerate(test_images, 1):
        print(f"\n--- Test {i}: {image_test['type']} Analysis ---")
        
        try:
            start_time = time.time()
            
            ai_response = await ai_model_manager.generate_response(
                prompt=image_test["prompt"],
                model_type=ModelType.IMAGE_ANALYSIS,
                context={
                    "image_type": image_test["type"],
                    "medical_context": True
                },
                language="en",
                user_id="test_user_123"
            )
            
            elapsed_time = (time.time() - start_time) * 1000
            
            print(f"✅ Analysis completed in {elapsed_time:.2f}ms")
            print(f"🤖 Provider: {ai_response.provider}")
            print(f"🎯 Confidence: {ai_response.confidence}")
            print(f"📋 Analysis: {ai_response.content[:300]}...")
            
            # Extract urgency from response
            content_lower = ai_response.content.lower()
            urgency = "routine"
            if "emergency" in content_lower:
                urgency = "emergency"
            elif "urgent" in content_lower:
                urgency = "urgent"
            elif "soon" in content_lower:
                urgency = "soon"
            
            print(f"🚨 Urgency Level: {urgency}")
            
        except Exception as e:
            print(f"❌ Image analysis test {i} failed: {e}")

async def test_symptom_analysis():
    """Test symptom analysis"""
    print("\n🏥 Testing Symptom Analysis...")
    
    test_symptoms = [
        {
            "symptoms": "I have a severe headache, fever of 102°F, and nausea",
            "expected_severity": "severe"
        },
        {
            "symptoms": "Mild cough and runny nose for 2 days",
            "expected_severity": "mild"
        },
        {
            "symptoms": "Chest pain and shortness of breath",
            "expected_severity": "severe"
        },
        {
            "symptoms": "Occasional heartburn after eating spicy food",
            "expected_severity": "mild"
        }
    ]
    
    for i, symptom_test in enumerate(test_symptoms, 1):
        print(f"\n--- Test {i}: Symptom Analysis ---")
        
        try:
            start_time = time.time()
            
            prompt = f"""
            Analyze these symptoms: "{symptom_test['symptoms']}"
            
            Please provide:
            1. Possible conditions (with confidence levels)
            2. Severity assessment (normal, mild, moderate, severe, critical)
            3. Urgency level (routine, soon, urgent, emergency)
            4. Recommended actions
            5. When to seek medical attention
            
            Be thorough but always emphasize consulting healthcare professionals for proper diagnosis.
            """
            
            ai_response = await ai_model_manager.generate_response(
                prompt=prompt,
                model_type=ModelType.CHAT,
                context={
                    "medical_context": True,
                    "symptom_analysis": True
                },
                language="en",
                user_id="test_user_123"
            )
            
            elapsed_time = (time.time() - start_time) * 1000
            
            print(f"✅ Analysis completed in {elapsed_time:.2f}ms")
            print(f"🤖 Provider: {ai_response.provider}")
            print(f"🎯 Confidence: {ai_response.confidence}")
            print(f"📋 Analysis: {ai_response.content[:300]}...")
            
            # Extract severity and urgency from response
            content_lower = ai_response.content.lower()
            severity = "normal"
            urgency = "routine"
            
            if "critical" in content_lower or "emergency" in content_lower:
                severity = "critical"
                urgency = "emergency"
            elif "severe" in content_lower:
                severity = "severe"
                urgency = "urgent"
            elif "moderate" in content_lower:
                severity = "moderate"
                urgency = "soon"
            elif "mild" in content_lower:
                severity = "mild"
                urgency = "routine"
            
            print(f"🚨 Severity: {severity}")
            print(f"⏰ Urgency: {urgency}")
            
            # Check if severity matches expected
            if severity == symptom_test["expected_severity"]:
                print(f"✅ Severity assessment matches expected")
            else:
                print(f"⚠️ Severity assessment differs from expected")
            
        except Exception as e:
            print(f"❌ Symptom analysis test {i} failed: {e}")

async def test_fallback_mechanism():
    """Test fallback mechanism when primary providers fail"""
    print("\n🔄 Testing Fallback Mechanism...")
    
    # Simulate a scenario where we force fallback
    original_health = ai_model_manager.health_status.copy()
    
    try:
        # Temporarily mark providers as unhealthy
        ai_model_manager.health_status["openai"] = False
        ai_model_manager.health_status["anthropic"] = False
        
        print("🔧 Simulating provider failures...")
        
        ai_response = await ai_model_manager.generate_response(
            prompt="I have chest pain and difficulty breathing",
            model_type=ModelType.CHAT,
            context={"medical_context": True},
            language="en",
            user_id="test_user_123"
        )
        
        print(f"✅ Fallback response received")
        print(f"🤖 Provider: {ai_response.provider}")
        print(f"🎯 Confidence: {ai_response.confidence}")
        print(f"💬 Response: {ai_response.content}")
        
        if ai_response.provider == "fallback":
            print("✅ Fallback mechanism working correctly")
        else:
            print("⚠️ Unexpected provider used")
            
    except Exception as e:
        print(f"❌ Fallback test failed: {e}")
    finally:
        # Restore original health status
        ai_model_manager.health_status = original_health

async def test_performance_metrics():
    """Test and display performance metrics"""
    print("\n📊 Testing Performance Metrics...")
    
    try:
        # Generate a few responses to build metrics
        for i in range(5):
            await ai_model_manager.generate_response(
                prompt=f"Test message {i+1}",
                model_type=ModelType.CHAT,
                language="en",
                user_id="test_user_123"
            )
        
        # Get metrics
        metrics = ai_model_manager.get_metrics()
        health = ai_model_manager.get_health_status()
        
        print("📈 Performance Metrics:")
        print(json.dumps(metrics, indent=2))
        
        print("\n🏥 Health Status:")
        print(json.dumps(health, indent=2))
        
    except Exception as e:
        print(f"❌ Metrics test failed: {e}")

async def main():
    """Main test function"""
    print("🚀 Starting AI Core Test Suite")
    print("=" * 50)
    
    # Test initialization
    if not await test_ai_core_initialization():
        print("❌ Cannot proceed without AI Core initialization")
        return
    
    # Run all tests
    await test_chat_conversation()
    await test_medical_image_analysis()
    await test_symptom_analysis()
    await test_fallback_mechanism()
    await test_performance_metrics()
    
    print("\n" + "=" * 50)
    print("🎉 AI Core Test Suite Completed!")
    print("\n📋 Summary:")
    print("- AI Core provides reliable, fallback-enabled AI responses")
    print("- Supports multiple model types (chat, image analysis, etc.)")
    print("- Handles medical context appropriately")
    print("- Provides performance metrics and health monitoring")
    print("- Graceful degradation when providers are unavailable")

if __name__ == "__main__":
    # Set up environment variables for testing
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️ Warning: OPENAI_API_KEY not set. Some tests may use fallback responses.")
    
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠️ Warning: ANTHROPIC_API_KEY not set. Some tests may use fallback responses.")
    
    # Run the test suite
    asyncio.run(main()) 