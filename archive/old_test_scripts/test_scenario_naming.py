"""
Quick test to verify scenario creation with descriptive names
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from brain.workflow import TrafficSimulationAgent
import logging

logging.basicConfig(level=logging.INFO)

def test_scenario_creation():
    """Test that scenarios are created with proper descriptive names"""
    print("=== Testing Scenario Creation ===\n")
    
    # Initialize agent
    agent = TrafficSimulationAgent(
        llm_provider="ollama",
        model="llama3.2"
    )
    
    # Test request
    request = "Simulate a Drive trip from Egyptian Museum to Cairo Tower at 8:00"
    print(f"Request: {request}\n")
    
    print("Running workflow...")
    result = agent.run(request)
    
    # Check result
    print("\n=== Results ===")
    
    if result.get("execution_plan"):
        plan = result["execution_plan"]
        print(f"✅ Plan created: {plan.goal}")
        print(f"   Steps: {len(plan.steps)}")
    
    if result.get("scenario_json"):
        scenario = result["scenario_json"]
        print(f"✅ Scenario created")
        print(f"   Trips: {len(scenario.get('trips', []))}")
    
    # Check generated files
    scenarios_dir = Path("scenarios")
    if scenarios_dir.exists():
        files = sorted(scenarios_dir.glob("*.json"), reverse=True)
        if files:
            latest = files[0]
            print(f"\n✅ Latest file: {latest.name}")
            print(f"   Size: {latest.stat().st_size} bytes")
            
            # Check if filename is descriptive
            if "egyptian_museum" in latest.name.lower() or "cairo_tower" in latest.name.lower():
                print("   ✅ DESCRIPTIVE FILENAME!")
            else:
                print(f"   ⚠️ Generic filename: {latest.name}")
        else:
            print("\n❌ No scenario files found")
    
    return result


if __name__ == "__main__":
    test_scenario_creation()
