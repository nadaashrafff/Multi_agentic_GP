#!/usr/bin/env python3
"""
Query the AB Street map to find available road names.
This helps us identify what streets are actually in the El Shorouk map.
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.operator import Operator

def query_map_roads():
    """Query the map for available roads/streets."""
    
    print("=" * 70)
    print("🗺️  Querying El Shorouk Map for Available Roads")
    print("=" * 70)
    
    operator = Operator()
    
    # Start server
    print("\n🚀 Starting server...")
    try:
        operator.start_server()
        print("   ✅ Server started\n")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return
    
    try:
        # Try to get map info
        print("📋 Attempting to query map structure...")
        
        # Method 1: Try getting agent positions (will be empty but shows map is loaded)
        try:
            positions = operator.get_agent_positions()
            print(f"   ✅ Map loaded successfully")
            print(f"   📊 Current agents: {len(positions.get('agents', []))}")
        except Exception as e:
            print(f"   ⚠️  Could not get positions: {e}")
        
        # Method 2: Try trip estimate with test roads
        print("\n🔍 Testing sample road names...")
        
        test_roads = [
            ("شارع 90", "شارع 91"),  # Arabic: Street 90 to Street 91
            ("Street 90", "Street 91"),  # English
            ("90th Street", "91st Street"),  # Alternative English
            ("Road 90", "Road 91"),
            ("El Shorouk", "New Cairo"),  # Area names
        ]
        
        for origin, dest in test_roads:
            try:
                print(f"\n   Testing: '{origin}' → '{dest}'")
                result = operator.get_trip_estimate(origin, dest, "drive")
                print(f"      ✅ FOUND! Distance: {result['distance']}, Time: {result['time']}")
                print(f"      🎯 USE THESE ROADS: '{origin}' and '{dest}'")
                break
            except Exception as e:
                error_msg = str(e)
                if "not found" in error_msg.lower():
                    print(f"      ❌ Not found in map")
                else:
                    print(f"      ❌ Error: {error_msg[:100]}")
        
        print("\n" + "=" * 70)
        print("💡 RECOMMENDATION:")
        print("=" * 70)
        print("The El Shorouk map might use:")
        print("  • Arabic street names (شارع)")
        print("  • Numeric streets (90, 91, etc.)")
        print("  • Or specific El Shorouk landmarks")
        print("\nTo find exact names:")
        print("  1. Check the original OSM data file")
        print("  2. Or use abstreet GUI to explore the map")
        print("=" * 70)
        
    finally:
        print("\n🛑 Stopping server...")
        operator.stop_server()
        print("   ✅ Done\n")

if __name__ == "__main__":
    try:
        query_map_roads()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
