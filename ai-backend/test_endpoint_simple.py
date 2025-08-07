#!/usr/bin/env python3
"""
Simple test to check if the /api/analyze-medical-image endpoint works
"""

import asyncio
import base64
import json
import time
from pathlib import Path
import httpx

async def test_endpoint():
    """Test the endpoint"""
    
    # Check if backend is running
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:8080/health")
            if response.status_code != 200:
                print("❌ Backend is not running or not healthy")
                return
            print("✅ Backend is running")
    except Exception as e:
        print(f"❌ Cannot connect to backend: {e}")
        print("Please start the backend with: python main.py")
        return
    
    # Test image
    test_image_path = Path("uploads/sample_report.jpg")
    if not test_image_path.exists():
        print("❌ Test image not found. Creating a simple test...")
        # Create a simple test without image
        payload = {
            "image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",  # 1x1 pixel
            "image_type": "general",
            "description": "Test image analysis",
            "patient_context": {}
        }
    else:
        print(f"📷 Using test image: {test_image_path}")
        with open(test_image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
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

if __name__ == "__main__":
    asyncio.run(test_endpoint()) 