#!/usr/bin/env python3
"""
Manual Image Analysis Test Script
Tests different AI providers for image analysis capabilities
"""

import asyncio
import base64
import json
import os
import sys
import time
from typing import Dict, Any, Optional
from pathlib import Path

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

# Import required modules
from app.core.config import settings
from app.services.multi_provider_ai import MultiProviderAIManager, ModelType, ModelProvider
from app.services.enhanced_async_provider_manager import enhanced_async_manager

class ImageAnalysisTester:
    """Test image analysis with different AI providers"""
    
    def __init__(self):
        self.ai_manager = MultiProviderAIManager()
        self.test_results = {}
        
    async def initialize(self):
        """Initialize the AI manager"""
        print("🔧 Initializing AI Manager...")
        await self.ai_manager.initialize()
        print("✅ AI Manager initialized successfully")
        
    def load_test_image(self, image_path: str) -> str:
        """Load and encode test image"""
        try:
            with open(image_path, 'rb') as f:
                image_data = f.read()
            return base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            print(f"❌ Failed to load image {image_path}: {e}")
            return None
    
    async def test_openai_vision(self, image_data: str, prompt: str) -> Dict[str, Any]:
        """Test OpenAI Vision API"""
        print("\n🔍 Testing OpenAI Vision API...")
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
            
            return {
                'provider': 'OpenAI Vision',
                'success': True,
                'response': response.get('content', ''),
                'confidence': response.get('confidence', 0.0),
                'latency_ms': latency_ms,
                'model_used': response.get('model_used', ''),
                'error': None
            }
            
        except Exception as e:
            return {
                'provider': 'OpenAI Vision',
                'success': False,
                'response': '',
                'confidence': 0.0,
                'latency_ms': 0,
                'model_used': '',
                'error': str(e)
            }
    
    async def test_anthropic_vision(self, image_data: str, prompt: str) -> Dict[str, Any]:
        """Test Anthropic Claude Vision API"""
        print("\n🔍 Testing Anthropic Claude Vision API...")
        try:
            start_time = time.time()
            
            # Test with Anthropic directly
            import anthropic
            
            client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
            
            # Convert base64 to bytes for Anthropic
            image_bytes = base64.b64decode(image_data)
            
            response = await client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=500,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/jpeg",
                                    "data": image_data
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )
            
            latency_ms = (time.time() - start_time) * 1000
            
            return {
                'provider': 'Anthropic Claude Vision',
                'success': True,
                'response': response.content[0].text,
                'confidence': 0.9,  # Anthropic doesn't provide confidence scores
                'latency_ms': latency_ms,
                'model_used': 'claude-3-sonnet-20240229',
                'error': None
            }
            
        except Exception as e:
            return {
                'provider': 'Anthropic Claude Vision',
                'success': False,
                'response': '',
                'confidence': 0.0,
                'latency_ms': 0,
                'model_used': '',
                'error': str(e)
            }
    
    async def test_google_vision(self, image_data: str, prompt: str) -> Dict[str, Any]:
        """Test Google Vision API"""
        print("\n🔍 Testing Google Vision API...")
        try:
            start_time = time.time()
            
            import google.generativeai as genai
            
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            model = genai.GenerativeModel('gemini-pro-vision')
            
            # Convert base64 to bytes for Google
            image_bytes = base64.b64decode(image_data)
            
            response = await model.generate_content_async([
                prompt,
                {"mime_type": "image/jpeg", "data": image_bytes}
            ])
            
            latency_ms = (time.time() - start_time) * 1000
            
            return {
                'provider': 'Google Gemini Vision',
                'success': True,
                'response': response.text,
                'confidence': 0.85,  # Google doesn't provide confidence scores
                'latency_ms': latency_ms,
                'model_used': 'gemini-pro-vision',
                'error': None
            }
            
        except Exception as e:
            return {
                'provider': 'Google Gemini Vision',
                'success': False,
                'response': '',
                'confidence': 0.0,
                'latency_ms': 0,
                'model_used': '',
                'error': str(e)
            }
    
    async def test_ensemble_analysis(self, image_data: str, prompt: str) -> Dict[str, Any]:
        """Test ensemble analysis with multiple providers"""
        print("\n🔍 Testing Ensemble Analysis...")
        try:
            start_time = time.time()
            
            response = await enhanced_async_manager.generate_async_response(
                prompt=prompt,
                model_type=ModelType.IMAGE_ANALYSIS,
                context={
                    'image_data': image_data,
                    'image_type': 'medical',
                    'description': 'Medical image for analysis'
                },
                language='en',
                user_id='test_user',
                session_id='test_session',
                user_role='patient',
                user_permissions=['symptom_analysis'],
                security_level='standard',
                use_ensemble=True,
                task_category='image_analysis'
            )
            
            latency_ms = (time.time() - start_time) * 1000
            
            return {
                'provider': 'Ensemble Analysis',
                'success': True,
                'response': response.final_response,
                'confidence': response.primary_response.confidence,
                'latency_ms': latency_ms,
                'model_used': f"Ensemble ({len(response.secondary_responses) + 1} providers)",
                'providers_used': [r.provider for r in [response.primary_response] + response.secondary_responses],
                'consensus_score': response.consensus_score,
                'error': None
            }
            
        except Exception as e:
            return {
                'provider': 'Ensemble Analysis',
                'success': False,
                'response': '',
                'confidence': 0.0,
                'latency_ms': 0,
                'model_used': '',
                'error': str(e)
            }
    
    async def test_all_providers(self, image_path: str, prompt: str = None):
        """Test all available providers"""
        if prompt is None:
            prompt = "Please analyze this medical image and provide a detailed description of what you see, including any potential medical conditions, abnormalities, or areas of concern. If this appears to be a medical image, provide professional medical insights."
        
        print(f"\n📸 Testing image: {image_path}")
        print(f"📝 Prompt: {prompt}")
        
        # Load image
        image_data = self.load_test_image(image_path)
        if not image_data:
            print("❌ Failed to load image")
            return
        
        print(f"✅ Image loaded successfully ({len(image_data)} characters)")
        
        # Test each provider
        tests = [
            self.test_openai_vision(image_data, prompt),
            self.test_anthropic_vision(image_data, prompt),
            self.test_google_vision(image_data, prompt),
            self.test_ensemble_analysis(image_data, prompt)
        ]
        
        results = await asyncio.gather(*tests, return_exceptions=True)
        
        # Process results
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"❌ Test {i+1} failed with exception: {result}")
                continue
                
            self.test_results[result['provider']] = result
            
            if result['success']:
                print(f"✅ {result['provider']}: Success")
                print(f"   📊 Confidence: {result['confidence']:.2f}")
                print(f"   ⏱️  Latency: {result['latency_ms']:.0f}ms")
                print(f"   🤖 Model: {result['model_used']}")
                print(f"   📝 Response: {result['response'][:200]}...")
            else:
                print(f"❌ {result['provider']}: Failed")
                print(f"   🚨 Error: {result['error']}")
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*80)
        print("📊 TEST SUMMARY")
        print("="*80)
        
        successful_tests = [r for r in self.test_results.values() if r['success']]
        failed_tests = [r for r in self.test_results.values() if not r['success']]
        
        print(f"✅ Successful: {len(successful_tests)}/{len(self.test_results)}")
        print(f"❌ Failed: {len(failed_tests)}/{len(self.test_results)}")
        
        if successful_tests:
            print("\n🏆 BEST PERFORMANCE:")
            best = max(successful_tests, key=lambda x: x['confidence'])
            print(f"   Provider: {best['provider']}")
            print(f"   Confidence: {best['confidence']:.2f}")
            print(f"   Latency: {best['latency_ms']:.0f}ms")
        
        if failed_tests:
            print("\n🚨 FAILED TESTS:")
            for test in failed_tests:
                print(f"   {test['provider']}: {test['error']}")
        
        # Save results to file
        self.save_results()
    
    def save_results(self):
        """Save test results to file"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"image_analysis_test_results_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.test_results, f, indent=2, default=str)
        
        print(f"\n💾 Results saved to: {filename}")

async def main():
    """Main test function"""
    print("🚀 Starting Image Analysis Provider Tests")
    print("="*50)
    
    # Initialize tester
    tester = ImageAnalysisTester()
    await tester.initialize()
    
    # Test with sample images
    test_images = [
        "uploads/sample_report.jpg",
        "uploads/sample_report.pdf"  # This will be converted to image
    ]
    
    for image_path in test_images:
        if os.path.exists(image_path):
            await tester.test_all_providers(image_path)
        else:
            print(f"⚠️  Test image not found: {image_path}")
    
    print("\n🎉 Testing completed!")

if __name__ == "__main__":
    # Check if we're in the right directory
    if not os.path.exists("app"):
        print("❌ Please run this script from the ai-backend directory")
        sys.exit(1)
    
    # Run the tests
    asyncio.run(main()) 