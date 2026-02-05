"""
Test Gemini Integration
Verifies that Gemini LLM initializes correctly and basic functionality works.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add backend to path
sys.path.append(str(Path(__file__).parent.parent))

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from backend.utils.response_parser import extract_text_from_response


def test_gemini_initialization():
    """Test that Gemini LLM can be initialized."""
    print("🧪 Test 1: Gemini Initialization")
    
    # Check for API key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ GOOGLE_API_KEY not set in environment")
        print("   Please set it in .env file or export GOOGLE_API_KEY=your_key")
        return False
    
    try:
        llm = ChatGoogleGenerativeAI(
            model="models/gemini-flash-latest",
            temperature=0,
            convert_system_message_to_human=True
        )
        print("✅ Gemini LLM initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to initialize Gemini: {e}")
        return False


def test_simple_prompt():
    """Test simple prompt/response with Gemini."""
    print("\n🧪 Test 2: Simple Prompt/Response")
    
    try:
        llm = ChatGoogleGenerativeAI(
            model="models/gemini-flash-latest",
            temperature=0,
            convert_system_message_to_human=True
        )
        
        # Test with a simple message
        messages = [HumanMessage(content="Say 'Hello from Gemini!' and nothing else.")]
        response = llm.invoke(messages)
        
        content = extract_text_from_response(response.content)
        print(f"✅ Gemini Response: {content}")
        return True
    except Exception as e:
        print(f"❌ Failed to get response: {e}")
        return False


def test_arabic_preservation():
    """Test that Gemini preserves Arabic text exactly."""
    print("\n🧪 Test 3: Arabic Text Preservation")
    
    try:
        llm = ChatGoogleGenerativeAI(
            model="models/gemini-flash-latest",
            temperature=0,  # Critical for exact preservation
            convert_system_message_to_human=True
        )
        
        # Test Arabic extraction
        messages = [
            HumanMessage(content="Extract the two street names from this text and return ONLY a JSON: 'من شارع الامل الي شارع الكوثر'. Format: {\"origin\": \"...\", \"destination\": \"...\"}")
        ]
        response = llm.invoke(messages)
        
        content = extract_text_from_response(response.content)
        print(f"   Response: {content}")
        
        # Check if Arabic is preserved
        if "شارع الامل" in content and "شارع الكوثر" in content:
            print("✅ Arabic text preserved correctly")
            return True
        else:
            print("❌ Arabic text was transliterated or corrupted")
            print(f"   Expected: شارع الامل and شارع الكوثر")
            print(f"   Got: {content}")
            return False
            
    except Exception as e:
        print(f"❌ Failed Arabic test: {e}")
        return False


def test_json_output():
    """Test that Gemini can output valid JSON."""
    print("\n🧪 Test 4: JSON Output Format")
    
    try:
        llm = ChatGoogleGenerativeAI(
            model="models/gemini-flash-latest",
            temperature=0,
            convert_system_message_to_human=True
        )
        
        messages = [
            HumanMessage(content='Return this exact JSON and nothing else: {"status": "success", "value": 42}')
        ]
        response = llm.invoke(messages)
        
        # Try to parse as JSON
        import json
        import re
        
        # Extract JSON from response (might have markdown code blocks)
        content = extract_text_from_response(response.content)
        content_clean = content.replace('```json', '').replace('```', '').strip()
        json_match = re.search(r'\{.*\}', content_clean, re.DOTALL)
        
        if json_match:
            parsed = json.loads(json_match.group())
            print(f"✅ Valid JSON output: {parsed}")
            return True
        else:
            print(f"❌ Could not extract JSON from: {content}")
            return False
            
    except Exception as e:
        print(f"❌ JSON test failed: {e}")
        return False


if __name__ == "__main__":
    print("="*60)
    print("🚀 Gemini Integration Tests")
    print("="*60)
    
    results = []
    
    results.append(("Initialization", test_gemini_initialization()))
    results.append(("Simple Prompt", test_simple_prompt()))
    results.append(("Arabic Preservation", test_arabic_preservation()))
    results.append(("JSON Output", test_json_output()))
    
    print("\n" + "="*60)
    print("📊 Test Summary")
    print("="*60)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print(f"\nTotal: {total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("\n🎉 All tests PASSED! Gemini integration is working!")
        sys.exit(0)
    else:
        print("\n⚠️ Some tests failed. Please check the output above.")
        sys.exit(1)
