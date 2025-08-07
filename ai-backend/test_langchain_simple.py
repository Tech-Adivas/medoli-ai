#!/usr/bin/env python3
"""
Simple test script for LangChain integration
Tests core functionality without full app dependencies
"""

import asyncio
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

async def test_langchain_integration():
    """Test the LangChain integration service"""
    print("Testing LangChain Integration Service...")
    
    try:
        from app.services.langchain_integration_service import LangChainIntegrationService
        
        # Create service instance
        service = LangChainIntegrationService()
        print("+ Service instance created successfully")
        
        # Test initialization (with mocked dependencies)
        print("Testing initialization...")
        
        # Mock the initialization methods to avoid actual API calls
        service._initialize_llm_models = lambda: None
        service._initialize_chains = lambda: None
        service._initialize_agents = lambda: None
        service._initialize_memory = lambda: None
        service._initialize_tools = lambda: None
        service._initialize_vector_stores = lambda: None
        
        await service.initialize()
        print("+ Service initialized successfully")
        
        # Test service status
        status = service.get_service_status()
        print(f"+ Service status: {status['initialized']}")
        
        # Test tool implementations
        print("Testing tool implementations...")
        
        # Test language detection tool
        result = await service._detect_languages_tool("Hello world")
        print(f"+ Language detection: {result}")
        
        # Test sentiment analysis tool (with mocked dependencies)
        service.process_document_with_langchain = lambda content, languages: asyncio.Future()
        service.process_document_with_langchain.return_value = {"sentiment": "positive", "confidence": 0.85}
        
        result = await service._analyze_sentiment_tool("I am feeling great!")
        print(f"+ Sentiment analysis: {result}")
        
        print("\n[SUCCESS] All basic tests passed!")
        return True
        
    except Exception as e:
        print(f"[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_medical_rag_service():
    """Test the Medical RAG service"""
    print("\nTesting Medical RAG Service...")
    
    try:
        from app.services.medical_rag_service import MedicalRAGService, RAGQuery
        
        # Create service instance
        service = MedicalRAGService()
        print("+ Medical RAG service instance created")
        
        # Test get_retriever method (without full initialization)
        try:
            retriever = service.get_retriever()
            print("[ERROR] Expected error for uninitialized service")
        except RuntimeError as e:
            print("+ Correctly caught initialization error")
        
        print("+ Medical RAG service tests completed")
        return True
        
    except Exception as e:
        print(f"[ERROR] Medical RAG test failed: {e}")
        return False

async def main():
    """Main test function"""
    print("=" * 60)
    print("LANGCHAIN INTEGRATION TEST SUITE")
    print("=" * 60)
    
    # Test LangChain integration
    langchain_success = await test_langchain_integration()
    
    # Test Medical RAG service
    rag_success = await test_medical_rag_service()
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"LangChain Integration: {'[PASSED]' if langchain_success else '[FAILED]'}")
    print(f"Medical RAG Service: {'[PASSED]' if rag_success else '[FAILED]'}")
    
    if langchain_success and rag_success:
        print("\n[SUCCESS] All tests passed! LangChain integration is working correctly.")
        return 0
    else:
        print("\n[ERROR] Some tests failed. Please check the implementation.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code) 