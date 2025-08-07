#!/usr/bin/env python3
"""
Startup Script for Medora AI Backend
Handles initialization, dependency checks, and graceful startup
"""

import os
import sys
import asyncio
import subprocess
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        "fastapi",
        "uvicorn", 
        "openai",
        "anthropic",
        "pydantic",
        "structlog"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - MISSING")
    
    if missing_packages:
        print(f"\n⚠️ Missing packages: {', '.join(missing_packages)}")
        print("Installing missing packages...")
        
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", *missing_packages
            ])
            print("✅ Dependencies installed successfully")
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            print("Please run: pip install -r requirements.txt")
            return False
    
    return True

def check_configuration():
    """Check if configuration file exists and has required values"""
    print("\n🔧 Checking configuration...")
    
    config_file = Path("config.env")
    
    if not config_file.exists():
        print("❌ config.env not found")
        print("Creating config.env from template...")
        
        try:
            # Copy example config
            example_config = Path("config.env.example")
            if example_config.exists():
                with open(example_config, 'r') as f:
                    content = f.read()
                
                with open(config_file, 'w') as f:
                    f.write(content)
                
                print("✅ config.env created from template")
                print("⚠️ Please edit config.env with your API keys before starting")
                return False
            else:
                print("❌ config.env.example not found")
                return False
        except Exception as e:
            print(f"❌ Failed to create config.env: {e}")
            return False
    
    # Check for required API keys
    with open(config_file, 'r') as f:
        content = f.read()
    
    if "your_openai_api_key_here" in content:
        print("⚠️ Please set your OpenAI API key in config.env")
        return False
    
    print("✅ Configuration looks good")
    return True

def load_environment():
    """Load environment variables from config.env"""
    print("\n🌍 Loading environment variables...")
    
    try:
        from dotenv import load_dotenv
        load_dotenv("config.env")
        print("✅ Environment variables loaded")
    except ImportError:
        print("⚠️ python-dotenv not installed, using system environment")
    except Exception as e:
        print(f"❌ Failed to load environment: {e}")
        return False
    
    return True

async def test_ai_core():
    """Test AI core initialization"""
    print("\n🤖 Testing AI Core...")
    
    try:
        # Add app directory to path
        sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))
        
        from app.services.ai_core import ai_model_manager
        
        await ai_model_manager.initialize()
        
        health = ai_model_manager.get_health_status()
        print(f"✅ AI Core initialized successfully")
        print(f"📊 Health Status: {health}")
        
        return True
    except Exception as e:
        print(f"❌ AI Core test failed: {e}")
        return False

def start_server():
    """Start the FastAPI server"""
    print("\n🚀 Starting Medora AI Backend...")
    
    try:
        import uvicorn
        from app.core.config import settings
        
        print(f"📍 Server will start on {settings.HOST}:{settings.PORT}")
        print(f"🔗 Health check: http://{settings.HOST}:{settings.PORT}/health")
        print(f"📊 AI Metrics: http://{settings.HOST}:{settings.PORT}/ai/metrics")
        print(f"📚 API Docs: http://{settings.HOST}:{settings.PORT}/docs")
        
        print("\n" + "="*50)
        print("🎉 Medora AI Backend is starting...")
        print("Press Ctrl+C to stop the server")
        print("="*50)
        
        uvicorn.run(
            "main:app",
            host=settings.HOST,
            port=settings.PORT,
            reload=settings.DEBUG,
            log_level=settings.LOG_LEVEL.lower()
        )
        
    except ImportError as e:
        print(f"❌ Failed to import server dependencies: {e}")
        print("Please ensure all dependencies are installed")
        return False
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return False

async def main():
    """Main startup function"""
    print("🚀 Medora AI Backend Startup")
    print("=" * 50)
    
    # Step 1: Check dependencies
    if not check_dependencies():
        return False
    
    # Step 2: Check configuration
    if not check_configuration():
        print("\n⚠️ Configuration incomplete. Please:")
        print("1. Edit config.env with your API keys")
        print("2. Run this script again")
        return False
    
    # Step 3: Load environment
    if not load_environment():
        return False
    
    # Step 4: Test AI core
    if not await test_ai_core():
        print("\n⚠️ AI Core test failed. Please:")
        print("1. Check your API keys in config.env")
        print("2. Ensure you have internet connectivity")
        print("3. Run this script again")
        return False
    
    # Step 5: Start server
    return start_server()

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        if not success:
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Startup failed: {e}")
        sys.exit(1) 