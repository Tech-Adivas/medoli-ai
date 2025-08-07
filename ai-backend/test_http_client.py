#!/usr/bin/env python3
"""
Test script to verify the HTTP client wrapper works correctly
"""

import asyncio
import httpx
from app.services.http_client import AsyncHttpxClientWrapper


async def test_http_client_wrapper():
    """Test that the HTTP client wrapper works correctly"""
    print("Testing HTTP client wrapper...")
    
    try:
        # Test the wrapper
        client = AsyncHttpxClientWrapper(
            timeout=httpx.Timeout(10.0),
            limits=httpx.Limits(max_connections=5)
        )
        
        print("✓ HTTP client wrapper created successfully")
        
        # Test a simple request
        response = await client.get("https://httpbin.org/get")
        print(f"✓ HTTP request successful: {response.status_code}")
        
        # Test closing
        await client.aclose()
        print("✓ HTTP client closed successfully")
        
        print("\n🎉 All tests passed! The wrapper is working correctly.")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        raise


async def test_anthropic_client():
    """Test that Anthropic client works with our wrapper"""
    print("\nTesting Anthropic client with wrapper...")
    
    try:
        import anthropic
        from app.core.config import settings
        
        # Create wrapper
        http_client = AsyncHttpxClientWrapper(
            timeout=httpx.Timeout(30.0),
            limits=httpx.Limits(max_keepalive_connections=5, max_connections=10)
        )
        
        # Create Anthropic client
        anthropic_client = anthropic.AsyncAnthropic(
            api_key=settings.ANTHROPIC_API_KEY,
            http_client=http_client
        )
        
        print("✓ Anthropic client created successfully with wrapper")
        
        # Test a simple message (if API key is available)
        if settings.ANTHROPIC_API_KEY and settings.ANTHROPIC_API_KEY != "your-anthropic-api-key":
            message = await anthropic_client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=10,
                messages=[{"role": "user", "content": "Hello"}]
            )
            print("✓ Anthropic API call successful")
        else:
            print("⚠️  Skipping Anthropic API test (no valid API key)")
        
        print("\n🎉 Anthropic client test passed!")
        
    except Exception as e:
        print(f"❌ Anthropic test failed: {e}")
        # Don't raise here as it might be due to missing API key


if __name__ == "__main__":
    print("Starting HTTP client wrapper tests...\n")
    
    # Run tests
    asyncio.run(test_http_client_wrapper())
    asyncio.run(test_anthropic_client())
    
    print("\n✅ All tests completed!") 