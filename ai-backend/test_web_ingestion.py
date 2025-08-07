#!/usr/bin/env python3
"""
Web Document Ingestion Test Script
Tests the web document ingestion capabilities
"""

import asyncio
import time
import json
from typing import List, Dict
import logging

# Import the web ingestion services
from app.services.web_document_ingestion_service import (
    WebDocumentIngestionService,
    WebIngestionConfig,
    ingest_from_website,
    ingest_multiple_websites
)
from app.services.enhanced_rag_with_web_ingestion import (
    EnhancedRAGWithWebIngestion,
    WebIngestionRequest,
    create_enhanced_rag_with_web_ingestion
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Test websites (public, freely accessible)
TEST_WEBSITES = [
    "https://docs.python.org/3/",  # Python documentation
    "https://fastapi.tiangolo.com/",  # FastAPI documentation
    "https://www.w3schools.com/",  # Web development tutorials
    "https://developer.mozilla.org/en-US/",  # MDN Web Docs
    "https://www.tutorialspoint.com/"  # Programming tutorials
]

class WebIngestionTester:
    """Test class for Web Document Ingestion"""
    
    def __init__(self):
        self.results = {}
    
    async def test_basic_web_ingestion(self, website_url: str) -> Dict:
        """Test basic web document ingestion"""
        logger.info(f"Testing basic web ingestion from: {website_url}")
        
        start_time = time.time()
        
        try:
            # Create web ingestion service
            web_service = WebDocumentIngestionService()
            
            # Ingest documents
            documents = await web_service.ingest_from_website(
                website_url,
                document_types=['pdf', 'docx', 'html', 'txt'],
                max_documents=20
            )
            
            processing_time = time.time() - start_time
            stats = web_service.get_ingestion_stats()
            
            # Clean up
            await web_service.close()
            
            return {
                "website_url": website_url,
                "status": "success",
                "documents_found": len(documents),
                "processing_time": processing_time,
                "stats": stats,
                "sample_documents": [
                    {
                        "title": doc.title,
                        "content_type": doc.content_type,
                        "extraction_method": doc.extraction_method,
                        "file_size": doc.file_size,
                        "word_count": len(doc.content.split())
                    }
                    for doc in documents[:5]  # Show first 5 documents
                ]
            }
            
        except Exception as e:
            logger.error(f"Basic web ingestion failed for {website_url}: {str(e)}")
            return {
                "website_url": website_url,
                "status": "failed",
                "error": str(e),
                "processing_time": time.time() - start_time
            }
    
    async def test_enhanced_rag_with_web_ingestion(self, website_url: str) -> Dict:
        """Test enhanced RAG with web ingestion"""
        logger.info(f"Testing enhanced RAG with web ingestion from: {website_url}")
        
        start_time = time.time()
        
        try:
            # Create enhanced RAG service
            enhanced_rag = await create_enhanced_rag_with_web_ingestion()
            
            # Create ingestion request
            request = WebIngestionRequest(
                website_url=website_url,
                document_types=['pdf', 'docx', 'html', 'txt'],
                max_documents=15,
                follow_links=False,
                max_depth=1
            )
            
            # Ingest documents
            ingestion_result = await enhanced_rag.ingest_from_website(request)
            
            # Test querying
            query_result = await enhanced_rag.query_with_web_context(
                "What is the main topic of this website?",
                top_k=3,
                include_web_sources=True
            )
            
            processing_time = time.time() - start_time
            
            # Get enhanced stats
            stats = await enhanced_rag.get_enhanced_stats()
            
            # Clean up
            await enhanced_rag.close()
            
            return {
                "website_url": website_url,
                "status": "success",
                "ingestion_result": {
                    "total_documents": ingestion_result.total_documents,
                    "successful_ingestions": ingestion_result.successful_ingestions,
                    "failed_ingestions": ingestion_result.failed_ingestions,
                    "processing_time": ingestion_result.processing_time
                },
                "query_result": {
                    "answer": query_result["answer"][:200] + "..." if len(query_result["answer"]) > 200 else query_result["answer"],
                    "confidence": query_result["confidence"],
                    "processing_time": query_result["processing_time"],
                    "web_sources_used": len(query_result["web_context"]["web_sources_used"])
                },
                "total_processing_time": processing_time,
                "stats": stats
            }
            
        except Exception as e:
            logger.error(f"Enhanced RAG test failed for {website_url}: {str(e)}")
            return {
                "website_url": website_url,
                "status": "failed",
                "error": str(e),
                "processing_time": time.time() - start_time
            }
    
    async def test_multiple_website_ingestion(self, website_urls: List[str]) -> Dict:
        """Test ingestion from multiple websites"""
        logger.info(f"Testing multiple website ingestion for {len(website_urls)} websites")
        
        start_time = time.time()
        
        try:
            # Ingest from multiple websites
            all_documents = await ingest_multiple_websites(
                website_urls,
                document_types=['pdf', 'docx', 'html', 'txt'],
                max_documents_per_site=10
            )
            
            processing_time = time.time() - start_time
            
            # Analyze results
            total_documents = len(all_documents)
            content_types = {}
            extraction_methods = {}
            
            for doc in all_documents:
                content_types[doc.content_type] = content_types.get(doc.content_type, 0) + 1
                extraction_methods[doc.extraction_method] = extraction_methods.get(doc.extraction_method, 0) + 1
            
            return {
                "status": "success",
                "websites_processed": len(website_urls),
                "total_documents": total_documents,
                "processing_time": processing_time,
                "content_types": content_types,
                "extraction_methods": extraction_methods,
                "sample_documents": [
                    {
                        "url": doc.url,
                        "title": doc.title,
                        "content_type": doc.content_type,
                        "extraction_method": doc.extraction_method
                    }
                    for doc in all_documents[:10]  # Show first 10 documents
                ]
            }
            
        except Exception as e:
            logger.error(f"Multiple website ingestion failed: {str(e)}")
            return {
                "status": "failed",
                "error": str(e),
                "processing_time": time.time() - start_time
            }
    
    async def test_website_connectivity(self, website_url: str) -> Dict:
        """Test website connectivity and document discovery"""
        logger.info(f"Testing connectivity for: {website_url}")
        
        try:
            # Create web service
            web_service = WebDocumentIngestionService()
            
            # Test connectivity
            async with web_service.session.get(website_url) as response:
                if response.status == 200:
                    # Discover documents
                    downloadable_docs = await web_service._discover_downloadable_documents(
                        website_url, ['pdf', 'docx', 'html', 'txt']
                    )
                    
                    # Discover content pages
                    online_docs = await web_service._discover_online_content(website_url, 10)
                    
                    await web_service.close()
                    
                    return {
                        "website_url": website_url,
                        "status": "success",
                        "connectivity": "successful",
                        "http_status": response.status,
                        "downloadable_documents": len(downloadable_docs),
                        "online_content_pages": len(online_docs),
                        "sample_downloadable": downloadable_docs[:3],
                        "sample_online": online_docs[:3]
                    }
                else:
                    await web_service.close()
                    return {
                        "website_url": website_url,
                        "status": "failed",
                        "connectivity": "failed",
                        "http_status": response.status,
                        "error": f"HTTP {response.status}"
                    }
                    
        except Exception as e:
            logger.error(f"Connectivity test failed for {website_url}: {str(e)}")
            return {
                "website_url": website_url,
                "status": "failed",
                "connectivity": "failed",
                "error": str(e)
            }
    
    def print_results(self, results: Dict, test_name: str):
        """Print formatted test results"""
        print(f"\n{'='*80}")
        print(f"WEB INGESTION TEST RESULTS: {test_name.upper()}")
        print(f"{'='*80}")
        
        if test_name == "basic_ingestion":
            for result in results.values():
                print(f"\n🌐 Website: {result['website_url']}")
                print(f"   Status: {result['status']}")
                if result['status'] == 'success':
                    print(f"   Documents Found: {result['documents_found']}")
                    print(f"   Processing Time: {result['processing_time']:.2f}s")
                    print(f"   Downloads: {result['stats']['downloads']}")
                    print(f"   Scrapes: {result['stats']['scrapes']}")
                    
                    if result['sample_documents']:
                        print(f"   Sample Documents:")
                        for doc in result['sample_documents']:
                            print(f"     - {doc['title']} ({doc['content_type']}) - {doc['word_count']} words")
                else:
                    print(f"   Error: {result['error']}")
        
        elif test_name == "enhanced_rag":
            for result in results.values():
                print(f"\n🤖 Enhanced RAG: {result['website_url']}")
                print(f"   Status: {result['status']}")
                if result['status'] == 'success':
                    print(f"   Ingestion: {result['ingestion_result']['successful_ingestions']}/{result['ingestion_result']['total_documents']} documents")
                    print(f"   Query Answer: {result['query_result']['answer'][:100]}...")
                    print(f"   Confidence: {result['query_result']['confidence']:.3f}")
                    print(f"   Web Sources Used: {result['query_result']['web_sources_used']}")
                    print(f"   Total Time: {result['total_processing_time']:.2f}s")
                else:
                    print(f"   Error: {result['error']}")
        
        elif test_name == "multiple_websites":
            result = results
            print(f"\n📚 Multiple Website Ingestion")
            print(f"   Status: {result['status']}")
            if result['status'] == 'success':
                print(f"   Websites Processed: {result['websites_processed']}")
                print(f"   Total Documents: {result['total_documents']}")
                print(f"   Processing Time: {result['processing_time']:.2f}s")
                print(f"   Content Types: {result['content_types']}")
                print(f"   Extraction Methods: {result['extraction_methods']}")
            else:
                print(f"   Error: {result['error']}")
        
        elif test_name == "connectivity":
            for result in results.values():
                print(f"\n🔗 Connectivity: {result['website_url']}")
                print(f"   Status: {result['status']}")
                if result['status'] == 'success':
                    print(f"   HTTP Status: {result['http_status']}")
                    print(f"   Downloadable Documents: {result['downloadable_documents']}")
                    print(f"   Online Content Pages: {result['online_content_pages']}")
                else:
                    print(f"   Error: {result['error']}")
        
        print(f"\n{'='*80}")

async def main():
    """Main test function"""
    print("🌐 Starting Web Document Ingestion Testing...")
    
    tester = WebIngestionTester()
    
    # Test 1: Basic web ingestion
    print("\n1️⃣ Testing basic web document ingestion...")
    basic_results = {}
    for website in TEST_WEBSITES[:3]:  # Test first 3 websites
        result = await tester.test_basic_web_ingestion(website)
        basic_results[website] = result
        await asyncio.sleep(2)  # Rate limiting
    
    tester.print_results(basic_results, "basic_ingestion")
    
    # Test 2: Enhanced RAG with web ingestion
    print("\n2️⃣ Testing enhanced RAG with web ingestion...")
    enhanced_results = {}
    for website in TEST_WEBSITES[:2]:  # Test first 2 websites
        result = await tester.test_enhanced_rag_with_web_ingestion(website)
        enhanced_results[website] = result
        await asyncio.sleep(3)  # Rate limiting
    
    tester.print_results(enhanced_results, "enhanced_rag")
    
    # Test 3: Multiple website ingestion
    print("\n3️⃣ Testing multiple website ingestion...")
    multiple_result = await tester.test_multiple_website_ingestion(TEST_WEBSITES[:2])
    tester.print_results(multiple_result, "multiple_websites")
    
    # Test 4: Website connectivity
    print("\n4️⃣ Testing website connectivity...")
    connectivity_results = {}
    for website in TEST_WEBSITES:
        result = await tester.test_website_connectivity(website)
        connectivity_results[website] = result
        await asyncio.sleep(1)  # Rate limiting
    
    tester.print_results(connectivity_results, "connectivity")
    
    print("\n✅ Web Document Ingestion Testing completed successfully!")
    print("\n📝 Next Steps:")
    print("1. Start your FastAPI server: uvicorn app.main:app --reload")
    print("2. Test the web ingestion API endpoints at http://localhost:8000/docs")
    print("3. Try ingesting documents from your own websites")
    print("4. Monitor the ingestion process and results")
    print("5. Use the enhanced RAG system to query the ingested documents")

if __name__ == "__main__":
    asyncio.run(main()) 