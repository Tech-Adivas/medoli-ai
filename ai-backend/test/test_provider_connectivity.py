import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from app.services.ai_core import MultiProviderAIManager, ModelProvider, ModelType

async def test_provider(provider_name: str):
    ai_manager = MultiProviderAIManager()
    prompt = "Say hello"
    try:
        # Force single provider by disabling ensemble and filtering configs
        response = await ai_manager.generate_response(
            prompt=prompt,
            model_type=ModelType.CHAT,
            use_ensemble=False,
            # Optionally, you could set task_category if needed
        )
        print(f"{provider_name} response: {response.content} (provider: {response.provider}, confidence: {response.confidence})")
    except Exception as e:
        print(f"{provider_name} error: {e}")

if __name__ == "__main__":
    async def main():
        for provider in [ModelProvider.OPENAI, ModelProvider.GOOGLE, ModelProvider.COHERE]:
            print(f"\nTesting {provider.value}...")
            await test_provider(provider.value)
    asyncio.run(main()) 