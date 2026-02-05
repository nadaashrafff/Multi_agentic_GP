#!/usr/bin/env python3
"""
COMPLETE MULTI-AGENT WORKFLOW TEST
Shows the proper flow: Geographer → Architect → Operator
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.geographer import Geographer
from backend.tools.architect import Architect
from backend.tools.operator import Operator

def test_complete_workflow():
    """
    Complete workflow:
    1. Geographer: Street names → Lane IDs
    2. Architect: Lane IDs → TripEndpoint JSON
    3. Operator: JSON → Simulation → Distance + Time
    """
    
    print("=" * 70)
    print("🚦 COMPLETE MULTI-AGENT WORKFLOW TEST")
    print("=" * 70)
    
    # Define trip
    origin_street = "Abd El Hamid Lotfy"
    destination_street = "Al Golf"
    departure_hour = 9
    mode = "Drive"
    
    print(f"\n📍 Trip: {origin_street} → {destination_street} at {departure_hour}:00")
    print("-" * 70)
    
    # Step 1: Start server first (Operator needs it)
    print("\n🚀 STEP 1: Starting AB Street server...")
    operator = Operator()
    
    try:
        operator.start_server()
        print("   ✅ Server started")
    except Exception as e:
        print(f"   ❌ Server failed: {e}")
        return
    
    try:
        # Step 2: Geographer converts street names to Lane IDs
        print(f"\n🗺️  STEP 2: Geographer - Converting street names to Lane IDs...")
        geographer = Geographer()
        
        try:
            origin_lane_id = geographer.get_lane_id_from_road(origin_street)
            dest_lane_id = geographer.get_lane_id_from_road(destination_street)
            
            print(f"   ✅ {origin_street} → Lane ID: {origin_lane_id}")
            print(f"   ✅ {destination_street} → Lane ID: {dest_lane_id}")
        except Exception as e:
            print(f"   ⚠️  Could not get Lane IDs: {e}")
            print(f"   🔄 Falling back to trip estimate endpoint...")
            
            # Fallback: Use trip estimate directly
            result = operator.get_trip_estimate(origin_street, destination_street, mode.lower())
            
            print("\n" + "=" * 70)
            print("✅ RESULTS (via Trip Estimate)")
            print("=" * 70)
            print(f"📏 Distance: {result['distance']}")
            print(f"⏱️  Time: {result['time']}")
            print("=" * 70)
            
            operator.stop_server()
            return
        
        # Step 3: Architect generates TripEndpoint JSON
        print(f"\n📋 STEP 3: Architect - Generating TripEndpoint JSON...")
        architect = Architect()
        
        trip = architect.generate_trip(
            origin_lane_id=origin_lane_id,
            destination_lane_id=dest_lane_id,
            departure_hour=departure_hour,
            mode=mode,
            purpose="Work"
        )
        
        scenario = architect.generate_person([trip])
        print("   ✅ TripEndpoint JSON generated")
        print(f"\n   JSON Preview:")
        print(json.dumps(scenario, indent=2)[:500] + "...")
        
        # Save JSON file
        filename = f"scenarios/{origin_street.lower().replace(' ', '_')}_to_{destination_street.lower().replace(' ', '_')}_tripendpoint.json"
        Path("scenarios").mkdir(exist_ok=True)
        with open(filename, 'w') as f:
            json.dumps(scenario, f, indent=2)
        print(f"   💾 Saved to: {filename}")
        
        # Step 4: Operator runs simulation
        print(f"\n🎮 STEP 4: Operator - Running simulation...")
        
        # Add person to simulation
        operator.add_person(scenario)
        print("   ✅ Person added to simulation")
        
        # Run simulation for some time
        target_time = (departure_hour + 1) * 3600  # 1 hour after departure
        operator.goto_time(target_time)
        print(f"   ✅ Simulation advanced to {departure_hour + 1}:00")
        
        # Get finished trips
        finished_trips = operator.get_finished_trips()
        print(f"   📊 Finished trips: {len(finished_trips.get('trips', []))}")
        
        # Extract results
        if finished_trips.get('trips'):
            trip_data = finished_trips['trips'][0]
            distance = trip_data.get('distance_crossed', 'N/A')
            duration = trip_data.get('duration', 'N/A')
            
            print("\n" + "=" * 70)
            print("✅ SIMULATION RESULTS")
            print("=" * 70)
            print(f"📏 Distance: {distance}")
            print(f"⏱️  Duration: {duration}")
            print(f"📄 JSON file: {filename}")
            print("=" * 70)
        else:
            print("   ⚠️  Trip not completed yet or no data available")
            
            # Fallback to trip estimate
            print("\n   🔄 Using trip estimate instead...")
            result = operator.get_trip_estimate(origin_street, destination_street, mode.lower())
            print(f"   📏 Distance: {result['distance']}")
            print(f"   ⏱️  Time: {result['time']}")
        
    finally:
        # Always stop server
        print("\n🛑 Stopping server...")
        operator.stop_server()
        print("   ✅ Server stopped")
    
    print("\n" + "=" * 70)
    print("🎉 WORKFLOW COMPLETE!")
    print("=" * 70)

if __name__ == "__main__":
    try:
        test_complete_workflow()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
