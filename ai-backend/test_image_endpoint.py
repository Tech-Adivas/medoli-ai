#!/usr/bin/env python3
"""
Test script to check if the /api/analyze-medical-image endpoint is working correctly
"""

import asyncio
import base64
import json
import time
from pathlib import Path
import httpx

async def test_image_analysis_endpoint():
    """Test the image analysis endpoint"""
    
    # Test image (you can replace this with any test image)
    test_image_path = Path("uploads/sample_report.jpg")
    
    if not test_image_path.exists():
        print("❌ Test image not found. Please ensure uploads/sample_report.jpg exists.")
        return
    
    # Read and encode image
    with open(test_image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode('utf-8')
    
    # Test payload
    payload = {
        "image_data": image_data,
        "image_type": "general",
        "description": "Test medical image analysis",
        "patient_context": {
            "age": 35,
            "gender": "female",
            "symptoms": "none"
        }
    }
    
    print("🔬 Testing /api/analyze-medical-image endpoint...")
    print(f"📷 Using image: {test_image_path}")
    print(f"📊 Image size: {len(image_data)} characters (base64)")
    
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            start_time = time.time()
            
            response = await client.post(
                "http://localhost:8080/api/analyze-medical-image",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            latency_ms = (time.time() - start_time) * 1000
            
            print(f"⏱️  Response time: {latency_ms:.2f}ms")
            print(f"📡 HTTP Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Endpoint responded successfully!")
                print(f"🤖 Provider used: {result.get('provider', 'unknown')}")
                print(f"🎯 Confidence: {result.get('confidence', 'unknown')}")
                print(f"📝 Analysis length: {len(result.get('analysis', ''))} characters")
                print(f"🔧 Model used: {result.get('model_used', 'unknown')}")
                
                # Check if MedGemma was used
                if result.get('provider') == 'medgemma':
                    print("🎉 SUCCESS: MedGemma was used for analysis!")
                else:
                    print(f"⚠️  MedGemma was not used. Provider: {result.get('provider')}")
                
                # Show first 200 characters of analysis
                analysis = result.get('analysis', '')
                if analysis:
                    print(f"\n📋 Analysis preview:\n{analysis[:200]}...")
                
            else:
                print(f"❌ Endpoint failed with status {response.status_code}")
                print(f"Error: {response.text}")
                
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")

async def test_health_endpoint():
    """Test the health endpoint to check if backend is running"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get("http://localhost:8080/health")
            if response.status_code == 200:
                result = response.json()
                print("✅ Backend is healthy!")
                print(f"🤖 AI models loaded: {result.get('ai_models_loaded', False)}")
                return True
            else:
                print(f"❌ Backend health check failed: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Cannot connect to backend: {str(e)}")
        return False

async def main():
    """Main test function"""
    print("🚀 Starting image analysis endpoint test...")
    print("=" * 50)
    
    # First check if backend is running
    if not await test_health_endpoint():
        print("\n❌ Backend is not running. Please start the backend first:")
        print("   python main.py")
        return
    
    print("\n" + "=" * 50)
    
    # Test the image analysis endpoint
    await test_image_analysis_endpoint()
    
    print("\n" + "=" * 50)
    print("🏁 Test completed!")

if __name__ == "__main__":
    asyncio.run(main()) 