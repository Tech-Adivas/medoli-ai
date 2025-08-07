#!/usr/bin/env python3
"""
Verification Script for Medora AI Backend Setup
Checks that all required files are present and AI core is properly configured
"""

import os
import sys
from pathlib import Path

def check_file_exists(file_path, description):
    """Check if a file exists and report status"""
    if Path(file_path).exists():
        print(f"✅ {description}: {file_path}")
        return True
    else:
        print(f"❌ {description}: {file_path} - MISSING")
        return False

def check_directory_exists(dir_path, description):
    """Check if a directory exists and report status"""
    if Path(dir_path).exists():
        print(f"✅ {description}: {dir_path}")
        return True
    else:
        print(f"❌ {description}: {dir_path} - MISSING")
        return False

def main():
    """Main verification function"""
    print("🔍 Medora AI Backend Setup Verification")
    print("=" * 50)
    
    all_good = True
    
    # Check main application files
    print("\n📁 Main Application Files:")
    all_good &= check_file_exists("main.py", "Main FastAPI Application")
    all_good &= check_file_exists("requirements.txt", "Python Dependencies")
    all_good &= check_file_exists("config.env.example", "Example Configuration")
    all_good &= check_file_exists("start_ai_backend.py", "Startup Script")
    all_good &= check_file_exists("test_ai_core.py", "AI Core Test Suite")
    all_good &= check_file_exists("AI_CORE_README.md", "AI Core Documentation")
    
    # Check app directory structure
    print("\n📁 App Directory Structure:")
    all_good &= check_directory_exists("app", "App Directory")
    all_good &= check_directory_exists("app/core", "Core Configuration")
    all_good &= check_directory_exists("app/services", "Services Directory")
    all_good &= check_directory_exists("app/models", "Models Directory")
    
    # Check core files
    print("\n🔧 Core Configuration Files:")
    all_good &= check_file_exists("app/core/config.py", "Configuration Settings")
    
    # Check service files
    print("\n🤖 AI Service Files:")
    all_good &= check_file_exists("app/services/ai_core.py", "AI Core Service")
    all_good &= check_file_exists("app/services/medical_ai.py", "Medical AI Service")
    all_good &= check_file_exists("app/services/ai_conversation.py", "AI Conversation Service")
    
    # Check if config.env exists
    print("\n⚙️ Configuration:")
    if check_file_exists("config.env", "Configuration File"):
        # Check if API keys are set
        try:
            with open("config.env", 'r') as f:
                content = f.read()
                if "your_openai_api_key_here" in content:
                    print("⚠️ OpenAI API key not set in config.env")
                else:
                    print("✅ OpenAI API key appears to be configured")
        except Exception as e:
            print(f"⚠️ Could not read config.env: {e}")
    else:
        print("⚠️ config.env not found - run: cp config.env.example config.env")
        all_good = False
    
    # Try to import AI core
    print("\n🧪 AI Core Import Test:")
    try:
        sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))
        from app.services.ai_core import ai_model_manager, ModelType
        print("✅ AI Core imports successfully")
        
        # Check if AI core has required methods
        required_methods = [
            'initialize', 'generate_response', 'get_health_status', 
            'get_metrics', '_setup_model_configs'
        ]
        
        for method in required_methods:
            if hasattr(ai_model_manager, method):
                print(f"✅ AI Core has {method} method")
            else:
                print(f"❌ AI Core missing {method} method")
                all_good = False
                
    except ImportError as e:
        print(f"❌ Failed to import AI Core: {e}")
        all_good = False
    except Exception as e:
        print(f"❌ Error testing AI Core: {e}")
        all_good = False
    
    # Summary
    print("\n" + "=" * 50)
    if all_good:
        print("🎉 All files present and AI Core properly configured!")
        print("\n📋 Next Steps:")
        print("1. Set your API keys in config.env")
        print("2. Run: python test_ai_core.py")
        print("3. Run: python start_ai_backend.py")
    else:
        print("⚠️ Some issues found. Please check the missing files above.")
        print("\n🔧 To fix:")
        print("1. Ensure all files are present")
        print("2. Set up config.env with your API keys")
        print("3. Install dependencies: pip install -r requirements.txt")
    
    return all_good

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 