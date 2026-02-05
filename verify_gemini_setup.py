#!/usr/bin/env python3
"""
Quick verification script - checks Gemini setup WITHOUT making API calls
Run this before testing to verify everything is configured correctly
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv()

print("="*60)
print("🔍 Gemini Setup Verification")
print("="*60)

# Check 1: API Key
print("\n✓ Check 1: API Key")
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    print(f"  ✅ GOOGLE_API_KEY is set (starts with: {api_key[:10]}...)")
else:
    print("  ❌ GOOGLE_API_KEY is NOT set")
    print("  → Add it to .env file")
    sys.exit(1)

# Check 2: Dependencies
print("\n✓ Check 2: Dependencies")
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    print("  ✅ langchain-google-genai is installed")
except ImportError:
    print("  ❌ langchain-google-genai is NOT installed")
    print("  → Run: pip install langchain-google-genai")
    sys.exit(1)

try:
    import google.generativeai as genai
    print("  ✅ google-generativeai is installed")
except ImportError:
    print("  ❌ google-generativeai is NOT installed")
    print("  → Run: pip install google-generativeai")
    sys.exit(1)

# Check 3: Model names in code
print("\n✓ Check 3: Model Names in Code")
files_to_check = {
    "backend/brain/workflow.py": "models/gemini-2.5-flash",
    "backend/conversational.py": "models/gemini-2.5-flash",
    "app.py": "models/gemini-2.5-flash",
    "tests/test_gemini_integration.py": "models/gemini-2.5-flash"
}

all_correct = True
for filepath, expected_model in files_to_check.items():
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        if expected_model in content:
            print(f"  ✅ {filepath}")
        else:
            print(f"  ❌ {filepath} - model name incorrect")
            all_correct = False
    except FileNotFoundError:
        print(f"  ⚠️  {filepath} - file not found")
        all_correct = False

if not all_correct:
    print("\n  ❌ Some files have incorrect model names")
    sys.exit(1)

# Check 4: Available Models (WITHOUT making API calls to avoid quota)
print("\n✓ Check 4: Expected Model Availability")
expected_models = [
    "models/gemini-2.5-flash",
    "models/gemini-flash-latest",
    "models/gemini-pro-latest"
]
print(f"  ℹ️  Expected working models:")
for model in expected_models:
    print(f"     - {model}")

print("\n" + "="*60)
print("✅ ALL CHECKS PASSED!")
print("="*60)
print("\n📋 Next Steps:")
print("  1. If your API key quota is exhausted:")
print("     → Get a fresh key from: https://aistudio.google.com/apikey")
print("  2. Update .env with new key")
print("  3. Run: python tests/test_gemini_integration.py")
print("\n💡 Your Gemini integration is correctly configured!")
print("="*60)
