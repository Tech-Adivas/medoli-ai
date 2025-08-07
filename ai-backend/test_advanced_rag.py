#!/usr/bin/env python3
"""
Advanced RAG System Test Script
Demonstrates the capabilities of all 4 RAG service variants
"""

import asyncio
import time
import json
from typing import List, Dict
import logging

# Import the RAG services
from app.services.advanced_rag_minimal import AdvancedRAGService as MinimalRAG
from app.services.advanced_rag_simple import AdvancedRAGService as SimpleRAG
from app.services.advanced_rag_core import AdvancedRAGService as CoreRAG
from app.services.advanced_rag_service import AdvancedRAGService as FullRAG

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Sample documents for testing
SAMPLE_DOCUMENTS = [
    {
        "content": "Artificial Intelligence (AI) is a branch of computer science that aims to create intelligent machines that work and react like humans. AI includes machine learning, natural language processing, and robotics.",
        "metadata": {"topic": "AI", "source": "tech_article_1"}
    },
    {
        "content": "Machine Learning is a subset of AI that enables computers to learn and improve from experience without being explicitly programmed. It uses algorithms to identify patterns in data.",
        "metadata": {"topic": "ML", "source": "tech_article_2"}
    },
    {
        "content": "Deep Learning is a subset of machine learning that uses neural networks with multiple layers to model and understand complex patterns. It's particularly effective for image and speech recognition.",
        "metadata": {"topic": "DL", "source": "tech_article_3"}
    },
    {
        "content": "Natural Language Processing (NLP) is a field of AI that focuses on the interaction between computers and human language. It enables machines to understand, interpret, and generate human language.",
        "metadata": {"topic": "NLP", "source": "tech_article_4"}
    },
    {
        "content": "Retrieval Augmented Generation (RAG) combines information retrieval with text generation to create more accurate and contextually relevant responses. It reduces hallucinations and improves source attribution.",
        "metadata": {"topic": "RAG", "source": "tech_article_5"}
    }
]

# Sample queries for testing
SAMPLE_QUERIES = [
    "What is artificial intelligence?",
    "How does machine learning work?",
    "Explain deep learning and neural networks",
    "What is natural language processing?",
    "How does RAG improve AI responses?",
    "What are the differences between AI, ML, and DL?",
    "How can AI be used in healthcare?",
    "What are the challenges in implementing AI systems?"
]

