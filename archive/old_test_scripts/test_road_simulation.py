#!/usr/bin/env python3
"""
Simple test script for road-based traffic simulation.
Shows EXACTLY how to use the new workflow:
  Road Names → TripEndpoint JSON → Results (distance, time)
"""

import sys
import json
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.operator import Operator
from backend.tools.architect import Architect

def test_road_based_simulation():
    """
    Complete workflow: Road names → JSON → Simulation → Results
    """
    
    print("="* 70)
    print("🚦 Road-Based Traffic Simulation Test")
    print("=" * 70)
    
    # Step 1: Initialize tools
    print("\n📦 Initializing tools...")
    operator = Operator()
    architect = Architect()
    
    # Step 2: Define trip using ROAD NAMES
    print("\n📍 Trip Details:")
    origin_road = "Abd El Hamid Lotfy"
    destination_road = "Al Golf"
    mode = "drive"
    departure_hour = 9
    
    print(f"   From: {origin_road}")
    print(f"   To: {destination_road}")
    print(f"   Mode: {mode}")
    print(f"   Time: {departure_hour}:00")
    
    # Step 3: Start the headless server
    print("\n🚀 Starting AB Street headless server...")
    print("   (This takes ~30 seconds on first start)")
    
    try:
        success = operator.start_server()
        if not success:
            print("❌ Server failed to start")
            return
        print("   ✅ Server started successfully!")
        
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        print("\n💡 Make sure you built the binary:")
        print("   cd /Users/nadaashraf/Desktop/NLP_Project_copy/abstreet_ahmed")
        print("   cargo build --release --bin headless")
        return
    
    # Step 4: Get trip estimate using road names
    print(f"\n🔍 Querying map for trip from '{origin_road}' to '{destination_road}'...")
    
    try:
        result = operator.get_trip_estimate(
            origin_road=origin_road,
            destination_road=destination_road,
            mode=mode
        )
        
        print("\n" + "=" * 70)
        print("✅ SIMULATION RESULTS")
        print("=" * 70)
        print(f"📏 Distance: {result['distance']}")
        print(f"⏱️  Time: {result['time']}")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error getting trip estimate: {e}")
        print("\n💡 This might happen if:")
        print("   - Road names don't exist in the Cairo map")
        print("   - Server isn't running properly")
        print("   - Map data is corrupted")
        operator.stop_server()
        return
    
    # Step 5: Generate TripEndpoint JSON scenario file
    print("\n📄 Generating TripEndpoint JSON scenario file...")
    
    # For now, we'll use Position format (server converts to Building/Border)
    # In production, you'd query the map to get Building IDs
    scenario = architect.generate_scenario(
        start_lat=30.0478,  # Placeholder coords
        start_lon=31.2336,
        end_lat=30.0444,
        end_lon=31.2244,
        departure_hour=departure_hour,
        mode="Drive",
        purpose="Work",
        save_to_file=True,
        origin_name=origin_road,
        destination_name=destination_road
    )
    
    print("   ✅ JSON scenario file created!")
    print(f"   📁 Location: scenarios/{origin_road.lower().replace(' ', '_')}_to_{destination_road.lower().replace(' ', '_')}_*.json")
    
    # Step 6: Show JSON content
    print("\n📋 JSON Scenario Content:")
    print(json.dumps(scenario, indent=2))
    
    # Step 7: Stop server
    print("\n🛑 Stopping server...")
    operator.stop_server()
    print("   ✅ Server stopped")
    
    # Summary
    print("\n" + "=" * 70)
    print("🎉 TEST COMPLETE!")
    print("=" * 70)
    print("\n📊 Summary:")
    print(f"   ✅ Trip from '{origin_road}' to '{destination_road}'")
    print(f"   ✅ Distance: {result['distance']}")
    print(f"   ✅ Time: {result['time']}")
    print(f"   ✅ JSON file generated and saved")
    print("\n" + "=" * 70)

if __name__ == "__main__":
    try:
        test_road_based_simulation()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
