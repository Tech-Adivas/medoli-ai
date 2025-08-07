#!/usr/bin/env python3
"""
Enterprise Features Test Suite
Comprehensive testing for all enterprise-grade features
"""

import asyncio
import json
import time
import requests
from typing import Dict, Any, List
import logging
from datetime import datetime
import sys
import os

# Add the app directory to the path so we can import auth
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from core.auth import create_test_token

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnterpriseFeaturesTester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = {}
        
        # Create test token for authentication
        self.test_token = create_test_token()
        self.session.headers.update({
            "Authorization": f"Bearer {self.test_token}",
            "Content-Type": "application/json"
        })
    
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        logger.info(f"{status} {test_name}: {details}")
        self.test_results[test_name] = {
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print("ENTERPRISE FEATURES TEST SUMMARY")
        print("="*60)
        
        passed = sum(1 for result in self.test_results.values() if result["success"])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        print("\nDetailed Results:")
        for test_name, result in self.test_results.items():
            status = "✅ PASS" if result["success"] else "❌ FAIL"
            print(f"  {status} {test_name}")
            if not result["success"]:
                print(f"    Details: {result['details']}")
        
        print("="*60)

    # ============================================================================
    # MULTIMODAL AGENT TESTS
    # ============================================================================
    
    async def test_multimodal_domains(self):
        """Test multimodal domain retrieval"""
        try:
            response = self.session.get(f"{self.base_url}/api/enterprise/multimodal/domains")
            if response.status_code == 200:
                data = response.json()
                domains = data.get("domains", [])
                expected_domains = ["healthcare", "education", "agriculture", "finance"]
                
                if all(domain in domains for domain in expected_domains):
                    self.log_test("Multimodal Domains", True, f"Found {len(domains)} domains")
                else:
                    self.log_test("Multimodal Domains", False, f"Missing expected domains. Found: {domains}")
            else:
                self.log_test("Multimodal Domains", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Multimodal Domains", False, str(e))
    
    async def test_multimodal_text_processing(self):
        """Test multimodal text processing"""
        try:
            data = {
                "content_type": "text",
                "domain": "healthcare",
                "processing_requirements": json.dumps(["medical_entities", "sentiment"]),
                "text_content": "Patient shows symptoms of diabetes with elevated blood sugar levels.",
                "metadata": json.dumps({"source": "test", "language": "en"})
            }
            
            response = self.session.post(f"{self.base_url}/api/enterprise/multimodal/process", data=data)
            if response.status_code == 200:
                result = response.json()
                if result.get("success") and "processed_content" in result.get("result", {}):
                    self.log_test("Multimodal Text Processing", True, "Text processed successfully")
                else:
                    self.log_test("Multimodal Text Processing", False, "Invalid response format")
            else:
                self.log_test("Multimodal Text Processing", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Multimodal Text Processing", False, str(e))
    
    async def test_multimodal_metrics(self):
        """Test multimodal metrics retrieval"""
        try:
            response = self.session.get(f"{self.base_url}/api/enterprise/multimodal/metrics")
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "metrics" in data:
                    self.log_test("Multimodal Metrics", True, "Metrics retrieved successfully")
                else:
                    self.log_test("Multimodal Metrics", False, "Invalid response format")
            else:
                self.log_test("Multimodal Metrics", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Multimodal Metrics", False, str(e))

    # ============================================================================
    # HALLUCINATION DETECTION TESTS
    # ============================================================================
    
    async def test_hallucination_detection(self):
        """Test hallucination detection"""
        try:
            # Test with potentially hallucinated response
            test_data = {
                "response": "I am 100% certain that this patient has a rare genetic disorder called XYZ123 that affects only 0.001% of the population. This is definitely the correct diagnosis.",
                "original_query": "What are the symptoms of diabetes?",
                "domain": "healthcare"
            }
            
            response = self.session.post(f"{self.base_url}/api/enterprise/hallucination/detect", json=test_data)
            if response.status_code == 200:
                result = response.json()
                if result.get("success") and "result" in result:
                    detection_result = result["result"]
                    if "is_hallucination" in detection_result:
                        self.log_test("Hallucination Detection", True, 
                                    f"Detection confidence: {detection_result.get('confidence', 0):.2f}")
                    else:
                        self.log_test("Hallucination Detection", False, "Missing detection result")
                else:
                    self.log_test("Hallucination Detection", False, "Invalid response format")
            else:
                self.log_test("Hallucination Detection", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Hallucination Detection", False, str(e))
    
    async def test_hallucination_prevention(self):
        """Test hallucination prevention"""
        try:
            test_data = {
                "response": "This patient definitely has a rare genetic disorder that I'm completely sure about.",
                "original_query": "What could cause these symptoms?",
                "domain": "healthcare"
            }
            
            response = self.session.post(f"{self.base_url}/api/enterprise/hallucination/prevent", json=test_data)
            if response.status_code == 200:
                result = response.json()
                if result.get("success") and "improved_response" in result:
                    improved = result["improved_response"]
                    if len(improved) > len(test_data["response"]):
                        self.log_test("Hallucination Prevention", True, "Response improved with safety measures")
                    else:
                        self.log_test("Hallucination Prevention", True, "Response processed")
                else:
                    self.log_test("Hallucination Prevention", False, "Invalid response format")
            else:
                self.log_test("Hallucination Prevention", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Hallucination Prevention", False, str(e))
    
    async def test_hallucination_metrics(self):
        """Test hallucination metrics retrieval"""
        try:
            response = self.session.get(f"{self.base_url}/api/enterprise/hallucination/metrics")
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "metrics" in data:
                    self.log_test("Hallucination Metrics", True, "Metrics retrieved successfully")
                else:
                    self.log_test("Hallucination Metrics", False, "Invalid response format")
            else:
                self.log_test("Hallucination Metrics", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Hallucination Metrics", False, str(e))

    # ============================================================================
    # LLAMA INTEGRATION TESTS
    # ============================================================================
    
    async def test_llama_models(self):
        """Test Llama model listing"""
        try:
            response = self.session.get(f"{self.base_url}/api/enterprise/llama/models")
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "models" in data:
                    models = data["models"]
                    if len(models) > 0:
                        self.log_test("Llama Models", True, f"Found {len(models)} models")
                    else:
                        self.log_test("Llama Models", False, "No models found")
                else:
                    self.log_test("Llama Models", False, "Invalid response format")
            else:
                self.log_test("Llama Models", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Llama Models", False, str(e))
    
    async def test_llama_health(self):
        """Test Llama service health"""
        try:
            response = self.session.get(f"{self.base_url}/api/enterprise/llama/health")
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "health" in data:
                    self.log_test("Llama Health", True, "Health status retrieved")
                else:
                    self.log_test("Llama Health", False, "Invalid response format")
            else:
                self.log_test("Llama Health", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Llama Health", False, str(e))
    
    async def test_llama_embeddings(self):
        """Test Llama embeddings generation"""
        try:
            test_data = {
                "text": "This is a test text for embedding generation.",
                "model_name": "llama-2-7b"
            }
            
            response = self.session.post(f"{self.base_url}/api/enterprise/llama/embeddings", json=test_data)
            if response.status_code == 200:
                result = response.json()
                if result.get("success") and "embeddings" in result:
                    embeddings = result["embeddings"]
                    if len(embeddings) > 0:
                        self.log_test("Llama Embeddings", True, f"Generated {len(embeddings)}-dimensional embeddings")
                    else:
                        self.log_test("Llama Embeddings", False, "Empty embeddings")
                else:
                    self.log_test("Llama Embeddings", False, "Invalid response format")
            else:
                self.log_test("Llama Embeddings", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Llama Embeddings", False, str(e))

    # ============================================================================
    # ENTERPRISE MONITORING TESTS
    # ============================================================================
    
    async def test_monitoring_start_stop(self):
        """Test monitoring start/stop functionality"""
        try:
            # Start monitoring
            response = self.session.post(f"{self.base_url}/api/enterprise/monitoring/start")
            if response.status_code == 200:
                start_result = response.json()
                if start_result.get("success"):
                    self.log_test("Monitoring Start", True, "Monitoring started successfully")
                    
                    # Wait a moment for metrics to be collected
                    await asyncio.sleep(2)
                    
                    # Stop monitoring
                    response = self.session.post(f"{self.base_url}/api/enterprise/monitoring/stop")
                    if response.status_code == 200:
                        stop_result = response.json()
                        if stop_result.get("success"):
                            self.log_test("Monitoring Stop", True, "Monitoring stopped successfully")
                        else:
                            self.log_test("Monitoring Stop", False, "Failed to stop monitoring")
                    else:
                        self.log_test("Monitoring Stop", False, f"HTTP {response.status_code}")
                else:
                    self.log_test("Monitoring Start", False, "Failed to start monitoring")
            else:
                self.log_test("Monitoring Start", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Monitoring Start/Stop", False, str(e))
    
    async def test_monitoring_metrics(self):
        """Test monitoring metrics retrieval"""
        try:
            response = self.session.get(f"{self.base_url}/api/enterprise/monitoring/metrics?hours=1")
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "summary" in data:
                    summary = data["summary"]
                    if isinstance(summary, dict):
                        self.log_test("Monitoring Metrics", True, "Metrics summary retrieved")
                    else:
                        self.log_test("Monitoring Metrics", False, "Invalid summary format")
                else:
                    self.log_test("Monitoring Metrics", False, "Invalid response format")
            else:
                self.log_test("Monitoring Metrics", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Monitoring Metrics", False, str(e))
    
    async def test_monitoring_alerts(self):
        """Test monitoring alerts retrieval"""
        try:
            response = self.session.get(f"{self.base_url}/api/enterprise/monitoring/alerts?active_only=true")
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "alerts" in data:
                    alerts = data["alerts"]
                    self.log_test("Monitoring Alerts", True, f"Retrieved {len(alerts)} alerts")
                else:
                    self.log_test("Monitoring Alerts", False, "Invalid response format")
            else:
                self.log_test("Monitoring Alerts", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Monitoring Alerts", False, str(e))
    
    async def test_monitoring_health(self):
        """Test monitoring health status"""
        try:
            response = self.session.get(f"{self.base_url}/api/enterprise/monitoring/health")
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "health" in data:
                    health = data["health"]
                    if isinstance(health, dict):
                        self.log_test("Monitoring Health", True, "Health status retrieved")
                    else:
                        self.log_test("Monitoring Health", False, "Invalid health format")
                else:
                    self.log_test("Monitoring Health", False, "Invalid response format")
            else:
                self.log_test("Monitoring Health", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Monitoring Health", False, str(e))

    # ============================================================================
    # UNIFIED ENTERPRISE STATUS TESTS
    # ============================================================================
    
    async def test_enterprise_status(self):
        """Test unified enterprise status endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/api/enterprise/status")
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "enterprise_status" in data:
                    status = data["enterprise_status"]
                    required_keys = ["multimodal_agent", "hallucination_detection", "llama_integration", "monitoring"]
                    
                    if all(key in status for key in required_keys):
                        self.log_test("Enterprise Status", True, "All enterprise features status retrieved")
                    else:
                        self.log_test("Enterprise Status", False, "Missing required status keys")
                else:
                    self.log_test("Enterprise Status", False, "Invalid response format")
            else:
                self.log_test("Enterprise Status", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Enterprise Status", False, str(e))

    # ============================================================================
    # MAIN TEST RUNNER
    # ============================================================================
    
    async def run_all_tests(self):
        """Run all enterprise feature tests"""
        logger.info("Starting Enterprise Features Test Suite")
        logger.info(f"Testing against: {self.base_url}")
        
        # Multimodal Agent Tests
        logger.info("\n" + "="*50)
        logger.info("TESTING MULTIMODAL AGENT FEATURES")
        logger.info("="*50)
        await self.test_multimodal_domains()
        await self.test_multimodal_text_processing()
        await self.test_multimodal_metrics()
        
        # Hallucination Detection Tests
        logger.info("\n" + "="*50)
        logger.info("TESTING HALLUCINATION DETECTION FEATURES")
        logger.info("="*50)
        await self.test_hallucination_detection()
        await self.test_hallucination_prevention()
        await self.test_hallucination_metrics()
        
        # Llama Integration Tests
        logger.info("\n" + "="*50)
        logger.info("TESTING LLAMA INTEGRATION FEATURES")
        logger.info("="*50)
        await self.test_llama_models()
        await self.test_llama_health()
        await self.test_llama_embeddings()
        
        # Enterprise Monitoring Tests
        logger.info("\n" + "="*50)
        logger.info("TESTING ENTERPRISE MONITORING FEATURES")
        logger.info("="*50)
        await self.test_monitoring_start_stop()
        await self.test_monitoring_metrics()
        await self.test_monitoring_alerts()
        await self.test_monitoring_health()
        
        # Unified Status Test
        logger.info("\n" + "="*50)
        logger.info("TESTING UNIFIED ENTERPRISE STATUS")
        logger.info("="*50)
        await self.test_enterprise_status()
        
        # Print summary
        self.print_summary()
        
        # Save results to file
        with open("enterprise_test_results.json", "w") as f:
            json.dump(self.test_results, f, indent=2)
        
        logger.info(f"\nTest results saved to: enterprise_test_results.json")

async def main():
    """Main test runner"""
    import sys
    
    # Get base URL from command line or use default
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    
    # Create tester and run tests
    tester = EnterpriseFeaturesTester(base_url)
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main()) 