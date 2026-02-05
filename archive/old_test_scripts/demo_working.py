#!/usr/bin/env python3
"""
ACTUALLY WORKING DEMO - Uses Position format (lat/lon)
This is what works right now!
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.operator import Operator
from backend.tools.architect import Architect

def working_demo():
    """Demonstrate what actually works right now."""
    
    print("=" * 70)
    print("🚦 WORKING TRAFFIC SIMULATION DEMO")
    print("=" * 70)
    
    # Use El Shorouk coordinates (approximate)
    origin_lat, origin_lon = 30.04, 31.60
    dest_lat, dest_lon = 30.05, 31.61
    departure_hour = 9
    
    print(f"\n📍 Trip Details:")
    print(f"   Origin: ({origin_lat}, {origin_lon})")
    print(f"   Destination: ({dest_lat}, {dest_lon})")
    print(f"   Departure: {departure_hour}:00")
    print("-" * 70)
    
    # Initialize
    operator = Operator()
    architect = Architect()
    
    # Start server
    print("\n🚀 Starting server...")
    try:
        operator.start_server()
        print("   ✅ Server started\n")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return
    
    try:
        # Generate TripEndpoint JSON using Position format
        print("📋 Generating TripEndpoint JSON (Position format)...")
        
        trip = architect.generate_trip(
            start_lat=origin_lat,
            start_lon=origin_lon,
            end_lat=dest_lat,
            end_lon=dest_lon,
            departure_hour=departure_hour,
            mode="Drive",
            purpose="Work"
        )
        
        scenario = architect.generate_person([trip])
        
        print("   ✅ JSON generated:")
        print(json.dumps(scenario, indent=2))
        
        # Save JSON file
        filename = "scenarios/working_demo_scenario.json"
        Path("scenarios").mkdir(exist_ok=True)
        with open(filename, 'w') as f:
            json.dump(scenario, f, indent=2)
        print(f"\n   💾 Saved to: {filename}")
        
        # Add person to simulation
        print("\n🎮 Adding person to simulation...")
        try:
            operator.add_person(scenario)
            print("   ✅ Person added successfully")
        except Exception as e:
            print(f"   ❌ Failed to add person: {e}")
            print("   💡 This might happen if coordinates are outside map bounds")
            return
        
        # Run simulation
        print("\n⏱️  Running simulation for 1 hour...")
        target_time = (departure_hour + 1) * 3600
        operator.goto_time(target_time)
        print(f"   ✅ Simulation advanced to {departure_hour + 1}:00")
        
        # Get results
        print("\n📊 Getting results...")
        finished_trips = operator.get_finished_trips()
        
        if finished_trips.get('trips') and len(finished_trips['trips']) > 0:
            trip_data = finished_trips['trips'][0]
            
            print("\n" + "=" * 70)
            print("✅ SIMULATION RESULTS")
            print("=" * 70)
            print(f"📏 Distance: {trip_data.get('distance_crossed', 'N/A')}")
            print(f"⏱️  Duration: {trip_data.get('duration', 'N/A')}")
            print(f"🏁 Completed: {trip_data.get('finished_at', 'N/A')}")
            print(f"📄 JSON file: {filename}")
            print("=" * 70)
            
            print("\n💡 THIS IS WHAT WORKS:")
            print("   ✅ Position format (lat/lon)")
            print("   ✅ TripEndpoint JSON generation")
            print("   ✅ Simulation execution")
            print("   ✅ Results retrieval")
        else:
            print("   ⚠️  No finished trips yet")
            print("   💡 Trip might still be in progress or coords outside map")
        
    finally:
        print("\n🛑 Stopping server...")
        operator.stop_server()
        print("   ✅ Done\n")

if __name__ == "__main__":
    try:
        working_demo()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
