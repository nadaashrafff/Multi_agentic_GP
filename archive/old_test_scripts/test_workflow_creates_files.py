"""
Quick test to verify the workflow creates files NOW
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

def test_workflow_now():
    """Test if workflow creates new scenarios after fixes"""
    print("=" * 60)
    print("TESTING: Workflow Scenario Creation (After Bug Fixes)")
    print("=" * 60)
    
    # Count existing scenarios
    scenarios_dir = Path("scenarios")
    existing_files = list(scenarios_dir.glob("*.json")) if scenarios_dir.exists() else []
    print(f"\n📁 Existing scenarios: {len(existing_files)}")
    
    # Import and run
    from brain.workflow import TrafficSimulationAgent
    import logging
    logging.basicConfig(level=logging.INFO)
    
    print("\n🚀 Initializing agent...")
    agent = TrafficSimulationAgent(llm_provider="ollama", model="llama3.2")
    
    print("\n📝 Test Request: 'Simulate Drive trip from Egyptian Museum to Cairo Tower at 8:00'")
    result = agent.run("Simulate Drive trip from Egyptian Museum to Cairo Tower at 8:00")
    
    # Check what was created
    new_files = list(scenarios_dir.glob("*.json")) if scenarios_dir.exists() else []
    print(f"\n📁 Total scenarios now: {len(new_files)}")
    
    if len(new_files) > len(existing_files):
        # New file created!
        latest = sorted(new_files, reverse=True)[0]
        print(f"\n✅ SUCCESS! New file created:")
        print(f"   Filename: {latest.name}")
        print(f"   Size: {latest.stat().st_size} bytes")
        
        # Check if it has descriptive name
        if "egyptian" in latest.name.lower() or "cairo_tower" in latest.name.lower():
            print("   ✅ HAS DESCRIPTIVE NAME!")
        elif "loc_" in latest.name:
            print("   ⚠️ WARNING: Using coordinate-based name")
            print("   This means origin_name/destination_name weren't passed to build_scenario")
        else:
            print("   ❓ Miscellaneous name pattern")
            
    else:
        print("\n❌ FAILED: No new file created!")
        print("The workflow still has issues...")
    
    return result

if __name__ == "__main__":
    test_workflow_now()
