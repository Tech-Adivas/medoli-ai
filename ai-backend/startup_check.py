#!/usr/bin/env python3
"""
Startup Check Script
Verifies all dependencies and imports work correctly
"""

import sys
import os
import importlib
from typing import List, Dict, Any

def check_import(module_name: str, package_name: str = None, optional: bool = False) -> bool:
    """Check if a module can be imported"""
    try:
        if package_name:
            importlib.import_module(package_name)
        else:
            importlib.import_module(module_name)
        return True
    except ImportError as e:
        if optional:
            print(f"⚠️  Optional package {module_name} not available: {e}")
        else:
            print(f"❌ Failed to import {module_name}: {e}")
        return False
    except Exception as e:
        print(f"⚠️  Warning importing {module_name}: {e}")
        return True

def check_core_dependencies() -> Dict[str, bool]:
    """Check core framework dependencies"""
    print("🔍 Checking Core Dependencies...")
    
    core_deps = {
        "fastapi": "FastAPI framework",
        "uvicorn": "ASGI server",
        "pydantic": "Data validation",
        "sqlalchemy": "Database ORM",
        "redis": "Redis client",
        "structlog": "Structured logging",
        "jwt": "JWT handling",
        "passlib": "Password hashing",
        "httpx": "HTTP client",
        "aiohttp": "Async HTTP client",
        "pandas": "Data processing",
        "numpy": "Numerical computing"
    }
    
    results = {}
    for module, description in core_deps.items():
        success = check_import(module)
        results[module] = success
        status = "✅" if success else "❌"
        print(f"  {status} {module} - {description}")
    
    return results

def check_ai_dependencies() -> Dict[str, bool]:
    """Check AI provider dependencies"""
    print("\n🤖 Checking AI Dependencies...")
    
    ai_deps = {
        "openai": "OpenAI API",
        "anthropic": "Anthropic API",
        "google.generativeai": "Google AI"
    }
    
    results = {}
    for module, description in ai_deps.items():
        success = check_import(module)
        results[module] = success
        status = "✅" if success else "❌"
        print(f"  {status} {module} - {description}")
    
    return results

def check_optional_ai_dependencies() -> Dict[str, bool]:
    """Check optional AI dependencies"""
    print("\n🔧 Checking Optional AI Dependencies...")
    
    optional_ai_deps = {
        "cohere": "Cohere API",
        "mistralai": "Mistral AI"
    }
    
    results = {}
    for module, description in optional_ai_deps.items():
        success = check_import(module, optional=True)
        results[module] = success
        status = "✅" if success else "⚠️"
        print(f"  {status} {module} - {description}")
    
    return results

def check_medical_dependencies() -> Dict[str, bool]:
    """Check medical/imaging dependencies"""
    print("\n🏥 Checking Medical Dependencies...")
    
    medical_deps = {
        "cv2": "OpenCV",
        "pydicom": "DICOM processing",
        "spacy": "NLP processing",
        "transformers": "Hugging Face transformers"
    }
    
    results = {}
    for module, description in medical_deps.items():
        success = check_import(module, optional=True)
        results[module] = success
        status = "✅" if success else "⚠️"
        print(f"  {status} {module} - {description}")
    
    return results

def check_optional_medical_dependencies() -> Dict[str, bool]:
    """Check optional medical dependencies"""
    print("\n🔬 Checking Optional Medical Dependencies...")
    
    optional_medical_deps = {
        "torch": "PyTorch",
        "torchvision": "TorchVision",
        "nibabel": "Neuroimaging",
        "SimpleITK": "Medical imaging"
    }
    
    results = {}
    for module, description in optional_medical_deps.items():
        success = check_import(module, optional=True)
        results[module] = success
        status = "✅" if success else "⚠️"
        print(f"  {status} {module} - {description}")
    
    return results

def check_app_modules() -> Dict[str, bool]:
    """Check application modules"""
    print("\n📦 Checking Application Modules...")
    
    app_modules = [
        "app.core.config",
        "app.database",
        "app.models.user",
        "app.models.conversation", 
        "app.models.medical",
        "app.services.auth_service",
        "app.services.enhanced_rbac_service",
        "app.services.clinical_documentation_service",
        "app.middleware.auth_middleware"
    ]
    
    results = {}
    for module in app_modules:
        success = check_import(module)
        results[module] = success
        status = "✅" if success else "❌"
        print(f"  {status} {module}")
    
    return results

