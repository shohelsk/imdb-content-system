#!/usr/bin/env python3
"""
Verification script to check if the IMDb Content System is properly set up.
Run this script to verify all dependencies and configurations.
"""

import sys
import os

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print("✓ Python version: {}.{}.{} (OK)".format(version.major, version.minor, version.micro))
        return True
    else:
        print("✗ Python version: {}.{}.{} (Need 3.8+)".format(version.major, version.minor, version.micro))
        return False

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'flask',
        'pymongo',
        'pandas',
        'dotenv',
        'werkzeug',
        'pytest'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package} installed")
        except ImportError:
            print(f"✗ {package} not installed")
            missing.append(package)
    
    return len(missing) == 0

def check_directories():
    """Check if required directories exist"""
    required_dirs = ['app', 'config', 'tests', 'uploads']
    
    all_exist = True
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✓ Directory '{directory}' exists")
        else:
            print(f"✗ Directory '{directory}' missing")
            all_exist = False
    
    return all_exist

def check_files():
    """Check if required files exist"""
    required_files = [
        'run.py',
        'requirements.txt',
        '.env.example',
        'README.md',
        'app/__init__.py',
        'app/models/movie.py',
        'app/routes/content_routes.py',
        'config/settings.py'
    ]
    
    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ File '{file}' exists")
        else:
            print(f"✗ File '{file}' missing")
            all_exist = False
    
    return all_exist

def check_env_file():
    """Check if .env file exists"""
    if os.path.exists('.env'):
        print("✓ .env file exists")
        return True
    else:
        print("⚠ .env file not found (copy from .env.example)")
        return False

def check_mongodb():
    """Check if MongoDB is accessible"""
    try:
        from pymongo import MongoClient
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=2000)
        client.server_info()
        print("✓ MongoDB is accessible")
        client.close()
        return True
    except Exception as e:
        print(f"✗ MongoDB not accessible: {str(e)}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("IMDb Content System - Setup Verification")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Directories", check_directories),
        ("Files", check_files),
        ("Environment File", check_env_file),
        ("MongoDB Connection", check_mongodb)
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n{name}:")
        print("-" * 40)
        result = check_func()
        results.append(result)
    
    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Passed: {passed}/{total} checks")
    
    if passed == total:
        print("\n✓ All checks passed! System is ready to run.")
        print("\nNext steps:")
        print("1. Start MongoDB: mongod")
        print("2. Run the application: python run.py")
        print("3. Test the API: curl http://localhost:5000/api/health")
        return 0
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Create .env file: cp .env.example .env")
        print("3. Create uploads directory: mkdir uploads")
        print("4. Start MongoDB: mongod")
        return 1

if __name__ == "__main__":
    sys.exit(main())