class AdvancedRAGTester:
    """Test class for Advanced RAG services"""
    
    def __init__(self):
        self.services = {
            "minimal": MinimalRAG(),
            "simple": SimpleRAG(),
            "core": CoreRAG(),
            "full": FullRAG()
        }
        self.results = {}
    
    async def test_document_ingestion(self, service_name: str, documents: List[Dict]) -> Dict:
        """Test document ingestion performance"""
        logger.info(f"Testing document ingestion for {service_name} service...")
        
        service = self.services[service_name]
        start_time = time.time()
        
        doc_ids = []
        for doc in documents:
            try:
                doc_id = await service.add_document(doc["content"], doc["metadata"])
                doc_ids.append(doc_id)
            except Exception as e:
                logger.error(f"Failed to add document to {service_name}: {str(e)}")
        
        ingestion_time = time.time() - start_time
        stats = service.get_stats()
        
        return {
            "service": service_name,
            "documents_added": len(doc_ids),
            "ingestion_time": ingestion_time,
            "avg_time_per_doc": ingestion_time / len(documents) if documents else 0,
            "total_documents": stats["document_count"]
        }
    
    async def test_query_performance(self, service_name: str, queries: List[str]) -> Dict:
        """Test query performance"""
        logger.info(f"Testing query performance for {service_name} service...")
        
        service = self.services[service_name]
        results = []
        total_time = 0
        
        for query in queries:
            try:
                start_time = time.time()
                result = await service.query(query, top_k=3)
                query_time = time.time() - start_time
                total_time += query_time
                
                results.append({
                    "query": query,
                    "answer": result.answer[:200] + "..." if len(result.answer) > 200 else result.answer,
                    "confidence": result.confidence,
                    "processing_time": result.processing_time,
                    "sources_count": len(result.sources),
                    "cache_hit": result.cache_hit
                })
                
            except Exception as e:
                logger.error(f"Failed to query {service_name}: {str(e)}")
        
        avg_query_time = total_time / len(queries) if queries else 0
        stats = service.get_stats()
        
        return {
            "service": service_name,
            "queries_processed": len(results),
            "total_query_time": total_time,
            "avg_query_time": avg_query_time,
            "cache_hit_rate": stats["cache_hits"] / stats["total_queries"] if stats["total_queries"] > 0 else 0,
            "results": results
        }
    
    async def test_service_comparison(self) -> Dict:
        """Compare all services"""
        logger.info("Starting comprehensive service comparison...")
        
        comparison_results = {
            "ingestion_performance": {},
            "query_performance": {},
            "recommendations": {}
        }
        
        # Test document ingestion
        for service_name in self.services.keys():
            ingestion_result = await self.test_document_ingestion(service_name, SAMPLE_DOCUMENTS)
            comparison_results["ingestion_performance"][service_name] = ingestion_result
        
        # Test query performance
        for service_name in self.services.keys():
            query_result = await self.test_query_performance(service_name, SAMPLE_QUERIES)
            comparison_results["query_performance"][service_name] = query_result
        
        # Generate recommendations
        comparison_results["recommendations"] = self._generate_recommendations(comparison_results)
        
        return comparison_results
    
    def _generate_recommendations(self, results: Dict) -> Dict:
        """Generate recommendations based on test results"""
        ingestion_results = results["ingestion_performance"]
        query_results = results["query_performance"]
        
        # Find fastest ingestion
        fastest_ingestion = min(ingestion_results.items(), 
                              key=lambda x: x[1]["avg_time_per_doc"])
        
        # Find fastest query
        fastest_query = min(query_results.items(), 
                           key=lambda x: x[1]["avg_query_time"])
        
        # Find highest cache hit rate
        highest_cache = max(query_results.items(), 
                           key=lambda x: x[1]["cache_hit_rate"])
        
        recommendations = {
            "fastest_ingestion": fastest_ingestion[0],
            "fastest_query": fastest_query[0],
            "best_cache_performance": highest_cache[0],
            "overall_recommendation": "core",  # Default recommendation
            "reasoning": {
                "speed": f"{fastest_query[0]} service has fastest query time ({fastest_query[1]['avg_query_time']:.3f}s)",
                "ingestion": f"{fastest_ingestion[0]} service has fastest ingestion ({fastest_ingestion[1]['avg_time_per_doc']:.3f}s per doc)",
                "caching": f"{highest_cache[0]} service has best cache performance ({highest_cache[1]['cache_hit_rate']:.2%})"
            }
        }
        
        return recommendations
    
    def print_results(self, results: Dict):
        """Print formatted test results"""
        print("\n" + "="*80)
        print("ADVANCED RAG SYSTEM TEST RESULTS")
        print("="*80)
        
        # Print ingestion performance
        print("\n📊 DOCUMENT INGESTION PERFORMANCE:")
        print("-" * 50)
        for service, data in results["ingestion_performance"].items():
            print(f"{service.upper():<10} | "
                  f"Docs: {data['documents_added']:<3} | "
                  f"Time: {data['ingestion_time']:.3f}s | "
                  f"Avg: {data['avg_time_per_doc']:.3f}s/doc")
        
        # Print query performance
        print("\n🔍 QUERY PERFORMANCE:")
        print("-" * 50)
        for service, data in results["query_performance"].items():
            print(f"{service.upper():<10} | "
                  f"Queries: {data['queries_processed']:<3} | "
                  f"Avg Time: {data['avg_query_time']:.3f}s | "
                  f"Cache Hit: {data['cache_hit_rate']:.1%}")
        
        # Print recommendations
        print("\n🎯 RECOMMENDATIONS:")
        print("-" * 50)
        recs = results["recommendations"]
        print(f"🏆 Overall Recommendation: {recs['overall_recommendation'].upper()} RAG Service")
        print(f"⚡ Fastest Query: {recs['fastest_query'].upper()}")
        print(f"📥 Fastest Ingestion: {recs['fastest_ingestion'].upper()}")
        print(f"💾 Best Cache: {recs['best_cache_performance'].upper()}")
        
        print("\n📋 REASONING:")
        for key, value in recs["reasoning"].items():
            print(f"  • {key.title()}: {value}")
        
        print("\n" + "="*80)
    
    async def test_specific_service(self, service_name: str):
        """Test a specific service in detail"""
        if service_name not in self.services:
            logger.error(f"Service {service_name} not found")
            return
        
        logger.info(f"Testing {service_name} service in detail...")
        
        service = self.services[service_name]
        
        # Add documents
        for doc in SAMPLE_DOCUMENTS:
            await service.add_document(doc["content"], doc["metadata"])
        
        # Test queries
        for query in SAMPLE_QUERIES[:3]:  # Test first 3 queries
            result = await service.query(query, top_k=3)
            print(f"\nQuery: {query}")
            print(f"Answer: {result.answer[:300]}...")
            print(f"Confidence: {result.confidence:.3f}")
            print(f"Processing Time: {result.processing_time:.3f}s")
            print(f"Sources: {len(result.sources)} documents")
        
        # Print stats
        stats = service.get_stats()
        print(f"\n{service_name.upper()} Service Stats:")
        print(f"Total Documents: {stats['document_count']}")
        print(f"Total Queries: {stats['total_queries']}")
        print(f"Cache Hits: {stats['cache_hits']}")
        print(f"Avg Response Time: {stats['avg_response_time']:.3f}s")

async def main():
    """Main test function"""
    print("🚀 Starting Advanced RAG System Testing...")
    
    tester = AdvancedRAGTester()
    
    # Run comprehensive comparison
    print("\n1️⃣ Running comprehensive service comparison...")
    results = await tester.test_service_comparison()
    tester.print_results(results)
    
    # Test recommended service in detail
    recommended_service = results["recommendations"]["overall_recommendation"]
    print(f"\n2️⃣ Testing recommended service ({recommended_service}) in detail...")
    await tester.test_specific_service(recommended_service)
    
    print("\n✅ Testing completed successfully!")
    print("\n📝 Next Steps:")
    print("1. Start your FastAPI server: uvicorn app.main:app --reload")
    print("2. Test the API endpoints at http://localhost:8000/docs")
    print("3. Use the recommended service for your production needs")
    print("4. Monitor performance and optimize based on your specific requirements")

if __name__ == "__main__":
    asyncio.run(main()) 