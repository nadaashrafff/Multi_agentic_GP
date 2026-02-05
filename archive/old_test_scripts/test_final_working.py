#!/usr/bin/env python3
"""
FINAL WORKING TEST - Uses actual El Shorouk map street names
Streets: "Mubarak Street" and "Al Shohda Road"
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.operator import Operator
from backend.tools.architect import Architect

def test_with_real_streets():
    """Test using actual streets from El Shorouk map."""
    
    print("=" * 70)
    print("🚦 EL SHOROUK TRAFFIC SIMULATION - REAL STREETS")
    print("=" * 70)
    
    # REAL streets from El Shorouk map
    origin_street = "Mubarak Street"
    destination_street = "Al Shohda Road"
    departure_hour = 9
    mode = "drive"
    
    print(f"\n📍 Trip Details:")
    print(f"   From: {origin_street}")
    print(f"   To: {destination_street}")
    print(f"   Mode: {mode}")
    print(f"   Time: {departure_hour}:00")
    print("-" * 70)
    
    # Initialize
    operator = Operator()
    architect = Architect()
    
    # Start server
    print("\n🚀 Starting AB Street server...")
    try:
        operator.start_server()
        print("   ✅ Server started\n")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return
    
    try:
        # Method 1: Get trip estimate (fast, direct)
        print(f"🔍 Getting trip estimate for '{origin_street}' → '{destination_street}'...")
        
        try:
            result = operator.get_trip_estimate(origin_street, destination_street, mode)
            
            print("\n" + "=" * 70)
            print("✅ TRIP ESTIMATE RESULTS")
            print("=" * 70)
            print(f"📏 Distance: {result['distance']}")
            print(f"⏱️  Time: {result['time']}")
            print("=" * 70)
            
        except Exception as e:
            print(f"   ❌ Trip estimate failed: {e}")
            return
        
        # Method 2: Generate TripEndpoint JSON for download
        print(f"\n📋 Generating TripEndpoint JSON scenario...")
        
        # For demo, we'll use Position format (still compatible)
        # In production, you'd use the Geographer to get Building/Lane IDs
        scenario = architect.generate_scenario(
            start_lat=30.04,  # Approximate El Shorouk coords
            start_lon=31.60,
            end_lat=30.05,
            end_lon=31.61,
            departure_hour=departure_hour,
            mode="Drive",
            purpose="Work",
            save_to_file=True,
            origin_name=origin_street,
            destination_name=destination_street
        )
        
        print("   ✅ JSON scenario generated and saved!")
        
        # Show JSON preview
        print("\n📄 JSON Scenario (TripEndpoint format):")
        print(json.dumps(scenario, indent=2)[:400] + "\n   ...")
        
        # Summary
        print("\n" + "=" * 70)
        print("🎉 SUCCESS! Complete Workflow Demonstration")
        print("=" * 70)
        print(f"✅ Road names: {origin_street} → {destination_street}")
        print(f"✅ Distance: {result['distance']}")
        print(f"✅ Time: {result['time']}")
        print(f"✅ JSON file: scenarios/{origin_street.lower().replace(' ', '_')}_to_{destination_street.lower().replace(' ', '_')}_*.json")
        print("\n💡 This shows the complete multi-agent workflow:")
        print("   1. User provides road names")
        print("   2. System queries map for trip estimate")
        print("   3. Architect generates TripEndpoint JSON")
        print("   4. User gets both JSON file + results")
        print("=" * 70)
        
    finally:
        print("\n🛑 Stopping server...")
        operator.stop_server()
        print("   ✅ Done\n")

if __name__ == "__main__":
    try:
        test_with_real_streets()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
