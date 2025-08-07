#!/usr/bin/env python3
"""
Test Runner for Clinical Documentation Service
Provides easy execution of tests with different options and reporting
"""

import sys
import subprocess
import argparse
import time
from pathlib import Path

def run_tests(test_type="all", verbose=False, coverage=False, output_file=None):
    """Run clinical documentation service tests"""
    
    # Base command
    cmd = ["python", "-m", "pytest"]
    
    # Test file path
    test_file = "tests/unit/test_clinical_documentation_service.py"
    
    # Add test type filter
    if test_type == "unit":
        cmd.extend([test_file + "::TestClinicalDocumentationService"])
    elif test_type == "integration":
        cmd.extend([test_file + "::TestClinicalDocumentationIntegration"])
    elif test_type == "performance":
        cmd.extend([test_file + "::TestClinicalDocumentationPerformance"])
    elif test_type == "error":
        cmd.extend([test_file + "::TestClinicalDocumentationErrorHandling"])
    elif test_type == "voice":
        cmd.extend([test_file + "::TestVoiceToTextProcessor"])
    else:
        cmd.append(test_file)
    
    # Add verbosity
    if verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")
    
    # Add coverage
    if coverage:
        cmd.extend([
            "--cov=app.services.clinical_documentation_service",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov"
        ])
    
    # Add output file
    if output_file:
        cmd.extend([f"--junitxml={output_file}"])
    
    # Execute command
    print(f"Running tests: {' '.join(cmd)}")
    print("=" * 60)
    
    start_time = time.time()
    result = subprocess.run(cmd, capture_output=True, text=True)
    end_time = time.time()
    
    # Print output
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    
    print("=" * 60)
    print(f"Test execution time: {end_time - start_time:.2f} seconds")
    print(f"Exit code: {result.returncode}")
    
    return result.returncode == 0

def run_performance_benchmark():
    """Run performance benchmark tests"""
    print("Running Performance Benchmark Tests...")
    print("=" * 60)
    
    success = run_tests("performance", verbose=True)
    
    if success:
        print("✅ Performance tests passed")
    else:
        print("❌ Performance tests failed")
    
    return success

def run_coverage_report():
    """Generate detailed coverage report"""
    print("Generating Coverage Report...")
    print("=" * 60)
    
    success = run_tests("all", verbose=False, coverage=True)
    
    if success:
        print("✅ Coverage report generated")
        print("📊 HTML coverage report available in htmlcov/")
    else:
        print("❌ Coverage report generation failed")
    
    return success

def run_quick_smoke_test():
    """Run quick smoke test for basic functionality"""
    print("Running Quick Smoke Test...")
    print("=" * 60)
    
    # Run only a few key tests
    cmd = [
        "python", "-m", "pytest",
        "tests/unit/test_clinical_documentation_service.py::TestClinicalDocumentationService::test_service_initialization",
        "tests/unit/test_clinical_documentation_service.py::TestClinicalDocumentationService::test_generate_document_success",
        "-v"
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.stdout:
        print(result.stdout)
    
    success = result.returncode == 0
    
    if success:
        print("✅ Smoke test passed")
    else:
        print("❌ Smoke test failed")
    
    return success

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Test Runner for Clinical Documentation Service")
    parser.add_argument(
        "--type", 
        choices=["all", "unit", "integration", "performance", "error", "voice"],
        default="all",
        help="Type of tests to run"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output"
    )
    parser.add_argument(
        "--coverage", "-c",
        action="store_true",
        help="Generate coverage report"
    )
    parser.add_argument(
        "--output", "-o",
        help="Output file for test results (JUnit XML format)"
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run quick smoke test only"
    )
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Run performance benchmark"
    )
    
    args = parser.parse_args()
    
    print("Clinical Documentation Service - Test Runner")
    print("=" * 60)
    
    # Check if test file exists
    test_file = Path("tests/unit/test_clinical_documentation_service.py")
    if not test_file.exists():
        print(f"❌ Test file not found: {test_file}")
        print("Please ensure you're running this from the ai-backend directory")
        sys.exit(1)
    
    success = True
    
    if args.smoke:
        success = run_quick_smoke_test()
    elif args.benchmark:
        success = run_performance_benchmark()
    elif args.coverage:
        success = run_coverage_report()
    else:
        success = run_tests(args.type, args.verbose, args.coverage, args.output)
    
    if success:
        print("\n🎉 All tests completed successfully!")
        sys.exit(0)
    else:
        print("\n💥 Some tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    main() 