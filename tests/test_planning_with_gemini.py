"""
Test Planning Agent with Gemini
Verifies that the Planning Agent creates valid execution plans using Gemini.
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
from backend.agents.planner import PlanningAgent


def test_planning_with_gemini():
    """Test that Planning Agent works with Gemini."""
    print("🧪 Testing Planning Agent with Gemini")
    
    # Check for API key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ GOOGLE_API_KEY not set")
        return False
    
    try:
        # Initialize Gemini LLM
        llm = ChatGoogleGenerativeAI(
            model="models/gemini-flash-latest",
            temperature=0,
            convert_system_message_to_human=True
        )
        
        # Create Planning Agent
        planner = PlanningAgent(llm)
        
        # Test with a simulation request
        user_request = "Simulate a trip from Egyptian Museum to Cairo Tower"
        
        print(f"\n📝 User Request: {user_request}")
        
        # Create plan
        plan = planner.create_plan(user_request)
        
        # Verify plan structure
        print(f"\n✅ Plan Created!")
        print(f"   Plan ID: {plan.plan_id}")
        print(f"   Goal: {plan.goal}")
        print(f"   Steps: {len(plan.steps)}")
        print(f"   Estimated Duration: {plan.estimated_duration_seconds}s")
        print(f"   Complexity: {plan.complexity_score}/10")
        
        print(f"\n📋 Step Breakdown:")
        for step in plan.steps:
            print(f"   {step.step_id}. {step.description}")
        
        # Validation checks
        assert plan.plan_id is not None, "Plan ID missing"
        assert plan.goal == user_request, "Goal doesn't match request"
        assert len(plan.steps) >= 3, "Plan should have at least 3 steps"
        assert plan.estimated_duration_seconds > 0, "Duration should be positive"
        assert 1 <= plan.complexity_score <= 10, "Complexity should be 1-10"
        
        print("\n✅ All validations passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_arabic_planning():
    """Test Planning Agent with Arabic request."""
    print("\n" + "="*60)
    print("🧪 Testing Planning Agent with Arabic Request")
    
    try:
        llm = ChatGoogleGenerativeAI(
            model="models/gemini-flash-latest",
            temperature=0,
            convert_system_message_to_human=True
        )
        
        planner = PlanningAgent(llm)
        
        # Arabic request
        user_request = "Simulate a trip from شارع الامل to شارع الكوثر"
        
        print(f"\n📝 User Request: {user_request}")
        
        plan = planner.create_plan(user_request)
        
        print(f"\n✅ Plan Created for Arabic Request!")
        print(f"   Goal: {plan.goal}")
        print(f"   Steps: {len(plan.steps)}")
        
        # Check if Arabic is preserved in goal
        if "شارع الامل" in plan.goal and "شارع الكوثر" in plan.goal:
            print("✅ Arabic text preserved in plan goal")
        else:
            print("⚠️ Arabic text may have been transliterated")
            print(f"   Goal: {plan.goal}")
        
        return True
        
    except Exception as e:
        print(f"❌ Arabic planning test failed: {e}")
        return False


def test_complex_request():
    """Test Planning Agent with complex multi-step request."""
    print("\n" + "="*60)
    print("🧪 Testing Planning Agent with Complex Request")
    
    try:
        llm = ChatGoogleGenerativeAI(
            model="models/gemini-flash-latest",
            temperature=0,
            convert_system_message_to_human=True
        )
        
        planner = PlanningAgent(llm)
        
        # Complex request
        user_request = "Create traffic scenarios for rush hour at 8am, noon, and 6pm from Tahrir Square to Giza Pyramids"
        
        print(f"\n📝 User Request: {user_request}")
        
        plan = planner.create_plan(user_request)
        
        print(f"\n✅ Complex Plan Created!")
        print(f"   Steps: {len(plan.steps)}")
        print(f"   Complexity: {plan.complexity_score}/10")
        
        # Complex requests should have higher complexity
        assert plan.complexity_score >= 5, "Complex request should have higher complexity score"
        assert len(plan.steps) >= 5, "Complex request should have more steps"
        
        print("✅ Complexity checks passed!")
        return True
        
    except Exception as e:
        print(f"❌ Complex planning test failed: {e}")
        return False


if __name__ == "__main__":
    print("="*60)
    print("🚀 Planning Agent + Gemini Tests")
    print("="*60)
    
    results = []
    
    results.append(("Basic Planning", test_planning_with_gemini()))
    results.append(("Arabic Planning", test_arabic_planning()))
    results.append(("Complex Request", test_complex_request()))
    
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
        print("\n🎉 All planning tests PASSED!")
        sys.exit(0)
    else:
        print("\n⚠️ Some tests failed.")
        sys.exit(1)
