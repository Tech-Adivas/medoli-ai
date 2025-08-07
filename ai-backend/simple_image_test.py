#!/usr/bin/env python3
"""
Simple Image Analysis Test Script
Tests individual AI providers directly for image analysis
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

async def test_openai_vision(image_path: str):
    """Test OpenAI Vision API directly"""
    print("\n🔍 Testing OpenAI Vision API...")
    
    try:
        import openai
        
        # Load and encode image
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        # Initialize OpenAI client
        client = openai.AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )
        
        prompt = "Please analyze this medical image and provide a detailed description of what you see, including any potential medical conditions, abnormalities, or areas of concern."
        
        start_time = time.time()
        
        response = await client.chat.completions.create(
            model="gpt-4-vision-preview",
            messages=[
                {
                    "role": "system",
                    "content": "You are a medical AI assistant. Analyze medical images professionally and provide detailed insights."
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_data}"
                            }
                        },
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                }
            ],
            max_tokens=500,
            temperature=0.3
        )
        
        latency_ms = (time.time() - start_time) * 1000
        
        print("✅ OpenAI Vision API Test Results:")
        print(f"   📝 Response: {response.choices[0].message.content}")
        print(f"   ⏱️  Latency: {latency_ms:.0f}ms")
        print(f"   🤖 Model: gpt-4-vision-preview")
        print(f"   🔑 API Key: {settings.OPENAI_API_KEY[:20]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ OpenAI Vision API Test Failed: {e}")
        return False

async def test_anthropic_vision(image_path: str):
    """Test Anthropic Claude Vision API directly"""
    print("\n🔍 Testing Anthropic Claude Vision API...")
    
    try:
        import anthropic
        
        # Load and encode image
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        # Initialize Anthropic client
        client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        
        prompt = "Please analyze this medical image and provide a detailed description of what you see, including any potential medical conditions, abnormalities, or areas of concern."
        
        start_time = time.time()
        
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
        
        print("✅ Anthropic Claude Vision API Test Results:")
        print(f"   📝 Response: {response.content[0].text}")
        print(f"   ⏱️  Latency: {latency_ms:.0f}ms")
        print(f"   🤖 Model: claude-3-sonnet-20240229")
        print(f"   🔑 API Key: {settings.ANTHROPIC_API_KEY[:20]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Anthropic Claude Vision API Test Failed: {e}")
        return False

async def test_google_vision(image_path: str):
    """Test Google Gemini Vision API directly"""
    print("\n🔍 Testing Google Gemini Vision API...")
    
    try:
        import google.generativeai as genai
        
        # Load image as bytes
        with open(image_path, 'rb') as f:
            image_bytes = f.read()
        
        # Configure Google AI
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        model = genai.GenerativeModel('gemini-pro-vision')
        
        prompt = "Please analyze this medical image and provide a detailed description of what you see, including any potential medical conditions, abnormalities, or areas of concern."
        
        start_time = time.time()
        
        response = await model.generate_content_async([
            prompt,
            {"mime_type": "image/jpeg", "data": image_bytes}
        ])
        
        latency_ms = (time.time() - start_time) * 1000
        
        print("✅ Google Gemini Vision API Test Results:")
        print(f"   📝 Response: {response.text}")
        print(f"   ⏱️  Latency: {latency_ms:.0f}ms")
        print(f"   🤖 Model: gemini-pro-vision")
        print(f"   🔑 API Key: {settings.GOOGLE_API_KEY[:20]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Google Gemini Vision API Test Failed: {e}")
        return False

async def test_cohere_vision(image_path: str):
    """Test Cohere Vision API directly"""
    print("\n🔍 Testing Cohere Vision API...")
    
    try:
        import cohere
        
        # Load and encode image
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        # Initialize Cohere client
        client = cohere.AsyncClient(api_key=settings.COHERE_API_KEY)
        
        prompt = "Please analyze this medical image and provide a detailed description of what you see, including any potential medical conditions, abnormalities, or areas of concern."
        
        start_time = time.time()
        
        response = await client.chat(
            message=prompt,
            files=[{"data": image_data, "mime_type": "image/jpeg"}],
            model="command-r-plus",
            temperature=0.3
        )
        
        latency_ms = (time.time() - start_time) * 1000
        
        print("✅ Cohere Vision API Test Results:")
        print(f"   📝 Response: {response.text}")
        print(f"   ⏱️  Latency: {latency_ms:.0f}ms")
        print(f"   🤖 Model: command-r-plus")
        print(f"   🔑 API Key: {settings.COHERE_API_KEY[:20]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Cohere Vision API Test Failed: {e}")
        return False

async def test_mistral_vision(image_path: str):
    """Test Mistral Vision API directly"""
    print("\n🔍 Testing Mistral Vision API...")
    
    try:
        import mistralai
        from mistralai.client import MistralClient
        from mistralai.models.chat_completion import ChatMessage
        
        # Load and encode image
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        # Initialize Mistral client
        client = MistralClient(api_key=settings.MISTRAL_API_KEY)
        
        prompt = "Please analyze this medical image and provide a detailed description of what you see, including any potential medical conditions, abnormalities, or areas of concern."
        
        start_time = time.time()
        
        response = client.chat(
            model="mistral-large-latest",
            messages=[
                ChatMessage(
                    role="user",
                    content=[
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_data}"
                            }
                        },
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                )
            ],
            max_tokens=500,
            temperature=0.3
        )
        
        latency_ms = (time.time() - start_time) * 1000
        
        print("✅ Mistral Vision API Test Results:")
        print(f"   📝 Response: {response.choices[0].message.content}")
        print(f"   ⏱️  Latency: {latency_ms:.0f}ms")
        print(f"   🤖 Model: mistral-large-latest")
        print(f"   🔑 API Key: {settings.MISTRAL_API_KEY[:20]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Mistral Vision API Test Failed: {e}")
        return False

async def main():
    """Main test function"""
    print("🚀 Starting Individual AI Provider Tests")
    print("="*50)
    
    # Test image path
    image_path = "uploads/sample_report.jpg"
    
    if not os.path.exists(image_path):
        print(f"❌ Test image not found: {image_path}")
        print("Please ensure the test image exists in the uploads directory")
        return
    
    print(f"📸 Using test image: {image_path}")
    
    # Test each provider
    tests = [
        ("OpenAI Vision", test_openai_vision),
        ("Anthropic Claude Vision", test_anthropic_vision),
        ("Google Gemini Vision", test_google_vision),
        ("Cohere Vision", test_cohere_vision),
        ("Mistral Vision", test_mistral_vision)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"Testing: {test_name}")
        print('='*60)
        
        try:
            success = await test_func(image_path)
            results[test_name] = success
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results[test_name] = False
    
    # Print summary
    print(f"\n{'='*60}")
    print("📊 TEST SUMMARY")
    print('='*60)
    
    successful = sum(1 for success in results.values() if success)
    total = len(results)
    
    print(f"✅ Successful: {successful}/{total}")
    print(f"❌ Failed: {total - successful}/{total}")
    
    for test_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {status} {test_name}")
    
    print(f"\n🎉 Testing completed!")

if __name__ == "__main__":
    # Check if we're in the right directory
    if not os.path.exists("app"):
        print("❌ Please run this script from the ai-backend directory")
        sys.exit(1)
    
    # Run the tests
    asyncio.run(main()) 