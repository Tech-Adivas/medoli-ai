#!/usr/bin/env python3
"""
Enhanced RAG System Runner
Tests the enhanced document loader with all features
"""

import asyncio
import sys
from pathlib import Path

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent))

from app.services.enhanced_document_loader import (
    EnhancedDocumentLoader, 
    DocumentSource, 
    WebSearchQuery,
    AIProviderQuery
)
from app.services.advanced_rag_simple import AdvancedRAGService, AdvancedRAGQuery

async def test_enhanced_rag():
    """Test the enhanced RAG system"""
    print("🚀 Enhanced RAG System Test")
    print("=" * 50)
    
    # Initialize RAG service
    print("📚 Initializing RAG Service...")
    rag_service = AdvancedRAGService()
    success = await rag_service.initialize()
    
    if not success:
        print("❌ Failed to initialize RAG service")
        return
    
    print("✅ RAG Service initialized successfully")
    
    # Create enhanced document loader
    loader = EnhancedDocumentLoader(rag_service)
    
    # Test different document sources
    sources = [
        # Sample documents
        DocumentSource(
            name="Sample Documents",
            source_type="sample",
            path="",
            metadata={"category": "sample", "priority": "high"}
        ),
        
        # AI Provider queries
        DocumentSource(
            name="OpenAI Medical Query",
            source_type="ai_provider",
            path="What are the latest developments in medical AI technology?",
            metadata={"category": "medical", "priority": "high"},
            ai_provider="openai"
        ),
        
        DocumentSource(
            name="Anthropic RAG Query",
            source_type="ai_provider",
            path="Explain the benefits of RAG systems in healthcare applications",
            metadata={"category": "technology", "priority": "medium"},
            ai_provider="anthropic"
        ),
        
        # Web search (if configured)
        DocumentSource(
            name="Web Search Results",
            source_type="web",
            path="medical AI developments 2024",
            metadata={"category": "web", "priority": "low"}
        )
    ]
    
    # Load documents
    print("\n📥 Loading documents from all sources...")
    results = await loader.load_all_documents_concurrent(sources)
    
    # Print summary
    loader.print_summary()
    
    # Test queries
    print("\n🔍 Testing Enhanced RAG Queries...")
    
    test_queries = [
        "What are the latest developments in medical AI?",
        "How do RAG systems work?",
        "What are the benefits of AI in healthcare?",
        "Explain document processing capabilities"
    ]
    
    for i, query_text in enumerate(test_queries, 1):
        print(f"\n--- Query {i}: {query_text} ---")
        
        try:
            query = AdvancedRAGQuery(
                query=query_text,
                max_results=5,
                similarity_threshold=0.5
            )
            
            response = await rag_service.query(query)
            
            print(f"✅ Retrieved {len(response.retrieved_chunks)} chunks")
            print(f"🎯 Confidence: {response.confidence_score:.2f}")
            print(f"⏱️  Time: {response.processing_time_ms:.2f}ms")
            print(f"📝 Response: {response.response[:200]}...")
            
            if response.sources_used:
                print(f"📋 Sources: {', '.join(response.sources_used[:3])}")
            
        except Exception as e:
            print(f"❌ Query failed: {e}")
    
    # Test AI provider queries directly
    print("\n🤖 Testing Direct AI Provider Queries...")
    
    ai_queries = [
        AIProviderQuery(
            provider="openai",
            query="What are the key features of modern RAG systems?",
            max_tokens=500
        ),
        AIProviderQuery(
            provider="anthropic",
            query="Explain the importance of document type support in AI systems",
            max_tokens=500
        )
    ]
    
    for i, ai_query in enumerate(ai_queries, 1):
        print(f"\n--- AI Query {i}: {ai_query.query} ---")
        
        try:
            response = await loader.query_ai_provider(ai_query)
            
            if "error" not in response:
                print(f"✅ Provider: {response['provider']}")
                print(f"🤖 Model: {response.get('model', 'N/A')}")
                print(f"📝 Response: {response['content'][:200]}...")
                if response.get('tokens_used'):
                    print(f"🔢 Tokens used: {response['tokens_used']}")
            else:
                print(f"❌ AI Provider failed: {response['error']}")
                
        except Exception as e:
            print(f"❌ AI query failed: {e}")
    
    # Test web search (if configured)
    print("\n🌐 Testing Web Search...")
    
    web_queries = [
        WebSearchQuery(
            query="medical AI developments 2024",
            search_engine="google",
            max_results=5
        )
    ]
    
    for i, web_query in enumerate(web_queries, 1):
        print(f"\n--- Web Search {i}: {web_query.query} ---")
        
        try:
            results = await loader.query_web_search(web_query)
            
            if results:
                print(f"✅ Found {len(results)} results")
                for j, result in enumerate(results[:3], 1):
                    print(f"   {j}. {result['title']}")
                    print(f"      {result['snippet'][:100]}...")
                    print(f"      Source: {result['source']}")
            else:
                print("❌ No web search results found")
                
        except Exception as e:
            print(f"❌ Web search failed: {e}")
    
    # Save state
    print("\n💾 Saving RAG service state...")
    await rag_service.save_state()
    print("✅ State saved successfully")
    
    # Print final health status
    health = await rag_service.get_health_status()
    print(f"\n🏥 Final Health Status:")
    print(f"   Total Documents: {health['total_documents']}")
    print(f"   Total Chunks: {health['total_chunks']}")
    print(f"   Queries Processed: {health['queries_processed']}")
    print(f"   Cache Hit Rate: {health['cache_hit_rate']:.2%}")
    
    print("\n🎉 Enhanced RAG system test completed successfully!")

if __name__ == "__main__":
    asyncio.run(test_enhanced_rag()) 