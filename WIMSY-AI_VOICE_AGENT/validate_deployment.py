#!/usr/bin/env python3
"""
Validation script to test WIMSY Voice Agent before deployment
"""

import sys
import os
import importlib.util
import requests
import time

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python version must be 3.8 or higher")
        return False
    print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def check_dependencies():
    """Check if all required packages can be imported"""
    required_packages = [
        'fastapi', 'uvicorn', 'jinja2', 'python_multipart',
        'assemblyai', 'websockets', 'requests', 'dotenv'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} is available")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} is missing")
    
    return len(missing) == 0

def check_file_structure():
    """Check if all required files exist"""
    required_files = [
        'main.py', 'api_routes.py', 'config.py',
        'requirements.txt', 'Dockerfile', 'start.sh',
        'templates/index.html', 'static/js/index.js'
    ]
    
    missing = []
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path} exists")
        else:
            missing.append(file_path)
            print(f"❌ {file_path} is missing")
    
    return len(missing) == 0

def test_api_import():
    """Test if the main application can be imported"""
    try:
        sys.path.insert(0, '.')
        import main
        print("✅ Main application imports successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to import main application: {e}")
        return False

def main():
    print("🧪 WIMSY Voice Agent - Pre-deployment Validation")
    print("=" * 50)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("File Structure", check_file_structure),
        ("Application Import", test_api_import),
    ]
    
    passed = 0
    total = len(checks)
    
    for name, check_func in checks:
        print(f"\n📋 Checking {name}...")
        if check_func():
            passed += 1
        else:
            print(f"❌ {name} check failed")
    
    print(f"\n🎯 Results: {passed}/{total} checks passed")
    
    if passed == total:
        print("🎉 All checks passed! Your application is ready for deployment.")
        print("\n📝 Next steps:")
        print("1. Build Docker image: docker build -t wimsy-voice-agent .")
        print("2. Test locally: docker run -p 8000:8000 wimsy-voice-agent")
        print("3. Deploy to Render using the render.yaml configuration")
        return True
    else:
        print("⚠️  Some checks failed. Please fix the issues before deploying.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
