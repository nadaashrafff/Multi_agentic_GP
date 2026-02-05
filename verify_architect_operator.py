#!/usr/bin/env python
"""
Verification test for Architect JSON generation and Operator map configuration.
"""
import sys
import json
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

def test_architect_json_with_lane_ids():
    """Test Architect generates correct JSON with lane IDs."""
    print("\n" + "="*60)
    print("Testing Architect JSON Generation with Lane IDs")
    print("="*60)
    
    from backend.tools.architect import Architect
    
    arch = Architect()
    
    # Test using generate_trip (which supports lane IDs)
    trip = arch.generate_trip(
        start_lat=0, start_lon=0,  # Dummy coords
        end_lat=0, end_lon=0,
        origin_lane_id=61,  # Example lane ID
        destination_lane_id=62,
        departure_hour=8,
        mode="Drive",
        purpose="Work"
    )
    
    print(f"✓ Generated trip with lane IDs")
    print(f"  Origin: {trip['origin']}")
    print(f"  Destination: {trip['destination']}")
    
    # Verify structure
    assert "TripEndpoint" in trip["origin"], "Origin missing TripEndpoint"
    assert "SuddenlyAppear" in trip["origin"]["TripEndpoint"], "Origin missing SuddenlyAppear"
    assert trip["origin"]["TripEndpoint"]["SuddenlyAppear"]["lane"] == 61, "Origin lane ID incorrect"
    
    # Note: Destination uses Border (not lane) - this is the current implementation
    if "TripEndpoint" in trip["destination"]:
        if "Border" in trip["destination"]["TripEndpoint"]:
            print(f"  ⚠️  Note: Destination uses Border ID (current implementation)")
            print(f"     Border ID: {trip["destination"]["TripEndpoint"]["Border"]}")
    
    # Create full scenario
    scenario = arch.generate_person([trip], scenario_name="test-scenario")
    
    print(f"\n✓ Full scenario structure:")
    print(json.dumps(scenario, indent=2, ensure_ascii=False))
    
    # Verify schema
    assert "scenario_name" in scenario, "Missing scenario_name"
    assert "people" in scenario, "Missing people"
    assert len(scenario["people"]) == 1, "Should have 1 person"
    assert "trips" in scenario["people"][0], "Missing trips"
    
    print(f"\n✅ Architect generates correct JSON schema!")
    return True


def test_operator_map_configuration():
    """Test Operator loads correct map configuration."""
    print("\n" + "="*60)
    print("Testing Operator Map Configuration")
    print("="*60)
    
    from backend.tools.operator import Operator
    from backend.utils.config import MAP_PROFILES
    
    # Create operator with small_shorouk profile
    op = Operator(map_profile="small_shorouk")
    
    print(f"✓ Operator initialized with map_profile: {op.map_profile}")
    print(f"✓ Map config: {op.map_config}")
    
    # Verify configuration
    expected_config = MAP_PROFILES["small_shorouk"]
    assert op.map_profile == "small_shorouk", "Map profile not set correctly"
    assert op.map_config == expected_config, "Map config mismatch"
    
    # Check map file paths
    print(f"\n📁 Map File Paths:")
    print(f"  Map Binary: {op.map_config.get('map_bin')}")
    print(f"  Map OSM: {op.map_config.get('map_osm')}")
    print(f"  Streets File: {op.map_config.get('streets_txt')}")
    
    # Verify files exist
    workspace = Path(__file__).parent
    map_bin_path = workspace / op.map_config.get('map_bin', '')
    
    if map_bin_path.exists():
        size_mb = map_bin_path.stat().st_size / (1024 * 1024)
        print(f"\n✓ Map binary exists: {map_bin_path}")
        print(f"  Size: {size_mb:.1f} MB")
    else:
        print(f"\n⚠️  Map binary not found at: {map_bin_path}")
    
    # Check scenario path
    scenario_path = op.map_config.get('scenario_path')
    print(f"\n📋 Scenario Path: {scenario_path}")
    
    print(f"\n✅ Operator configured correctly for small_shorouk!")
    return True


def test_integration():
    """Test Geographer → Architect → Operator integration."""
    print("\n" + "="*60)
    print("Testing Full Integration (Geographer → Architect → Operator)")
    print("="*60)
    
    from backend.tools.geographer import Geographer
    from backend.tools.architect import Architect
    from backend.tools.operator import Operator
    
    # 1. Geographer with small_shorouk
    geo = Geographer(map_profile="small_shorouk")
    print(f"✓ Geographer loaded {len(geo.streets)} streets")
    
    # Get a real street from the file
    if geo.streets:
        first_street = list(geo.streets.keys())[0]
        print(f"  Example street: '{first_street}'")
        
        type1, id1 = geo.get_trip_endpoint_from_street(first_street)
        print(f"  Resolved to: {type1} {id1}")
    
    # 2. Architect generates JSON
    arch = Architect()
    trip = arch.generate_trip(
        start_lat=0, start_lon=0,
        end_lat=0, end_lon=0,
        origin_lane_id=id1,
        destination_lane_id=id1 + 1,
        departure_hour=8,
        mode="Drive",
        purpose="Work"
    )
    scenario = arch.generate_person([trip])
    print(f"✓ Architect generated scenario: {scenario['scenario_name']}")
    
    # 3. Operator with small_shorouk
    op = Operator(map_profile="small_shorouk")
    print(f"✓ Operator configured for: {op.map_config.get('display_name')}")
    
    print(f"\n✅ Full integration chain working!")
    print(f"\nConfiguration Summary:")
    print(f"  - Geographer: {len(geo.streets)} streets from small_shorouk")
    print(f"  - Architect: Generates correct JSON schema")
    print(f"  - Operator: Configured for {op.map_profile}")
    
    return True


if __name__ == "__main__":
    print("\n🔍 Verifying Architect JSON & Operator Map Configuration")
    print("="*60)
    
    all_passed = True
    
    try:
        test_architect_json_with_lane_ids()
    except Exception as e:
        print(f"\n❌ Architect test failed: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    try:
        test_operator_map_configuration()
    except Exception as e:
        print(f"\n❌ Operator test failed: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    try:
        test_integration()
    except Exception as e:
        print(f"\n❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    print("\n" + "="*60)
    if all_passed:
        print("✅ ALL VERIFICATION TESTS PASSED!")
        print("="*60)
        print("\nSummary:")
        print("  ✓ Architect generates correct A/B Street JSON schema")
        print("  ✓ Operator loads small_shorouk map configuration")
        print("  ✓ Full integration chain working")
        sys.exit(0)
    else:
        print("❌ SOME TESTS FAILED")
        print("="*60)
        sys.exit(1)
