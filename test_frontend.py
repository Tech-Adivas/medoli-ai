#!/usr/bin/env python3
"""
Test script to verify React frontend builds correctly
"""
import subprocess
import os
import sys

def run_command(cmd, cwd=None):
    """Run a shell command and return success status"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def test_frontend_dependencies():
    """Test that frontend dependencies can be installed"""
    print("Testing Frontend Dependencies...")
    
    webapp_dir = "/home/ubuntu/medora-ai/webapp"
    
    if not os.path.exists(os.path.join(webapp_dir, "package.json")):
        print("❌ package.json not found in webapp directory")
        return False
    
    success, stdout, stderr = run_command("npm install", cwd=webapp_dir)
    if success:
        print("✅ Frontend dependencies installed successfully")
        return True
    else:
        print(f"❌ Frontend dependency installation failed: {stderr}")
        return False

def test_typescript_compilation():
    """Test that TypeScript compiles without errors"""
    print("\nTesting TypeScript Compilation...")
    
    webapp_dir = "/home/ubuntu/medora-ai/webapp"
    
    success, stdout, stderr = run_command("npm run build", cwd=webapp_dir)
    if success:
        print("✅ TypeScript compilation successful")
        return True
    else:
        print(f"❌ TypeScript compilation failed: {stderr}")
        return False

def test_frontend_start():
    """Test that frontend can start (quick check)"""
    print("\nTesting Frontend Start...")
    
    webapp_dir = "/home/ubuntu/medora-ai/webapp"
    
    success, stdout, stderr = run_command("timeout 10s npm start", cwd=webapp_dir)
    if "error" not in stderr.lower() and "failed" not in stderr.lower():
        print("✅ Frontend starts without immediate errors")
        return True
    else:
        print(f"❌ Frontend start failed: {stderr}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Frontend Tests...\n")
    
    success = True
    success &= test_frontend_dependencies()
    success &= test_typescript_compilation()
    success &= test_frontend_start()
    
    if success:
        print("\n🎉 All Frontend tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some Frontend tests failed!")
        sys.exit(1)
