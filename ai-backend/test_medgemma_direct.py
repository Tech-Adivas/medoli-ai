#!/usr/bin/env python3
"""
Direct test of MedGemma service
"""

import asyncio
import base64
from pathlib import Path
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

async def test_medgemma_direct():
    """Test MedGemma service directly"""
    
    try:
        from app.services.medgemma_service import medgemma_service
        
        print("🔬 Testing MedGemma service directly...")
        
        # Check if service is available
        print(f"📊 Service available: {medgemma_service.is_available()}")
        print(f"🔧 Initialized: {medgemma_service.initialized}")
        
        # Get health status
        health = medgemma_service.get_health_status()
        print(f"🏥 Health status: {health}")
        
        # Test with a simple text prompt
        print("\n📝 Testing text generation...")
        result = await medgemma_service.generate_medical_text(
            prompt="What are the common symptoms of diabetes?",
            task_type="general_medical"
        )
        
        print(f"✅ Text generation result: {result['success']}")
        if result['success']:
            print(f"📄 Response length: {len(result['response'])} characters")
            print(f"🎯 Confidence: {result['confidence']}")
            print(f"⏱️  Latency: {result['latency_ms']:.2f}ms")
            print(f"🔧 Model used: {result['model_used']}")
            print(f"📋 Response preview: {result['response'][:200]}...")
        else:
            print(f"❌ Error: {result['error']}")
        
        # Test image analysis if we have a test image
        test_image_path = Path("uploads/sample_report.jpg")
        if test_image_path.exists():
            print("\n🖼️  Testing image analysis...")
            
            with open(test_image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')
            
            image_result = await medgemma_service.analyze_medical_image(
                image_data=image_data,
                prompt="Analyze this medical image",
                task_type="image_analysis"
            )
            
            print(f"✅ Image analysis result: {image_result['success']}")
            if image_result['success']:
                print(f"📄 Response length: {len(image_result['response'])} characters")
                print(f"🎯 Confidence: {image_result['confidence']}")
                print(f"⏱️  Latency: {image_result['latency_ms']:.2f}ms")
                print(f"🔧 Model used: {image_result['model_used']}")
                print(f"📋 Response preview: {image_result['response'][:200]}...")
            else:
                print(f"❌ Error: {image_result['error']}")
        else:
            print("\n⚠️  No test image found at uploads/sample_report.jpg")
        
        print("\n🏁 MedGemma direct test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_medgemma_direct()) 