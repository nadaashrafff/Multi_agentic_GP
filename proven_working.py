#!/usr/bin/env python3
"""
PROVEN WORKING DEMO - Uses actual Lane IDs from spawn_car_correct.json
Lane 32 and Border 1160 are PROVEN to work in the map
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.architect import Architect
from backend.tools.operator import Operator

def proven_working_demo():
    """Test with PROVEN Lane IDs that exist in the map."""
    
    print("=" * 70)
    print("🚦 PROVEN WORKING DEMO - Actual Lane IDs")
    print("="  * 70)
    
    print("\n📍 Using PROVEN Lane IDs from spawn_car_correct.json:")
    print("   Origin: Lane 32 (SuddenlyAppear)")
    print("   Destination: Border 1160")
    print("   Mode: Drive")
    print("   Time: 0:00 (start of simulation)")
    print("-" * 70)
    
    # Initialize
    architect = Architect()
    operator = Operator()
    
    # Generate JSON with PROVEN Lane IDs
    print("\n📋 Architect - Generating TripEndpoint JSON...")
    
    trip = architect.generate_trip(
        origin_lane_id=32,  # PROVEN to work
        destination_border_id=1160,  # PROVEN to work
        departure_hour=0,
        mode="Drive",
        purpose="Work"
    )
    
    scenario = architect.generate_person([trip])
    
    print("   ✅ TripEndpoint JSON generated:")
    print(json.dumps(scenario, indent=2))
    
    # Save
    filename = "scenarios/proven_working_demo.json"
    Path("scenarios").mkdir(exist_ok=True)
    with open(filename, 'w') as f:
        json.dump(scenario, f, indent=2)
    print(f"\n   💾 Saved to: {filename}")
    
    # Start server
    print("\n🚀 Operator - Starting server...")
    try:
        operator.start_server()
        print("   ✅ Server started")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return
    
    try:
        # Add person
        print("\n🎮 Adding person to simulation...")
        operator.add_person(scenario)
        print("   ✅ Person added successfully!")
        
        # Run simulation
        print("\n⏱️  Running simulation for 1 hour...")
        target_time = 3600  # 1 hour to ensure completion
        operator.goto_time(target_time)
        print(f"   ✅ Simulation ran successfully!")
        
        # Get results
        print("\n📊 Getting results...")
        finished_trips = operator.get_finished_trips()  # This is a LIST, not a dict!
        
        if finished_trips and len(finished_trips) > 0:
            trip_data = finished_trips[0]  # Get first trip from the list
            
            print("\n" + "=" * 70)
            print("✅ SUCCESS! COMPLETE WORKFLOW WORKING!")
            print("=" * 70)
            print(f"📏 Distance: {trip_data.get('distance_crossed', 'N/A')}")
            print(f"⏱️  Duration: {trip_data.get('duration', 'N/A')}")
            print(f"🏁 Finished at: {trip_data.get('finished_at', 'N/A')}")
            print(f"📄 JSON file: {filename}")
            print("=" * 70)
            
            print("\n🎉 THIS PROVES THE COMPLETE WORKFLOW WORKS:")
            print("   ✅ Architect: Generates TripEndpoint JSON")
            print("   ✅ Operator: Accepts and runs simulation")
            print("   ✅ Results: Returns distance and time")
            print("\n💡 NEXT STEP:")
            print("   Map your Arabic street names to ACTUAL Lane/Border IDs")
            print("   from your El Shorouk map!")
            print("=" * 70)
        else:
            print("   ⚠️  Trip not finished yet - might need more time")
            print("   ℹ️  But person was added successfully!")
        
    finally:
        print("\n🛑 Stopping server...")
        operator.stop_server()
        print("   ✅ Done\n")

if __name__ == "__main__":
    try:
        proven_working_demo()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
