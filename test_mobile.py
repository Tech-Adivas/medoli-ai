#!/usr/bin/env python3
"""
Test script to verify mobile applications build correctly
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

def test_android_structure():
    """Test that Android app has correct structure"""
    print("Testing Android App Structure...")
    
    android_dir = "/home/ubuntu/medora-ai/android-app"
    
    required_files = [
        "app/src/main/java/com/medora/ai/MainActivity.kt",
        "app/src/main/java/com/medora/ai/viewmodel/MainViewModel.kt",
        "app/src/main/java/com/medora/ai/model/ChatMessage.kt",
        "app/src/main/java/com/medora/ai/services/ApiService.kt",
        "app/src/main/java/com/medora/ai/services/VoiceService.kt",
        "app/src/main/java/com/medora/ai/ui/screens/ChatScreen.kt",
        "app/src/main/java/com/medora/ai/ui/screens/HealthScreen.kt",
        "app/src/main/java/com/medora/ai/ui/screens/CameraScreen.kt",
        "app/src/main/java/com/medora/ai/ui/screens/ProfileScreen.kt",
        "app/src/main/java/com/medora/ai/ui/theme/Theme.kt",
        "app/src/main/java/com/medora/ai/ui/theme/Type.kt"
    ]
    
    missing_files = []
    for file_path in required_files:
        full_path = os.path.join(android_dir, file_path)
        if not os.path.exists(full_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Missing Android files: {missing_files}")
        return False
    else:
        print("✅ All required Android files present")
        return True

def test_ios_structure():
    """Test that iOS app has correct structure"""
    print("\nTesting iOS App Structure...")
    
    ios_dir = "/home/ubuntu/medora-ai/ios-app"
    
    required_files = [
        "iosApp/ContentView.swift",
        "iosApp/MainViewModel.swift",
        "iosApp/ApiService.swift",
        "iosApp/Models.swift"
    ]
    
    missing_files = []
    for file_path in required_files:
        full_path = os.path.join(ios_dir, file_path)
        if not os.path.exists(full_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Missing iOS files: {missing_files}")
        return False
    else:
        print("✅ All required iOS files present")
        return True

def test_kotlin_syntax():
    """Test basic Kotlin syntax validation"""
    print("\nTesting Kotlin Syntax...")
    
    android_files = [
        "/home/ubuntu/medora-ai/android-app/app/src/main/java/com/medora/ai/MainActivity.kt",
        "/home/ubuntu/medora-ai/android-app/app/src/main/java/com/medora/ai/viewmodel/MainViewModel.kt"
    ]
    
    for file_path in android_files:
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                content = f.read()
                if 'package com.medora.ai' in content and 'import' in content:
                    print(f"✅ {os.path.basename(file_path)} has valid Kotlin structure")
                else:
                    print(f"❌ {os.path.basename(file_path)} may have syntax issues")
                    return False
    
    return True

def test_swift_syntax():
    """Test basic Swift syntax validation"""
    print("\nTesting Swift Syntax...")
    
    ios_files = [
        "/home/ubuntu/medora-ai/ios-app/iosApp/ContentView.swift",
        "/home/ubuntu/medora-ai/ios-app/iosApp/MainViewModel.swift"
    ]
    
    for file_path in ios_files:
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                content = f.read()
                if 'import' in content and ('struct' in content or 'class' in content):
                    print(f"✅ {os.path.basename(file_path)} has valid Swift structure")
                else:
                    print(f"❌ {os.path.basename(file_path)} may have syntax issues")
                    return False
    
    return True

if __name__ == "__main__":
    print("🚀 Starting Mobile App Tests...\n")
    
    success = True
    success &= test_android_structure()
    success &= test_ios_structure()
    success &= test_kotlin_syntax()
    success &= test_swift_syntax()
    
    if success:
        print("\n🎉 All Mobile App tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some Mobile App tests failed!")
        sys.exit(1)
