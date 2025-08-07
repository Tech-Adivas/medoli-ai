#!/usr/bin/env python3
"""
Startup script for LangChain Integration Testing
Provides easy access to test all features
"""

import os
import sys
import subprocess
from pathlib import Path

def print_banner():
    """Print startup banner"""
    print("=" * 80)
    print("LANGCHAIN INTEGRATION TESTING SUITE")
    print("=" * 80)
    print("This script helps you test the complete LangChain integration")
    print("Choose an option to get started:")
    print()

def run_simple_test():
    """Run the standalone test suite"""
    print("[TEST] Running Standalone Test Suite...")
    try:
        result = subprocess.run([sys.executable, "test_standalone.py"], 
                              capture_output=True, text=True, cwd=os.getcwd())
        print(result.stdout)
        if result.stderr:
            print("Errors:", result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"[ERROR] Error running standalone test: {e}")
        return False

def run_complete_test():
    """Run the complete test suite"""
    print("[TEST] Running Complete Test Suite...")
    try:
        result = subprocess.run([sys.executable, "test_complete_integration.py"], 
                              capture_output=True, text=True, cwd=os.getcwd())
        print(result.stdout)
        if result.stderr:
            print("Errors:", result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"[ERROR] Error running complete test: {e}")
        return False

def check_dependencies():
    """Check if all dependencies are installed"""
    print("[CHECK] Checking Dependencies...")
    
    required_packages = [
        "langchain",
        "langchain-openai", 
        "langchain-anthropic",
        "langchain-google-genai",
        "chromadb",
        "sentence-transformers",
        "pydantic",
        "PyJWT",
        "fastapi",
        "structlog"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"[OK] {package}")
        except ImportError:
            print(f"[MISSING] {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n[WARNING] Missing packages: {', '.join(missing_packages)}")
        print("Install them with: pip install " + " ".join(missing_packages))
        return False
    else:
        print("\n[SUCCESS] All dependencies are installed!")
        return True

def check_files():
    """Check if all required files exist"""
    print("[CHECK] Checking Required Files...")
    
    required_files = [
        "app/services/langchain_integration_service.py",
        "app/services/medical_rag_service.py", 
        "app/core/auth.py",
        "app/core/config.py",
        "test_langchain_simple.py",
        "test_complete_integration.py"
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"[OK] {file_path}")
        else:
            print(f"[MISSING] {file_path}")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n[WARNING] Missing files: {', '.join(missing_files)}")
        return False
    else:
        print("\n[SUCCESS] All required files exist!")
        return True

def main():
    """Main function"""
    print_banner()
    
    while True:
        print("Options:")
        print("1. Check Dependencies")
        print("2. Check Files")
        print("3. Run Simple Test")
        print("4. Run Complete Test")
        print("5. Run All Checks")
        print("6. Exit")
        print()
        
        choice = input("Enter your choice (1-6): ").strip()
        
        if choice == "1":
            check_dependencies()
        elif choice == "2":
            check_files()
        elif choice == "3":
            run_simple_test()
        elif choice == "4":
            run_complete_test()
        elif choice == "5":
            print("[CHECK] Running All Checks...")
            deps_ok = check_dependencies()
            files_ok = check_files()
            
            if deps_ok and files_ok:
                print("\n[SUCCESS] All checks passed! Ready for testing.")
                test_choice = input("Run tests now? (y/n): ").strip().lower()
                if test_choice == 'y':
                    simple_ok = run_simple_test()
                    if simple_ok:
                        complete_ok = run_complete_test()
                        if complete_ok:
                            print("\n[SUCCESS] ALL TESTS PASSED! Ready for production.")
                        else:
                            print("\n[WARNING] Complete test failed. Check implementation.")
                    else:
                        print("\n[WARNING] Simple test failed. Check basic setup.")
            else:
                print("\n[ERROR] Some checks failed. Please fix issues before testing.")
        elif choice == "6":
            print("[EXIT] Goodbye!")
            break
        else:
            print("[ERROR] Invalid choice. Please enter 1-6.")
        
        print("\n" + "-" * 40 + "\n")

if __name__ == "__main__":
    main() 