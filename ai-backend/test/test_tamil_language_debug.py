#!/usr/bin/env python3
"""
Debug script to test Tamil language handling specifically
"""

import sys
import os
import asyncio

# Add the parent directory to Python path to access the app module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.multi_provider_ai import MultiProviderAIManager, ModelType, TaskCategory
from app.core.config import settings

async def debug_tamil_language():
    """Debug Tamil language handling"""
    print("=== Debugging Tamil Language Support ===")
    
    # Check API keys
    print(f"Google API Key available: {'Yes' if settings.GOOGLE_API_KEY and settings.GOOGLE_API_KEY != 'your_google_api_key_here' else 'No'}")
    print(f"Cohere API Key available: {'Yes' if settings.COHERE_API_KEY and settings.COHERE_API_KEY != 'your_cohere_api_key_here' else 'No'}")
    
    # Initialize the AI manager
    ai_manager = MultiProviderAIManager()
    await ai_manager.initialize()
    
    print(f"Health status: {ai_manager.get_health_status()}")
    
    # Test 1: Simple Tamil prompt
    tamil_prompt = "வணக்கம்! நீங்கள் எப்படி இருக்கிறீர்கள்? தயவுசெய்து தமிழில் பதிலளிக்கவும்."
    
    print(f"\n--- Test 1: Simple Tamil Greeting ---")
    print(f"Prompt: {tamil_prompt}")
    
    try:
        response = await ai_manager.generate_response(
            prompt=tamil_prompt,
            model_type=ModelType.CHAT,
            language="ta",
            task_category=TaskCategory.GENERAL_CHAT
        )
        
        print(f"Provider: {response.provider}")
        print(f"Model: {response.model_used}")
        print(f"Language requested: ta (Tamil)")
        print(f"Response (first 200 chars): {response.content[:200]}")
        print(f"Contains Tamil characters: {'Yes' if any(ord(c) > 127 for c in response.content[:100]) else 'No'}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
    
    # Test 2: Medical question in Tamil
    tamil_medical = "இரத்த சோகை என்றால் என்ன? தயவுசெய்து தமிழில் விளக்கவும்."
    
    print(f"\n--- Test 2: Medical Question in Tamil ---")
    print(f"Prompt: {tamil_medical}")
    
    try:
        response = await ai_manager.generate_response(
            prompt=tamil_medical,
            model_type=ModelType.MEDICAL_ANALYSIS,
            language="ta",
            task_category=TaskCategory.MEDICAL_DIAGNOSIS
        )
        
        print(f"Provider: {response.provider}")
        print(f"Model: {response.model_used}")
        print(f"Language requested: ta (Tamil)")
        print(f"Response (first 200 chars): {response.content[:200]}")
        print(f"Contains Tamil characters: {'Yes' if any(ord(c) > 127 for c in response.content[:100]) else 'No'}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
    
    # Test 3: Explicit language instruction
    explicit_tamil = """
    Please respond in Tamil language only. Do not use English.
    
    கேள்வி: இரத்த சோகையின் அறிகுறிகள் என்ன?
    தயவுசெய்து தமிழில் மட்டும் பதிலளிக்கவும்.
    """
    
    print(f"\n--- Test 3: Explicit Tamil Instruction ---")
    print(f"Prompt: {explicit_tamil[:100]}...")
    
    try:
        response = await ai_manager.generate_response(
            prompt=explicit_tamil,
            model_type=ModelType.CHAT,
            language="ta",
            task_category=TaskCategory.GENERAL_CHAT
        )
        
        print(f"Provider: {response.provider}")
        print(f"Model: {response.model_used}")
        print(f"Language requested: ta (Tamil)")
        print(f"Response (first 200 chars): {response.content[:200]}")
        print(f"Contains Tamil characters: {'Yes' if any(ord(c) > 127 for c in response.content[:100]) else 'No'}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
    
    # Test 4: Check system prompt generation
    print(f"\n--- Test 4: System Prompt Analysis ---")
    
    # Get the system prompt that's being generated
    system_prompt = ai_manager._build_system_prompt(
        model_type=ModelType.CHAT,
        context=None,
        language="ta"
    )
    
    print(f"System prompt (first 200 chars): {system_prompt[:200]}")
    print(f"Contains Tamil language instruction: {'Yes' if 'tamil' in system_prompt.lower() else 'No'}")
    print(f"Contains language code 'ta': {'Yes' if 'ta' in system_prompt else 'No'}")

async def test_direct_google_tamil():
    """Test Google directly with Tamil"""
    print(f"\n=== Direct Google Tamil Test ===")
    
    try:
        import google.generativeai as genai
        
        if settings.GOOGLE_API_KEY and settings.GOOGLE_API_KEY != "your_google_api_key_here":
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            model = genai.GenerativeModel('gemini-2.5-pro')
            
            tamil_prompt = """
            Please respond in Tamil language only. Do not use any English words.
            
            கேள்வி: இரத்த சோகை என்றால் என்ன?
            தயவுசெய்து தமிழில் மட்டும் பதிலளிக்கவும்.
            """
            
            response = model.generate_content(tamil_prompt)
            
            print(f"Direct Google Response (first 200 chars): {response.text[:200]}")
            print(f"Contains Tamil characters: {'Yes' if any(ord(c) > 127 for c in response.text[:100]) else 'No'}")
            
        else:
            print("Google API key not available for direct test")
            
    except Exception as e:
        print(f"Direct Google test error: {str(e)}")

if __name__ == "__main__":
    print("Starting Tamil Language Debug...")
    asyncio.run(debug_tamil_language())
    asyncio.run(test_direct_google_tamil())
    print("\n=== Tamil Language Debug Completed ===") 