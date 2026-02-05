
import os
import sys
from dotenv import load_dotenv

# Add parent dir to path
sys.path.append(os.getcwd())

load_dotenv()

from backend.brain.workflow import TrafficSimulationAgent

def test_reproduction():
    agent = TrafficSimulationAgent(llm_provider="google", model="models/gemini-flash-latest")
    
    query = "شارع أحمد عرابي الي شارع السادات"
    # Match the intent params extraction if possible, or just let the agent extract it
    results = agent.run(query)
    
    print("\n--- WORKFLOW RESULTS ---")
    print(f"User Input: {results.get('user_input')}")
    
    print("\n--- STEP RESULTS ---")
    step_results = results.get("step_results", {})
    for idx, res in step_results.items():
        print(f"Step {idx}: Type={type(res)}")
        if isinstance(res, dict):
            print(f"  Keys: {list(res.keys())}")
            if "distance" in res:
                print(f"  DISTANCE FOUND: {res['distance']}")
            if "time" in res:
                print(f"  TIME FOUND: {res['time']}")
            if "scenario_name" in res:
                print(f"  SCENARIO_NAME FOUND: {res['scenario_name']}")
        else:
            print(f"  Content: {res}")

if __name__ == "__main__":
    test_reproduction()
