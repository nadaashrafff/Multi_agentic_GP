"""
Test script for the Operator's get_trip_estimate function.
This script helps debug issues with the A/B Street headless server.
"""

import sys
import json
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.operator import Operator
from backend.utils.config import DEFAULT_MAP_PROFILE, MAP_PROFILES


def test_operator():
    """Test the Operator with step-by-step debugging."""
    
    print("=" * 70)
    print("🧪 Operator Trip Estimate Test")
    print("=" * 70)
    
    # Get map config
    map_config = MAP_PROFILES.get(DEFAULT_MAP_PROFILE, {})
    print(f"\n📍 Map Profile: {DEFAULT_MAP_PROFILE}")
    print(f"   Map Binary: {map_config.get('map_bin', 'N/A')}")
    print(f"   Display Name: {map_config.get('display_name', 'N/A')}")
    
    # Create operator
    print("\n🔧 Creating Operator...")
    op = Operator(map_profile=DEFAULT_MAP_PROFILE)
    
    # Test 1: Check if server is running
    print("\n📡 Test 1: Check server status...")
    is_running = op.is_running()
    print(f"   Server running: {is_running}")
    
    # Test 2: Start server if needed and load correct map
    if not is_running:
        print("\n🚀 Test 2: Starting server...")
        try:
            op.start_server()
            print("   ✅ Server started")
        except Exception as e:
            print(f"   ❌ Failed to start server: {e}")
            return
    
    # Test 3: Load the correct map explicitly
    print("\n🗺️ Test 3: Loading correct map...")
    map_bin_path = map_config.get("map_bin")
    if map_bin_path:
        try:
            result = op.load_blank_map(map_bin_path)
            print(f"   ✅ Map loaded: {result}")
        except Exception as e:
            print(f"   ❌ Failed to load map: {e}")
            return
    
    # Test 4: Get current time (verify server is responsive)
    print("\n⏰ Test 4: Get simulation time...")
    try:
        time = op.get_time()
        print(f"   ✅ Current time: {time}")
    except Exception as e:
        print(f"   ❌ Failed to get time: {e}")
        return
    
    # Test 5: Try trip estimate with known working streets from trip_planner.html
    print("\n🚗 Test 5: Trip estimate with known working streets...")
    test_cases = [
        # From trip_planner.html defaults (these should work)
        ("شارع الاشجار", "Exit for مدينتى 2"),
        # Our test streets
        ("شارع أم كلثوم", "طريق السادات"),
        # Try partial match
        ("أم كلثوم", "السادات"),
    ]
    
    for origin, destination in test_cases:
        print(f"\n   Testing: {origin} → {destination}")
        try:
            result = op.get_trip_estimate(origin, destination, mode="drive")
            print(f"   ✅ Success!")
            print(f"      Distance: {result.get('distance')}")
            print(f"      Time: {result.get('time')}")
            break  # If one works, we're good
        except Exception as e:
            error_msg = str(e)
            if len(error_msg) > 150:
                error_msg = error_msg[:150] + "..."
            print(f"   ❌ Failed: {error_msg}")
    
    print("\n" + "=" * 70)
    print("📋 Test Complete")
    print("=" * 70)


if __name__ == "__main__":
    test_operator()
