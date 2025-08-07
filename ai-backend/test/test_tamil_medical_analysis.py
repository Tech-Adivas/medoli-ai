#!/usr/bin/env python3
"""
Test script to verify Tamil language support for medical analysis
"""

import sys
import os
import asyncio

# Add the parent directory to Python path to access the app module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.multi_provider_ai import MultiProviderAIManager, ModelType, TaskCategory

async def test_tamil_medical_analysis():
    """Test medical analysis in Tamil language"""
    print("=== Testing Medical Analysis in Tamil Language ===")
    
    # Initialize the AI manager
    ai_manager = MultiProviderAIManager()
    await ai_manager.initialize()
    
    # Sample medical report in Tamil
    tamil_medical_prompt = """
    நான் ஒரு இரத்த பரிசோதனை அறிக்கையை பார்க்கிறேன். இந்த முடிவுகளை பகுப்பாய்வு செய்து தமிழில் விளக்கவும்:

    இரத்த சோகை (Hemoglobin): 6.5 g/dL (இயல்பு: 14.0-18.0)
    இரத்த செல்கள் (RBC): 1.79 M/mcL (இயல்பு: 4.7-6.1)
    இரத்த அழுத்தம் (Hematocrit): 19.5% (இயல்பு: 42-52%)
    வெள்ளை இரத்த செல்கள் (WBC): 5.2 K/mcL (இயல்பு: 4.5-11.0)
    இரத்த தட்டுக்கள் (Platelets): 250 K/mcL (இயல்பு: 150-450)

    இந்த முடிவுகள் என்ன குறிக்கின்றன? என்ன நடவடிக்கைகள் எடுக்க வேண்டும்?
    """
    
    print(f"\n--- Tamil Medical Analysis Request ---")
    print(f"Prompt: {tamil_medical_prompt[:200]}...")
    
    try:
        # Generate response in Tamil
        response = await ai_manager.generate_response(
            prompt=tamil_medical_prompt,
            model_type=ModelType.MEDICAL_ANALYSIS,
            language="ta",  # Tamil language code
            task_category=TaskCategory.MEDICAL_DIAGNOSIS
        )
        
        print(f"\n✅ Tamil Response Generated Successfully!")
        print(f"Provider: {response.provider}")
        print(f"Model: {response.model_used}")
        print(f"Confidence: {response.confidence}")
        print(f"Latency: {response.latency_ms:.2f}ms")
        print(f"\n--- Tamil Medical Analysis Response ---")
        print(response.content)
        
    except Exception as e:
        print(f"❌ Error generating Tamil response: {str(e)}")
        import traceback
        traceback.print_exc()

async def test_tamil_general_health():
    """Test general health questions in Tamil"""
    print("\n=== Testing General Health Questions in Tamil ===")
    
    ai_manager = MultiProviderAIManager()
    await ai_manager.initialize()
    
    tamil_health_prompt = """
    நான் உடல் நலம் பற்றி சில கேள்விகள் கேட்க விரும்புகிறேன்:

    1. இரத்த சோகை என்றால் என்ன?
    2. இரத்த சோகையின் அறிகுறிகள் என்ன?
    3. இரத்த சோகையை எப்படி தடுக்கலாம்?
    4. எந்த உணவுகள் இரத்த சோகையை குணப்படுத்த உதவும்?

    தயவுசெய்து தமிழில் விளக்கவும்.
    """
    
    print(f"\n--- Tamil Health Questions ---")
    print(f"Prompt: {tamil_health_prompt[:200]}...")
    
    try:
        response = await ai_manager.generate_response(
            prompt=tamil_health_prompt,
            model_type=ModelType.CHAT,
            language="ta",
            task_category=TaskCategory.GENERAL_CHAT
        )
        
        print(f"\n✅ Tamil Health Response Generated Successfully!")
        print(f"Provider: {response.provider}")
        print(f"Model: {response.model_used}")
        print(f"Confidence: {response.confidence}")
        print(f"\n--- Tamil Health Response ---")
        print(response.content)
        
    except Exception as e:
        print(f"❌ Error generating Tamil health response: {str(e)}")
        import traceback
        traceback.print_exc()

async def test_multilingual_support():
    """Test multiple languages to verify language support"""
    print("\n=== Testing Multilingual Support ===")
    
    ai_manager = MultiProviderAIManager()
    await ai_manager.initialize()
    
    languages = [
        ("ta", "Tamil"),
        ("en", "English"),
        ("hi", "Hindi"),
        ("te", "Telugu")
    ]
    
    simple_prompt = "What is anemia? Please explain in detail."
    
    for lang_code, lang_name in languages:
        print(f"\n--- Testing {lang_name} ({lang_code}) ---")
        
        try:
            response = await ai_manager.generate_response(
                prompt=simple_prompt,
                model_type=ModelType.CHAT,
                language=lang_code,
                task_category=TaskCategory.GENERAL_CHAT
            )
            
            print(f"✅ {lang_name} Response: Provider={response.provider}, Model={response.model_used}")
            print(f"Response preview: {response.content[:100]}...")
            
        except Exception as e:
            print(f"❌ {lang_name} Error: {str(e)}")

if __name__ == "__main__":
    print("Starting Tamil Language Medical Analysis Tests...")
    asyncio.run(test_tamil_medical_analysis())
    asyncio.run(test_tamil_general_health())
    asyncio.run(test_multilingual_support())
    print("\n=== Tamil Language Tests Completed ===")