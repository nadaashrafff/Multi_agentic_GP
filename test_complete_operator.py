"""
Complete test of the Operator with map loading fix.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.operator import Operator
from backend.utils.config import DEFAULT_MAP_PROFILE


def test_complete():
    """Test the complete operator workflow."""
    
    print("=" * 70)
    print("🧪 Complete Operator Test with Map Loading Fix")
    print("=" * 70)
    
    # Create operator
    print("\n🔧 Creating Operator...")
    op = Operator(map_profile=DEFAULT_MAP_PROFILE)
    
    # Kill any existing server first
    import subprocess
    subprocess.run(["pkill", "-f", "headless"], capture_output=True)
    op.process = None  # Reset process state
    
    # Explicitly start server (this now loads the correct map)
    print("\n🚀 Starting server (this will load correct map)...")
    op.start_server(wait_seconds=35)
    
    # Test trip estimates
    print("\n" + "=" * 70)
    print("🧪 Testing trip estimates")
    print("=" * 70)
    
    test_cases = [
        ("شارع الاشجار", "شارع الحريه"),  # Both in OSM
        ("شارع أم كلثوم", "طريق السادات"),  # Our target streets
        ("شارع الامل", "شارع الكوثر"),  # Known to work before
    ]
    
    for origin, destination in test_cases:
        print(f"\n🧪 Testing: {origin} → {destination}")
        try:
            result = op.get_trip_estimate(origin, destination, mode="drive")
            print(f"   ✅ SUCCESS!")
            print(f"      Distance: {result.get('distance')}")
            print(f"      Time: {result.get('time')}")
        except Exception as e:
            error_msg = str(e)
            if len(error_msg) > 150:
                error_msg = error_msg[:150] + "..."
            print(f"   ❌ Failed: {error_msg}")
    
    print("\n" + "=" * 70)
    print("🛑 Stopping server...")
    op.stop_server()
    print("✅ Test complete")
    print("=" * 70)


if __name__ == "__main__":
    test_complete()
