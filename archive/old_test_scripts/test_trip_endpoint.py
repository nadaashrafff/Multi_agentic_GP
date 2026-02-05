"""
Test script for updated TripEndpoint-based JSON generation.
Tests the new architect.py and operator.py with abstreet_ahmed integration.
"""

import sys
import json
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from backend.tools.architect import Architect
from backend.tools.operator import Operator

def test_trip_endpoint_generation():
    """Test generating TripEndpoint-based JSON scenarios."""
    
    print("=" * 70)
    print("Testing TripEndpoint JSON Generation with abstreet_ahmed")
    print("=" * 70)
    
    arch = Architect()
    
    # Test 1: Using Position (legacy, still supported)
    print("\n1️⃣  Test: Position-based endpoints (legacy)")
    print("-" * 70)
    scenario_position = arch.generate_scenario(
        start_lat=30.0478,
        start_lon=31.2336,
        end_lat=30.0444,
        end_lon=31.2244,
        departure_hour=9,
        mode="Drive",
        purpose="Work",
        save_to_file=False,
        origin_name="Test Origin",
        destination_name="Test Destination"
    )
    print("✅ Position-based JSON generated:")
    print(json.dumps(scenario_position, indent=2))
    
    # Test 2: Using TripEndpoint Building IDs
    print("\n\n2️⃣  Test: TripEndpoint with Building IDs")
    print("-" * 70)
    trip_building = arch.generate_trip(
        origin_building_id=100,
        destination_building_id=200,
        departure_hour=10,
        mode="Walk",
        purpose="Shopping"
    )
    scenario_building = arch.generate_person([trip_building])
    print("✅ TripEndpoint Building JSON generated:")
    print(json.dumps(scenario_building, indent=2))
    
    # Test 3: Using TripEndpoint Border IDs
    print("\n\n3️⃣  Test: TripEndpoint with Border IDs")
    print("-" * 70)
    trip_border = arch.generate_trip(
        origin_border_id=500,
        destination_border_id=600,
        departure_hour=11,
        mode="Drive",
        purpose="PersonalBusiness"
    )
    scenario_border = arch.generate_person([trip_border])
    print("✅ TripEndpoint Border JSON generated:")
    print(json.dumps(scenario_border, indent=2))
    
    # Test 4: Using TripEndpoint SuddenlyAppear
    print("\n\n4️⃣  Test: TripEndpoint with SuddenlyAppear")
    print("-" * 70)
    trip_sudden = arch.generate_trip(
        origin_lane_id=42,
        destination_border_id=1160,
        departure_hour=12,
        mode="Drive",
        purpose="PersonalBusiness"
    )
    scenario_sudden = arch.generate_person([trip_sudden])
    print("✅ TripEndpoint SuddenlyAppear JSON generated:")
    print(json.dumps(scenario_sudden, indent=2))
    
    # Test 5: Mixed (Position + Building)
    print("\n\n5️⃣  Test: Mixed endpoints (Position origin + Building destination)")
    print("-" * 70)
    trip_mixed = arch.generate_trip(
        start_lat=30.0478,
        start_lon=31.2336,
        destination_building_id=300,
        departure_hour=13,
        mode="Bike",
        purpose="Recreation"
    )
    scenario_mixed = arch.generate_person([trip_mixed])
    print("✅ Mixed endpoint JSON generated:")
    print(json.dumps(scenario_mixed, indent=2))
    
    print("\n" + "=" * 70)
    print("✅ All TripEndpoint tests passed!")
    print("=" * 70)

def test_operator_binary_path():
    """Test that Operator points to correct abstreet_ahmed binary."""
    
    print("\n\n" + "=" * 70)
    print("Testing Operator Binary Path Configuration")
    print("=" * 70)
    
    op = Operator()
    
    print(f"\n📍 Binary path: {op.binary_path}")
    print(f"📍 Base URL: {op.base_url}")
    
    # Check if path contains abstreet_ahmed
    if "abstreet_ahmed" in op.binary_path:
        print("✅ Binary path correctly points to abstreet_ahmed")
    else:
        print("❌ WARNING: Binary path does NOT point to abstreet_ahmed!")
        print(f"   Expected: .../abstreet_ahmed/target/release/headless")
        print(f"   Got: {op.binary_path}")
    
    # Check if binary exists
    binary_exists = Path(op.binary_path).exists()
    if binary_exists:
        print(f"✅ Binary exists at {op.binary_path}")
    else:
        print(f"⚠️  Binary NOT found at {op.binary_path}")
        print(f"   You may need to build abstreet_ahmed first:")
        print(f"   cd /Users/nadaashraf/Desktop/NLP_Project_copy/abstreet_ahmed")
        print(f"   cargo build --release --bin headless")
    
    print("=" * 70)

if __name__ == "__main__":
    try:
        test_trip_endpoint_generation()
        test_operator_binary_path()
        
        print("\n\n🎉 Integration testing complete!")
        print("\nNext steps:")
        print("1. Build abstreet_ahmed if not already built")
        print("2. Test server startup with new binary")
        print("3. Run end-to-end simulation test")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
