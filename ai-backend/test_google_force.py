import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import asyncio
from app.services.multi_provider_ai import MultiProviderAIManager, ModelType, ModelProvider, ModelConfig

async def test_google_force():
    """Test Google AI by forcing its use"""
    print("Testing Google AI with forced provider selection...")
    
    try:
        ai_manager = MultiProviderAIManager()
        await ai_manager.initialize()
        
        # Force Google provider by creating a config directly
        config = ModelConfig(
            provider=ModelProvider.GOOGLE,
            model_name="gemini-2.5-pro",
            temperature=0.7
        )
        
        # Call the provider directly
        response = await ai_manager._call_provider_async(
            prompt="Say hello",
            config=config,
            model_type=ModelType.CHAT,
            context=None,
            language="en"
        )
        
        print(f"Google response: {response.content}")
        print(f"Provider: {response.provider}")
        print(f"Confidence: {response.confidence}")
        print(f"Model used: {response.model_used}")
        
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_google_force()) 