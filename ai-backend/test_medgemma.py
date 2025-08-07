#!/usr/bin/env python3
"""
MedGemma Integration Test Script
Tests the MedGemma model integration for medical AI tasks
"""

import asyncio
import base64
import json
import os
import sys
import time
from typing import Dict, Any

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

# Import required modules
from app.core.config import settings
from app.services.medgemma_service import medgemma_service
from app.services.multi_provider_ai import MultiProviderAIManager, ModelType, ModelProvider

class MedGemmaTester:
    """Test MedGemma integration"""
    
    def __init__(self):
        self.ai_manager = MultiProviderAIManager()
        self.test_results = {}
        
    async def initialize(self):
        """Initialize the test environment"""
        print("🔧 Initializing MedGemma Test Environment...")
        
        # Initialize MedGemma service
        print("📥 Initializing MedGemma Service...")
        medgemma_success = await medgemma_service.initialize()
        if medgemma_success:
            print("✅ MedGemma Service initialized successfully")
        else:
            print("❌ MedGemma Service initialization failed")
        
        # Initialize AI Manager
        print("📥 Initializing Multi-Provider AI Manager...")
        await self.ai_manager.initialize()
        print("✅ AI Manager initialized successfully")
        
        return medgemma_success
    
    def load_test_image(self, image_path: str) -> str:
        """Load and encode test image"""
        try:
            with open(image_path, 'rb') as f:
                image_data = f.read()
            return base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            print(f"❌ Failed to load image {image_path}: {e}")
            return None
    
    async def test_medgemma_direct(self, image_path: str):
        """Test MedGemma service directly"""
        print("\n🔍 Testing MedGemma Service Directly...")
        
        if not medgemma_service.is_available():
            print("❌ MedGemma service not available")
            return False
        
        # Test image analysis
        image_data = self.load_test_image(image_path)
        if not image_data:
            return False
        
        prompt = "Please analyze this medical image and provide a detailed description of what you see, including any potential medical conditions, abnormalities, or areas of concern."
        
        try:
            start_time = time.time()
            
            result = await medgemma_service.analyze_medical_image(
                image_data=image_data,
                prompt=prompt,
                task_type="image_analysis"
            )
            
            latency_ms = (time.time() - start_time) * 1000
            
            if result['success']:
                print("✅ MedGemma Direct Test Results:")
                print(f"   📝 Response: {result['response'][:200]}...")
                print(f"   ⏱️  Latency: {latency_ms:.0f}ms")
                print(f"   🤖 Model: {result['model_used']}")
                print(f"   📊 Confidence: {result['confidence']:.2f}")
                return True
            else:
                print(f"❌ MedGemma Direct Test Failed: {result['error']}")
                return False
                
        except Exception as e:
            print(f"❌ MedGemma Direct Test Exception: {e}")
            return False
    
    async def test_medgemma_via_manager(self, image_path: str):
        """Test MedGemma through the AI manager"""
        print("\n🔍 Testing MedGemma via AI Manager...")
        
        image_data = self.load_test_image(image_path)
        if not image_data:
            return False
        
        prompt = "Please analyze this medical image and provide a detailed description of what you see, including any potential medical conditions, abnormalities, or areas of concern."
        
        try:
            start_time = time.time()
            
            response = await self.ai_manager.chat(
                message=prompt,
                model_type=ModelType.IMAGE_ANALYSIS,
                context={
                    'image_data': image_data,
                    'image_type': 'medical',
                    'description': 'Medical image for analysis'
                },
                language='en'
            )
            
            latency_ms = (time.time() - start_time) * 1000
            
            print("✅ MedGemma via AI Manager Test Results:")
            print(f"   📝 Response: {response.get('content', '')[:200]}...")
            print(f"   ⏱️  Latency: {latency_ms:.0f}ms")
            print(f"   🤖 Model: {response.get('model_used', '')}")
            print(f"   📊 Confidence: {response.get('confidence', 0.0):.2f}")
            print(f"   🔧 Provider: {response.get('provider', '')}")
            return True
            
        except Exception as e:
            print(f"❌ MedGemma via AI Manager Test Failed: {e}")
            return False
    
    async def test_medgemma_text_generation(self):
        """Test MedGemma text generation"""
        print("\n🔍 Testing MedGemma Text Generation...")
        
        if not medgemma_service.is_available():
            print("❌ MedGemma service not available")
            return False
        
        # Test symptom analysis
        symptoms = "I have been experiencing chest pain, shortness of breath, and fatigue for the past week."
        
        try:
            start_time = time.time()
            
            result = await medgemma_service.analyze_symptoms(
                symptoms=symptoms,
                language='en'
            )
            
            latency_ms = (time.time() - start_time) * 1000
            
            if result['success']:
                print("✅ MedGemma Text Generation Test Results:")
                print(f"   📝 Response: {result['response'][:200]}...")
                print(f"   ⏱️  Latency: {latency_ms:.0f}ms")
                print(f"   🤖 Model: {result['model_used']}")
                print(f"   📊 Confidence: {result['confidence']:.2f}")
                return True
            else:
                print(f"❌ MedGemma Text Generation Test Failed: {result['error']}")
                return False
                
        except Exception as e:
            print(f"❌ MedGemma Text Generation Test Exception: {e}")
            return False
    
    async def test_medgemma_health_status(self):
        """Test MedGemma health status"""
        print("\n🔍 Testing MedGemma Health Status...")
        
        health_status = medgemma_service.get_health_status()
        
        print("📊 MedGemma Health Status:")
        for key, value in health_status.items():
            status_icon = "✅" if value else "❌"
            print(f"   {status_icon} {key}: {value}")
        
        return health_status['available']
    
    async def test_all_medgemma_functionality(self, image_path: str):
        """Test all MedGemma functionality"""
        print(f"\n📸 Testing MedGemma with image: {image_path}")
        
        if not os.path.exists(image_path):
            print(f"❌ Test image not found: {image_path}")
            return False
        
        tests = [
            ("Health Status", self.test_medgemma_health_status()),
            ("Text Generation", self.test_medgemma_text_generation()),
            ("Direct Image Analysis", self.test_medgemma_direct(image_path)),
            ("AI Manager Integration", self.test_medgemma_via_manager(image_path))
        ]
        
        results = {}
        
        for test_name, test_coro in tests:
            print(f"\n{'='*60}")
            print(f"Testing: {test_name}")
            print('='*60)
            
            try:
                success = await test_coro
                results[test_name] = success
            except Exception as e:
                print(f"❌ {test_name} test failed with exception: {e}")
                results[test_name] = False
        
        # Print summary
        print(f"\n{'='*60}")
        print("📊 MEDGEMMA TEST SUMMARY")
        print('='*60)
        
        successful = sum(1 for success in results.values() if success)
        total = len(results)
        
        print(f"✅ Successful: {successful}/{total}")
        print(f"❌ Failed: {total - successful}/{total}")
        
        for test_name, success in results.items():
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"   {status} {test_name}")
        
        # Save results
        self.save_results(results)
        
        return successful == total
    
    def save_results(self, results: Dict[str, bool]):
        """Save test results to file"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"medgemma_test_results_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\n💾 Results saved to: {filename}")

async def main():
    """Main test function"""
    print("🚀 Starting MedGemma Integration Tests")
    print("="*50)
    
    # Initialize tester
    tester = MedGemmaTester()
    initialization_success = await tester.initialize()
    
    if not initialization_success:
        print("❌ Failed to initialize test environment")
        return
    
    # Test with sample image
    image_path = "uploads/sample_report.jpg"
    
    if os.path.exists(image_path):
        await tester.test_all_medgemma_functionality(image_path)
    else:
        print(f"⚠️  Test image not found: {image_path}")
        print("Testing text generation only...")
        await tester.test_medgemma_text_generation()
    
    print("\n🎉 MedGemma testing completed!")

if __name__ == "__main__":
    # Check if we're in the right directory
    if not os.path.exists("app"):
        print("❌ Please run this script from the ai-backend directory")
        sys.exit(1)
    
    # Run the tests
    asyncio.run(main()) 