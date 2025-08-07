import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
import asyncio
from app.services.ai_core import MultiProviderAIManager, ModelType

async def test_simple():
    print("Testing MultiProviderAIManager...")
    try:
        ai_manager = MultiProviderAIManager()
        print("Manager created successfully")
        
        await ai_manager.initialize()
        print("Manager initialized successfully")
        
        response = await ai_manager.generate_response(
            prompt="Say hello in one sentence",
            model_type=ModelType.CHAT,
            language="en"
        )
        print(f"Response: {response.content}")
        print(f"Provider: {response.provider}")
        print(f"Confidence: {response.confidence}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_simple()) 