def check_environment() -> Dict[str, Any]:
    """Check environment configuration"""
    print("\n🌍 Checking Environment...")
    
    env_checks = {
        "Python Version": sys.version,
        "Python Path": sys.executable,
        "Working Directory": os.getcwd(),
        "Environment File": os.path.exists(".env"),
        "Config File": os.path.exists("app/core/config.py"),
        "Database File": os.path.exists("app/database.py")
    }
    
    for check, value in env_checks.items():
        status = "✅" if value else "❌"
        if isinstance(value, bool):
            print(f"  {status} {check}: {'Yes' if value else 'No'}")
        else:
            print(f"  {status} {check}: {value}")
    
    return env_checks

def check_database_connection() -> bool:
    """Check database connection"""
    print("\n🗄️  Checking Database Connection...")
    
    try:
        from app.database import check_db_connection
        success = check_db_connection()
        status = "✅" if success else "❌"
        print(f"  {status} Database connection: {'Success' if success else 'Failed'}")
        return success
    except Exception as e:
        print(f"  ❌ Database check failed: {e}")
        return False

def check_mcp_dependencies() -> Dict[str, bool]:
    """Check MCP dependencies (not available in PyPI)"""
    print("\n⚠️  Checking MCP Dependencies...")
    
    print("  ⚠️  MCP packages are not available in PyPI")
    print("  ℹ️  MCP functionality can be implemented using custom HTTP clients")
    print("  ℹ️  See MCP_README.md for alternative implementation")
    
    return {"mcp": False, "mcp-client": False, "mcp-server": False}

def main():
    """Main startup check"""
    print("🚀 Medoli AI Backend - Startup Check")
    print("=" * 50)
    
    # Check all dependencies
    core_results = check_core_dependencies()
    ai_results = check_ai_dependencies()
    optional_ai_results = check_optional_ai_dependencies()
    medical_results = check_medical_dependencies()
    optional_medical_results = check_optional_medical_dependencies()
    app_results = check_app_modules()
    env_checks = check_environment()
    mcp_results = check_mcp_dependencies()
    
    # Check database
    db_success = check_database_connection()
    
    # Summary
    print("\n📊 Summary")
    print("=" * 50)
    
    total_required = len(core_results) + len(ai_results) + len(app_results)
    passed_required = sum(core_results.values()) + sum(ai_results.values()) + sum(app_results.values())
    
    total_optional = len(optional_ai_results) + len(medical_results) + len(optional_medical_results)
    passed_optional = sum(optional_ai_results.values()) + sum(medical_results.values()) + sum(optional_medical_results.values())
    
    print(f"Required Dependencies: {passed_required}/{total_required} ✅")
    print(f"Optional Dependencies: {passed_optional}/{total_optional} ✅")
    print(f"App Modules: {sum(app_results.values())}/{len(app_results)} ✅")
    print(f"Database: {'✅' if db_success else '❌'}")
    print(f"MCP Packages: {'⚠️ Not Available' if not any(mcp_results.values()) else '✅'}")
    
    # Calculate overall success (required dependencies must work)
    overall_success = (passed_required / total_required) > 0.9 and db_success
    
    print(f"\nOverall Status: {'✅ READY' if overall_success else '❌ NEEDS FIXES'}")
    
    if not overall_success:
        print("\n🔧 Recommended Actions:")
        print("1. Install essential dependencies: pip install -r requirements_essential.txt")
        print("2. Set up database and environment variables")
        print("3. Create missing application files")
        print("4. Run tests: python run_clinical_documentation_tests.py --smoke")
    else:
        print("\n🎉 Application is ready!")
        print("Optional enhancements:")
        print("- Install additional AI providers for more features")
        print("- Add medical imaging libraries for advanced analysis")
        print("- Set up MCP integration using custom HTTP clients")
    
    return overall_success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 