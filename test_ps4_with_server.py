#!/usr/bin/env python3
"""
PS4 Advanced RAG System - Complete Backend Server Test
Tests the PS4 feature with the actual backend server
"""

import requests
import json
import time
import sys
from datetime import datetime
from typing import Dict, Any, List

class PS4ServerTest:
    """Complete PS4 Advanced RAG System Server Test"""
    
    def __init__(self):
        self.base_url = "http://localhost:8001"
        self.test_token = "test_token_1234567890"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.test_token}"
        }
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, message: str = "", response_data: Any = None):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if message:
            print(f"   {message}")
        if response_data and not success:
            print(f"   Response: {response_data}")
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "response": response_data
        })
        
    def wait_for_server(self, max_attempts: int = 15) -> bool:
        """Wait for server to be ready"""
        print("🔄 Waiting for PS4 backend server to start...")
        for attempt in range(max_attempts):
            try:
                response = requests.get(f"{self.base_url}/health", timeout=3)
                if response.status_code == 200:
                    print("✅ PS4 Backend server is ready!")
                    return True
            except requests.exceptions.RequestException:
                pass
            print(f"   Attempt {attempt + 1}/{max_attempts} - Server not ready yet...")
            time.sleep(1)
        return False
        
    def test_server_connectivity(self) -> bool:
        """Test if server is accessible"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
            
    def test_ps4_health_endpoint(self) -> bool:
        """Test PS4 health endpoint"""
        try:
            response = requests.get(f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/health", headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                return data.get("status") == "success"
            return False
        except Exception as e:
            return False
            
    def test_ps4_knowledge_sources(self) -> bool:
        """Test PS4 knowledge sources endpoint"""
        try:
            response = requests.get(f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/sources", headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                sources = data.get("sources", [])
                return len(sources) > 0
            return False
        except Exception as e:
            return False
            
    def test_ps4_search_functionality(self) -> bool:
        """Test PS4 search functionality"""
        try:
            search_data = {
                "query": "machine learning",
                "category": "all",
                "max_results": 5
            }
            response = requests.post(
                f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/search",
                headers=self.headers,
                json=search_data
            )
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                return len(results) >= 0  # Can be 0 if no matches
            return False
        except Exception as e:
            return False
            
    def test_ps4_document_upload(self) -> bool:
        """Test PS4 document upload functionality"""
        try:
            # Create a simple test document
            test_content = "This is a test document about machine learning and artificial intelligence."
            
            files = {
                'file': ('test_document.txt', test_content, 'text/plain')
            }
            data = {
                'document_type': 'TEXT'
            }
            
            response = requests.post(
                f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/upload-document",
                files=files,
                data=data
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("status") == "success"
            return False
        except Exception as e:
            return False
            
    def test_ps4_search_with_uploaded_document(self) -> bool:
        """Test search after uploading a document"""
        try:
            # First upload a document
            test_content = "Machine learning algorithms are used in artificial intelligence applications."
            
            files = {
                'file': ('ml_document.txt', test_content, 'text/plain')
            }
            data = {
                'document_type': 'TEXT'
            }
            
            upload_response = requests.post(
                f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/upload-document",
                files=files,
                data=data
            )
            
            if upload_response.status_code != 200:
                return False
                
            # Wait a moment for processing
            time.sleep(1)
            
            # Now search for the uploaded content
            search_data = {
                "query": "machine learning algorithms",
                "category": "all",
                "max_results": 5
            }
            
            search_response = requests.post(
                f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/search",
                headers=self.headers,
                json=search_data
            )
            
            if search_response.status_code == 200:
                data = search_response.json()
                results = data.get("results", [])
                return len(results) > 0
            return False
        except Exception as e:
            return False
            
    def test_ps4_api_response_format(self) -> bool:
        """Test PS4 API response format"""
        try:
            search_data = {
                "query": "test query",
                "category": "all",
                "max_results": 3
            }
            
            response = requests.post(
                f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/search",
                headers=self.headers,
                json=search_data
            )
            
            if response.status_code == 200:
                data = response.json()
                # Check required fields
                required_fields = ["status", "service", "query", "results", "total_results", "timestamp"]
                return all(field in data for field in required_fields)
            return False
        except Exception as e:
            return False
            
    def demonstrate_ps4_features(self):
        """Demonstrate PS4 features with real backend"""
        print("\n🎯 PS4 Advanced RAG System - Backend Feature Demonstration")
        print("=" * 70)
        
        # Test health endpoint
        print("\n1. Testing Health Endpoint...")
        try:
            response = requests.get(f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/health", headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Health Check: {data}")
            else:
                print(f"❌ Health Check Failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Health Check Error: {e}")
        
        # Test knowledge sources
        print("\n2. Testing Knowledge Sources...")
        try:
            response = requests.get(f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/sources", headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                sources = data.get("sources", [])
                print(f"✅ Knowledge Sources: Found {len(sources)} sources")
                for source in sources[:3]:  # Show first 3
                    print(f"   - {source.get('name', 'Unknown')}: {source.get('description', 'No description')}")
            else:
                print(f"❌ Knowledge Sources Failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Knowledge Sources Error: {e}")
        
        # Test search functionality
        print("\n3. Testing Search Functionality...")
        test_queries = ["machine learning", "API design", "database"]
        for query in test_queries:
            try:
                search_data = {
                    "query": query,
                    "category": "all",
                    "max_results": 3
                }
                response = requests.post(
                    f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/search",
                    headers=self.headers,
                    json=search_data
                )
                if response.status_code == 200:
                    data = response.json()
                    results = data.get("results", [])
                    print(f"✅ Search '{query}': Found {len(results)} results")
                    if results:
                        for i, result in enumerate(results[:2], 1):
                            print(f"   Result {i}: {result.get('title', 'No title')} (Score: {result.get('relevance_score', 0):.2f})")
                else:
                    print(f"❌ Search '{query}' Failed: {response.status_code}")
            except Exception as e:
                print(f"❌ Search '{query}' Error: {e}")
        
        # Test document upload
        print("\n4. Testing Document Upload...")
        try:
            test_content = "This is a test document for PS4 Advanced RAG System testing."
            files = {
                'file': ('test_ps4_document.txt', test_content, 'text/plain')
            }
            data = {
                'document_type': 'TEXT'
            }
            response = requests.post(
                f"{self.base_url}/api/v1/ps4-ps5-ps6/ps4/upload-document",
                files=files,
                data=data
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Document Upload: {data.get('message', 'Success')}")
                print(f"   Document ID: {data.get('document_id', 'Unknown')}")
            else:
                print(f"❌ Document Upload Failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Document Upload Error: {e}")
    
    def run_comprehensive_test(self):
        """Run comprehensive PS4 backend tests"""
        print("🔍 PS4 Advanced RAG System - Comprehensive Backend Server Test")
        print("=" * 70)
        
        # Wait for server to be ready
        if not self.wait_for_server():
            print("❌ Backend server is not accessible")
            print("💡 Make sure to start the server with: python ai-backend/simple_ps4_server.py")
            return False
        
        # Test server connectivity
        connectivity_ok = self.test_server_connectivity()
        self.log_test(
            "Backend Server Connectivity", 
            connectivity_ok,
            "Backend server is accessible" if connectivity_ok else "Backend server is not accessible"
        )
        
        if not connectivity_ok:
            print("❌ Cannot proceed with tests - server not accessible")
            return False
        
        # Test PS4 health endpoint
        health_ok = self.test_ps4_health_endpoint()
        self.log_test(
            "PS4 Health Endpoint",
            health_ok,
            "PS4 service is healthy" if health_ok else "PS4 service health check failed"
        )
        
        # Test knowledge sources
        sources_ok = self.test_ps4_knowledge_sources()
        self.log_test(
            "PS4 Knowledge Sources",
            sources_ok,
            "Knowledge sources are available" if sources_ok else "Failed to retrieve knowledge sources"
        )
        
        # Test search functionality
        search_ok = self.test_ps4_search_functionality()
        self.log_test(
            "PS4 Search Functionality",
            search_ok,
            "Search functionality is working" if search_ok else "Search functionality failed"
        )
        
        # Test document upload
        upload_ok = self.test_ps4_document_upload()
        self.log_test(
            "PS4 Document Upload",
            upload_ok,
            "Document upload is working" if upload_ok else "Document upload failed"
        )
        
        # Test search with uploaded document
        search_with_upload_ok = self.test_ps4_search_with_uploaded_document()
        self.log_test(
            "PS4 Search with Uploaded Document",
            search_with_upload_ok,
            "Search with uploaded document is working" if search_with_upload_ok else "Search with uploaded document failed"
        )
        
        # Test API response format
        format_ok = self.test_ps4_api_response_format()
        self.log_test(
            "PS4 API Response Format",
            format_ok,
            "API response format is correct" if format_ok else "API response format is incorrect"
        )
        
        # Demonstrate features
        self.demonstrate_ps4_features()
        
        # Summary
        print("\n" + "=" * 70)
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        print(f"📊 Test Summary: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 PS4 Advanced RAG System backend is working perfectly!")
            print("✅ All core functionality is operational")
            print("✅ Search functionality is working")
            print("✅ Document upload is working")
            print("✅ Knowledge sources are accessible")
            print("✅ API response format is correct")
        else:
            print("⚠️  Some backend tests failed. Please check the issues above.")
            
        return passed == total

def main():
    """Main test runner"""
    print("🚀 Starting PS4 Advanced RAG System Backend Test")
    print("=" * 50)
    
    # Instructions for user
    print("\n📋 Instructions:")
    print("1. Make sure the PS4 server is running on port 8001")
    print("2. If not running, start it with: python ai-backend/simple_ps4_server.py")
    print("3. This test will verify all PS4 functionality with the backend server")
    print("\n" + "=" * 50)
    
    tester = PS4ServerTest()
    success = tester.run_comprehensive_test()
    
    if success:
        print("\n✅ PS4 backend feature verification completed successfully!")
        print("🎯 The PS4 Advanced RAG System is fully operational with the backend server!")
        sys.exit(0)
    else:
        print("\n❌ PS4 backend feature verification found issues!")
        print("🔧 Please check the server configuration and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main() 