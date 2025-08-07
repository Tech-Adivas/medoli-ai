"""
Startup script for Multi-Provider AI System
Tests the system and starts the server
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.multi_provider_ai import multi_provider_ai_manager
from app.core.config import settings
import uvicorn

async def test_system():
    """Test the multi-provider system"""
    print("🚀 Testing Multi-Provider AI System")
    print("=" * 50)
    
    try:
        # Initialize the system
        print("1. Initializing Multi-Provider AI Manager...")
        await multi_provider_ai_manager.initialize()
        
        # Check health status
        print("\n2. Checking Provider Health Status...")
        health_status = multi_provider_ai_manager.get_health_status()
        print(f"   Initialized: {health_status['initialized']}")
        print(f"   Available Providers: {health_status['available_providers']}")
        print(f"   Total Providers: {health_status['total_providers']}")
        
        # Test a simple response
        print("\n3. Testing Basic Response Generation...")
        response = await multi_provider_ai_manager.generate_response(
            prompt="What are the benefits of regular exercise?",
            language="en",
            use_ensemble=True
        )
        
        print(f"   ✅ Success!")
        print(f"   Provider: {response.provider}")
        print(f"   Model: {response.model_used}")
        print(f"   Confidence: {response.confidence:.2f}")
        print(f"   Latency: {response.latency_ms:.0f}ms")
        print(f"   Response Preview: {response.content[:100]}...")
        
        print(f"\n✅ System Test Completed Successfully!")
        return True
        
    except Exception as e:
        print(f"❌ System Test Failed: {str(e)}")
        return False

def start_server():
    """Start the FastAPI server"""
    print("\n🌐 Starting FastAPI Server...")
    print("=" * 50)
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )

async def main():
    """Main function"""
    print("🎯 Medora AI - Multi-Provider AI System")
    print("=" * 60)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Environment: {'Development' if settings.DEBUG else 'Production'}")
    print(f"Ensemble Mode: {settings.ENABLE_ENSEMBLE_MODE}")
    print(f"Ensemble Threshold: {settings.ENSEMBLE_THRESHOLD}")
    print(f"Max Ensemble Providers: {settings.MAX_ENSEMBLE_PROVIDERS}")
    print("=" * 60)
    
    # Test the system first
    success = await test_system()
    
    if success:
        print("\n🎉 System is ready! Starting server...")
        # Start the server
        start_server()
    else:
        print("\n❌ System test failed. Please check configuration and try again.")
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1) 