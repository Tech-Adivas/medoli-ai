#!/usr/bin/env python3
import asyncio
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.multi_provider_ai import MultiProviderAIManager
from app.core.config import settings

async def test_providers():
    print("Testing Multi-Provider AI Manager...")
    print(f"OpenAI API Key: {'Set' if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != 'your-openai-api-key' else 'Not set'}")
    print(f"Anthropic API Key: {'Set' if settings.ANTHROPIC_API_KEY and settings.ANTHROPIC_API_KEY != 'your-anthropic-api-key' else 'Not set'}")
    print(f"Google API Key: {'Set' if settings.GOOGLE_API_KEY and settings.GOOGLE_API_KEY != 'your-google-ai-api-key' else 'Not set'}")
    
    try:
        manager = MultiProviderAIManager()
        await manager.initialize()
        
        print("\nProvider Health Status:")
        for provider, status in manager.health_status.items():
            print(f"  {provider}: {status}")
            
        print(f"\nAvailable Clients: {list(manager.clients.keys())}")
        
        # Test a simple response
        print("\nTesting simple response...")
        response = await manager.generate_response(
            prompt="Hello, how are you?",
            model_type=manager.model_configs[list(manager.model_configs.keys())[0]][0].provider,
            language="en"
        )
        print(f"Response: {response.content[:100]}...")
        print(f"Provider used: {response.provider}")
        print(f"Confidence: {response.confidence}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_providers()) 