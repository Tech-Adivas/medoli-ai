#!/usr/bin/env python3
"""
Simple test script to verify basic functionality without API calls
"""

import asyncio
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_basic_imports():
    """Test basic imports without API calls"""
    print("Testing basic imports...")
    
    try:
        # Test config
        from app.core.config import settings
        print("✓ Config loaded successfully")
        
        # Test models
        from app.models.conversation import ConversationMessage, AIResponse
        print("✓ Conversation models imported")
        
        from app.models.medical import MedicalAnalysis, SymptomAnalysis
        print("✓ Medical models imported")
        
        from app.models.user import User, UserCreate
        print("✓ User models imported")
        
        # Test services (without initialization)
        from app.services.compliance_audit import ComplianceAuditService
        print("✓ Compliance audit service imported")
        
        from app.services.voice_ai import VoiceAIService
        print("✓ Voice AI service imported")
        
        from app.websocket_manager import WebSocketManager
        print("✓ WebSocket manager imported")
        
        print("\n🎉 All basic imports successful!")
        return True
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

async def test_config_values():
    """Test configuration values"""
    print("\nTesting configuration...")
    
    try:
        from app.core.config import settings
        
        print(f"✓ HOST: {settings.HOST}")
        print(f"✓ PORT: {settings.PORT}")
        print(f"✓ DEBUG: {settings.DEBUG}")
        print(f"✓ LOG_LEVEL: {settings.LOG_LEVEL}")
        print(f"✓ ALLOWED_ORIGINS: {settings.ALLOWED_ORIGINS}")
        
        print("🎉 Configuration test successful!")
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

async def test_model_creation():
    """Test model creation"""
    print("\nTesting model creation...")
    
    try:
        from app.models.conversation import ConversationMessage, AIResponse
        from app.models.medical import MedicalAnalysis
        from app.models.user import UserCreate
        
        # Test conversation message
        msg = ConversationMessage(
            message="Hello, I have a medical question",
            language="en"
        )
        print("✓ ConversationMessage created")
        
        # Test AI response
        response = AIResponse(
            response="I'm here to help with your medical question",
            confidence=0.9,
            intent="medical_question"
        )
        print("✓ AIResponse created")
        
        # Test medical analysis
        analysis = MedicalAnalysis(
            analysis_id="test_123",
            user_id="user_123",
            image_type="xray",
            analysis_result={"finding": "normal"},
            ai_explanation="No abnormalities detected",
            confidence_score=0.95,
            severity_level="low"
        )
        print("✓ MedicalAnalysis created")
        
        # Test user creation
        user = UserCreate(
            email="test@example.com",
            name="Test User",
            password="password123"
        )
        print("✓ UserCreate created")
        
        print("🎉 Model creation test successful!")
        return True
        
    except Exception as e:
        print(f"❌ Model creation error: {e}")
        return False

async def main():
    """Run all tests"""
    print("🚀 Starting simple tests...\n")
    
    tests = [
        test_basic_imports(),
        test_config_values(),
        test_model_creation()
    ]
    
    results = await asyncio.gather(*tests, return_exceptions=True)
    
    print("\n" + "="*50)
    print("📊 Test Results:")
    
    passed = 0
    total = len(results)
    
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            print(f"❌ Test {i+1} failed: {result}")
        elif result:
            print(f"✓ Test {i+1} passed")
            passed += 1
        else:
            print(f"❌ Test {i+1} failed")
    
    print(f"\n🎯 {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Ready to start the server.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    asyncio.run(main()) 