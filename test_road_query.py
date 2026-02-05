"""
Query road names from the A/B Street headless server.
This helps debug mismatches between our street lists and the actual map data.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.operator import Operator
from backend.utils.config import DEFAULT_MAP_PROFILE, MAP_PROFILES


def query_roads():
    """Query the server for available endpoints and road names."""
    
    print("=" * 70)
    print("🗺️ A/B Street Road Query Test")
    print("=" * 70)
    
    # Create operator
    op = Operator(map_profile=DEFAULT_MAP_PROFILE)
    
    # Check if server is running
    if not op.is_running():
        print("\n🚀 Starting server...")
        op.start_server(wait_seconds=30)
    
    print(f"\n📡 Server is running at {op.base_url}")
    print(f"⏰ Current time: {op.get_time()}")
    
    # Test with known working street names from trip_planner.html
    print("\n" + "=" * 70)
    print("🧪 Testing with trip_planner.html defaults")
    print("=" * 70)
    
    # These are the default values from trip_planner.html
    origin = "شارع الاشجار"
    destination = "Exit for مدينتى 2"
    
    print(f"\nOrigin: {origin}")
    print(f"Destination: {destination}")
    
    try:
        import requests
        url = f"{op.base_url}/map/get-trip-estimate"
        params = {"x": origin, "y": destination, "mode": "drive"}
        
        response = requests.get(url, params=params, timeout=120)
        print(f"\nResponse status: {response.status_code}")
        print(f"Response body: {response.text[:500] if len(response.text) > 500 else response.text}")
        
        if response.status_code == 200:
            print("\n✅ SUCCESS with trip_planner defaults!")
        else:
            print("\n❌ FAILED with trip_planner defaults")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    # Now test with our experimental streets
    print("\n" + "=" * 70)
    print("🧪 Testing with our Arabic street names")
    print("=" * 70)
    
    test_streets = [
        ("شارع أم كلثوم", "طريق السادات"),
        ("أم كلثوم", "السادات"),  # Try without "شارع"
        ("شارع الامل", "شارع الكوثر"),  # From older working examples
    ]
    
    for origin, destination in test_streets:
        print(f"\n🧪 Testing: {origin} → {destination}")
        try:
            import requests
            url = f"{op.base_url}/map/get-trip-estimate"
            params = {"x": origin, "y": destination, "mode": "drive"}
            
            response = requests.get(url, params=params, timeout=120)
            
            if response.status_code == 200:
                print(f"   ✅ SUCCESS: {response.text}")
                break
            else:
                # Extract error message
                error_text = response.text
                if "not found" in error_text.lower():
                    print(f"   ❌ Street not found in map")
                else:
                    print(f"   ❌ Failed: {error_text[:150]}")
        except Exception as e:
            print(f"   ❌ Error: {e}")


if __name__ == "__main__":
    query_roads()
