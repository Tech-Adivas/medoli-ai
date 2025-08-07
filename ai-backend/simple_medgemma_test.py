#!/usr/bin/env python3
"""
Simple MedGemma Integration Test
"""

import asyncio
import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.medgemma_service import medgemma_service

async def test_medgemma():
    """Test MedGemma service"""
    print("🔧 Testing MedGemma Service...")
    
    # Initialize
    success = await medgemma_service.initialize()
    print(f"Initialization: {'✅ Success' if success else '❌ Failed'}")
    
    # Check health
    health = medgemma_service.get_health_status()
    print(f"Health Status: {health}")
    
    # Test text generation
    if success:
        print("\n📝 Testing text generation...")
        result = await medgemma_service.chat("What are the symptoms of diabetes?")
        print(f"Text Generation: {'✅ Success' if result['success'] else '❌ Failed'}")
        if result['success']:
            print(f"Response: {result['response'][:200]}...")
    
    print("\n🎉 Test completed!")

if __name__ == "__main__":
    asyncio.run(test_medgemma()) 