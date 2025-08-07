import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import asyncio
from app.services.multi_provider_ai import MultiProviderAIManager, ModelType, TaskCategory

async def test_google_debug_detailed():
    """Detailed test to debug Google provider selection"""
    print("Testing Google AI with detailed debugging...")
    
    try:
        ai_manager = MultiProviderAIManager()
        await ai_manager.initialize()
        
        # Check health status
        print(f"Health status: {ai_manager.health_status}")
        
        # Check model configs
        print(f"Model configs for CHAT: {ai_manager.model_configs.get(ModelType.CHAT, [])}")
        
        # Check provider rankings
        print(f"Provider rankings for GENERAL_CHAT: {ai_manager.provider_rankings.get(TaskCategory.GENERAL_CHAT, [])}")
        
        # Test task classification
        task_category = ai_manager._classify_task("Say hello", ModelType.CHAT)
        print(f"Task category for 'Say hello': {task_category}")
        
        # Get available configs
        available_configs = ai_manager._get_available_configs(ModelType.CHAT, task_category)
        print(f"Available configs: {available_configs}")
        
        if available_configs:
            print(f"Best config: {available_configs[0]}")
            print(f"Best provider: {available_configs[0].provider}")
            print(f"Best model: {available_configs[0].model_name}")
        
        # Try to generate response
        response = await ai_manager.generate_response(
            prompt="Say hello",
            model_type=ModelType.CHAT,
            language="en"
        )
        
        print(f"Final response: {response.content}")
        print(f"Provider: {response.provider}")
        print(f"Confidence: {response.confidence}")
        
        return True
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_google_debug_detailed()) 