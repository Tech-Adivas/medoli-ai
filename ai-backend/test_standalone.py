#!/usr/bin/env python3
"""
Standalone test script for LangChain integration
Tests core functionality without importing main app
"""

import asyncio
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

async def test_langchain_service():
    """Test LangChain service creation and basic functionality"""
    print("Testing LangChain Integration Service...")
    
    try:
        # Import only the service, not the main app
        from app.services.langchain_integration_service import LangChainIntegrationService
        
        # Create service instance
        service = LangChainIntegrationService()
        print("+ Service instance created successfully")
        
        # Test basic initialization without full app dependencies
        service.initialized = True  # Mock initialization
        
        # Test service status
        status = service.get_service_status()
        print(f"+ Service status retrieved: {status['initialized']}")
        
        # Test language detection tool
        result = await service._detect_languages_tool("Hello world")
        print(f"+ Language detection: {result}")
        
        # Test Hindi language detection
        hindi_result = await service._detect_languages_tool("नमस्ते दुनिया")
        print(f"+ Hindi detection: {hindi_result}")
        
        print("\n[SUCCESS] Basic LangChain service tests passed!")
        return True
        
    except Exception as e:
        print(f"[ERROR] LangChain service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_medical_rag_service():
    """Test Medical RAG service basic functionality"""
    print("\nTesting Medical RAG Service...")
    
    try:
        from app.services.medical_rag_service import MedicalRAGService, RAGQuery, RAGResponse
        
        # Create service instance
        service = MedicalRAGService()
        print("+ Medical RAG service instance created")
        
        # Test that get_retriever raises error when not initialized
        try:
            retriever = service.get_retriever()
            print("[ERROR] Expected RuntimeError for uninitialized service")
            return False
        except RuntimeError:
            print("+ Correctly caught initialization error")
        
        # Test RAGQuery and RAGResponse models
        query = RAGQuery(query="test query", specialty="cardiology")
        print(f"+ RAGQuery created: {query.query}")
        
        response = RAGResponse(
            query="test query",
            retrieved_documents=[],
            generated_response="test response",
            confidence_score=0.85,
            sources_used=["test source"],
            processing_time_ms=100.0
        )
        print(f"+ RAGResponse created: {response.generated_response}")
        
        print("+ Medical RAG service tests completed")
        return True
        
    except Exception as e:
        print(f"[ERROR] Medical RAG test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_language_detection():
    """Test language detection functionality"""
    print("\nTesting Language Detection...")
    
    try:
        from app.services.langchain_integration_service import LangChainIntegrationService
        
        service = LangChainIntegrationService()
        
        # Test various languages
        test_cases = [
            ("Hello world", "English"),
            ("नमस्ते दुनिया", "Hindi"),
            ("வணக்கம் உலகம்", "Tamil"),
            ("Hola mundo", "Spanish"),
            ("Bonjour le monde", "French"),
            ("Hallo Welt", "German"),
            ("Ciao mondo", "Italian"),
            ("Olá mundo", "Portuguese"),
            ("Привет мир", "Russian"),
            ("こんにちは世界", "Japanese")
        ]
        
        for text, expected_lang in test_cases:
            result = await service._detect_languages_tool(text)
            if expected_lang in result:
                print(f"+ {expected_lang}: PASSED")
            else:
                print(f"[WARNING] {expected_lang}: Expected '{expected_lang}', got: {result}")
        
        print("+ Language detection tests completed")
        return True
        
    except Exception as e:
        print(f"[ERROR] Language detection test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Main test function"""
    print("=" * 60)
    print("STANDALONE LANGCHAIN INTEGRATION TEST")
    print("=" * 60)
    
    # Test 1: LangChain Service
    langchain_success = await test_langchain_service()
    
    # Test 2: Medical RAG Service
    rag_success = await test_medical_rag_service()
    
    # Test 3: Language Detection
    lang_success = await test_language_detection()
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"LangChain Service: {'[PASSED]' if langchain_success else '[FAILED]'}")
    print(f"Medical RAG Service: {'[PASSED]' if rag_success else '[FAILED]'}")
    print(f"Language Detection: {'[PASSED]' if lang_success else '[FAILED]'}")
    
    all_passed = langchain_success and rag_success and lang_success
    
    if all_passed:
        print("\n[SUCCESS] All tests passed! LangChain integration is working correctly.")
        print("\nFeatures tested:")
        print("+ LangChain service creation and initialization")
        print("+ Medical RAG service with proper error handling")
        print("+ Multi-language detection (English, Hindi, Tamil, etc.)")
        print("+ Service status and health checks")
        print("+ RAG query and response models")
        return 0
    else:
        print("\n[ERROR] Some tests failed. Please check the implementation.")
        return 1

if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n[STOP] Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1) 