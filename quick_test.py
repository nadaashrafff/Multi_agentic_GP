#!/usr/bin/env python
"""
Quick test of small_shorouk integration without full LangGraph workflow.
This tests the core functionality directly.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.geographer import Geographer
from backend.tools.architect import Architect

print("\n🧪 Quick Test: Small Shorouk Integration")
print("="*60)

# Test Geographer
geo = Geographer(map_profile="small_shorouk")
print(f"✅ Loaded {len(geo.streets)} streets")

# Test resolving Arabic streets
try:
    type1, id1 = geo.get_trip_endpoint_from_street("شارع 23")
    print(f"✅ شارع 23 → {type1} {id1}")
    
    type2, id2 = geo.get_trip_endpoint_from_street("شارع 50")
    print(f"✅ شارع 50 → {type2} {id2}")
    
    # Generate scenario
    arch = Architect()
    trip = arch.generate_trip(
        start_lat=0, start_lon=0,
        end_lat=0, end_lon=0,
        origin_lane_id=id1,
        destination_lane_id=id2,
        departure_hour=8,
        mode="Drive",
        purpose="Work"
    )
    scenario = arch.generate_person([trip])
    
    print(f"✅ Generated scenario with trip from lane {id1} to lane {id2}")
    print(f"\n✅ ALL CORE FUNCTIONALITY WORKING!")
    print("="*60)
    
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
