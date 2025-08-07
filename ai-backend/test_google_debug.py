import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import google.generativeai as genai
from app.core.config import settings

def test_google_direct():
    """Test Google AI directly"""
    print("Testing Google AI directly...")
    
    # Configure Google AI
    genai.configure(api_key=settings.GOOGLE_API_KEY)
    
    try:
        # Create model
        model = genai.GenerativeModel('gemini-2.5-pro')
        print(f"Model created: {model}")
        
        # Generate content
        response = model.generate_content('Say hello')
        print(f"Response object: {response}")
        print(f"Response type: {type(response)}")
        print(f"Response text: {response.text}")
        print(f"Response text type: {type(response.text)}")
        
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_google_with_system_prompt():
    """Test Google AI with system prompt like in the app"""
    print("\nTesting Google AI with system prompt...")
    
    # Configure Google AI
    genai.configure(api_key=settings.GOOGLE_API_KEY)
    
    try:
        # Create model
        model = genai.GenerativeModel('gemini-2.5-pro')
        
        # Build system prompt (simplified version)
        system_prompt = "You are a helpful AI assistant."
        full_prompt = f"{system_prompt}\n\nUser: Say hello"
        
        print(f"Full prompt: {full_prompt}")
        
        # Generate content
        response = model.generate_content(full_prompt)
        print(f"Response text: {response.text}")
        
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("Google API Key:", settings.GOOGLE_API_KEY[:10] + "..." if settings.GOOGLE_API_KEY else "Not set")
    
    success1 = test_google_direct()
    success2 = test_google_with_system_prompt()
    
    print(f"\nDirect test: {'SUCCESS' if success1 else 'FAILED'}")
    print(f"System prompt test: {'SUCCESS' if success2 else 'FAILED'}") 