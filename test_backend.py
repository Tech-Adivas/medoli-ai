#!/usr/bin/env python3
"""
Test script to verify AI backend services work correctly
"""
import sys
import os
sys.path.append('/home/ubuntu/medora-ai/ai-backend')

def test_imports():
    """Test that all new services can be imported without errors"""
    print("Testing AI Backend Service Imports...")
    
    try:
        from app.database import create_tables, get_db
        print("✅ Database service imported successfully")
    except Exception as e:
        print(f"❌ Database import failed: {e}")
        return False
    
    try:
        from app.websocket_manager import manager, handle_websocket_message
        print("✅ WebSocket manager imported successfully")
    except Exception as e:
        print(f"❌ WebSocket manager import failed: {e}")
        return False
    
    try:
        from app.services.voice_ai import VoiceAIService
        print("✅ Voice AI service imported successfully")
    except Exception as e:
        print(f"❌ Voice AI service import failed: {e}")
        return False
    
    try:
        from app.services.compliance_audit import compliance_service
        print("✅ Compliance service imported successfully")
    except Exception as e:
        print(f"❌ Compliance service import failed: {e}")
        return False
    
    try:
        from app.core.encryption import EncryptionService
        print("✅ Encryption service imported successfully")
    except Exception as e:
        print(f"❌ Encryption service import failed: {e}")
        return False
    
    try:
        from app.services.rural_innovations import RuralInnovationService
        print("✅ Rural innovations service imported successfully")
    except Exception as e:
        print(f"❌ Rural innovations service import failed: {e}")
        return False
    
    try:
        from app.models.medical import NutritionSuggestion
        print("✅ NutritionSuggestion model imported successfully")
    except Exception as e:
        print(f"❌ NutritionSuggestion model import failed: {e}")
        return False
    
    return True

def test_service_initialization():
    """Test that services can be initialized"""
    print("\nTesting Service Initialization...")
    
    try:
        from app.services.voice_ai import VoiceAIService
        voice_service = VoiceAIService()
        print("✅ Voice AI service initialized successfully")
    except Exception as e:
        print(f"❌ Voice AI service initialization failed: {e}")
        return False
    
    try:
        from app.core.encryption import EncryptionService
        encryption_service = EncryptionService()
        print("✅ Encryption service initialized successfully")
    except Exception as e:
        print(f"❌ Encryption service initialization failed: {e}")
        return False
    
    try:
        from app.services.rural_innovations import RuralInnovationService
        rural_service = RuralInnovationService()
        print("✅ Rural innovations service initialized successfully")
    except Exception as e:
        print(f"❌ Rural innovations service initialization failed: {e}")
        return False
    
    return True

def test_main_app():
    """Test that main.py can be imported without errors"""
    print("\nTesting Main Application...")
    
    try:
        import main
        print("✅ Main application imported successfully")
        return True
    except Exception as e:
        print(f"❌ Main application import failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting AI Backend Tests...\n")
    
    os.chdir('/home/ubuntu/medora-ai/ai-backend')
    
    success = True
    success &= test_imports()
    success &= test_service_initialization()
    success &= test_main_app()
    
    if success:
        print("\n🎉 All AI Backend tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some AI Backend tests failed!")
        sys.exit(1)
