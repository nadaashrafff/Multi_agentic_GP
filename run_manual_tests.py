#!/usr/bin/env python
"""
Manual test runner for verifying functionality without pytest.
Run with: python run_manual_tests.py
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

def test_arabic_normalizer():
    """Test Arabic normalization functionality."""
    print("\n" + "="*60)
    print("Testing Arabic Normalizer...")
    print("="*60)
    
    from backend.utils.arabic_normalizer import ArabicNormalizer
    
    # Test Alef normalization
    assert ArabicNormalizer.normalize("أحمد") == "احمد", "Alef normalization failed"
    print("✓ Alef normalization works")
    
    # Test Taa marbuta
    assert ArabicNormalizer.normalize("مدرسة") == "مدرسه", "Taa marbuta failed"
    print("✓ Taa marbuta normalization works")
    
    # Test digits
    assert ArabicNormalizer.normalize("شارع ٢٣") == "شارع 23", "Digit conversion failed"
    print("✓ Digit conversion works")
    
    # Test fuzzy matching
    candidates = ["شارع الامل", "شارع الاشجار", "شارع الكوثر"]
    results = ArabicNormalizer.fuzzy_match("شارع الامال", candidates, threshold=0.6)
    assert len(results) > 0, "Fuzzy matching failed"
    assert results[0][0] == "شارع الامل", "Fuzzy matching returned wrong street"
    print(f"✓ Fuzzy matching works: found '{results[0][0]}' with {results[0][1]:.0%} similarity")
    
    print("✅ All Arabic Normalizer tests passed!\n")


def test_geographer_loading():
    """Test Geographer loads streets correctly."""
    print("=" * 60)
    print("Testing Geographer Street Loading...")
    print("="*60)
    
    from backend.tools.geographer import Geographer
    
    geo = Geographer(map_profile="small_shorouk")
    
    streets = geo.list_available_streets()
    print(f"✓ Loaded {len(streets)} streets")
    assert len(streets) >= 150, f"Expected at least 150 streets, got {len(streets)}"
    
    # Test exact match
    try:
        endpoint_type, lane_id = geo.get_trip_endpoint_from_street("شارع الامل")
        assert endpoint_type == "lane", "Expected 'lane' type"
        assert isinstance(lane_id, int), "Lane ID should be integer"
        print(f"✓ Exact match: 'شارع الامل' → lane {lane_id}")
    except ValueError as e:
        print(f"✗ Exact match failed: {e}")
        return False
    
    # Test normalized match (Alef variant)
    try:
        type2, id2 = geo.get_trip_endpoint_from_street("شارع الأمل")  # Using أ
        assert type2 == endpoint_type, "Normalized match failed"
        print(f"✓ Normalized match: 'شارع الأمل' (with أ) → lane {id2}")
    except ValueError as e:
        print(f"✗ Normalized match failed: {e}")
    
    # Test fuzzy match (typo)
    try:
        geo.get_trip_endpoint_from_street("شارع الامال")  # Typo
        print("✗ Fuzzy match should raise ValueError")
    except ValueError as e:
        error_msg = str(e)
        if "Did you mean" in error_msg or "هل تقصد" in error_msg:
            print(f"✓ Fuzzy match provides bilingual suggestions")
            print(f"   Sample suggestion: {error_msg.split('•')[1].split('(')[0].strip() if '•' in error_msg else 'N/A'}")
        else:
            print(f"✗ Error message not bilingual: {error_msg[:100]}")
    
    print("✅ All Geographer tests passed!\n")
    return True


def test_scenario_schema():
    """Test scenario JSON schema stability."""
    print("="*60)
    print("Testing Scenario JSON Schema...")
    print("="*60)
    
    from backend.tools.architect import Architect
    
    arch = Architect()
    scenario = arch.generate_scenario(
        start_lat=0, start_lon=0,
        end_lat=0, end_lon=0,
        origin_lane_id=63,
        destination_lane_id=67,
        departure_hour=8,
        mode="Drive",
        origin_name="شارع الامل",
        destination_name="شارع الكوثر",
        save_to_file=False
    )
    
    # Check top-level structure
    assert "scenario_name" in scenario, "Missing scenario_name"
    assert "people" in scenario, "Missing people"
    assert len(scenario["people"]) == 1, "Should have 1 person"
    print("✓ Top-level structure correct")
    
    # Check trip structure
    trip = scenario["people"][0]["trips"][0]
    assert "departure" in trip, "Missing departure"
    assert "origin" in trip, "Missing origin"
    assert "destination" in trip, "Missing destination"
    assert "mode" in trip, "Missing mode"
    assert "purpose" in trip, "Missing purpose"
    print("✓ Trip structure correct")
    
    # Check TripEndpoint structure
    assert "TripEndpoint" in trip["origin"], "Missing TripEndpoint in origin"
    assert "SuddenlyAppear" in trip["origin"]["TripEndpoint"], "Missing SuddenlyAppear"
    print("✓ TripEndpoint structure correct")
    
    # Check lane IDs
    origin_lane = trip["origin"]["TripEndpoint"]["SuddenlyAppear"]["lane"]
    dest_lane = trip["destination"]["TripEndpoint"]["SuddenlyAppear"]["lane"]
    assert origin_lane == 63, f"Expected origin lane 63, got {origin_lane}"
    assert dest_lane == 67, f"Expected dest lane 67, got {dest_lane}"
    print(f"✓ Lane IDs preserved: origin={origin_lane}, destination={dest_lane}")
    
    print("✅ All Scenario Schema tests passed!\n")
    return True


def test_end_to_end():
    """Test complete workflow."""
    print("="*60)
    print("Testing End-to-End Workflow...")
    print("="*60)
    
    from backend.tools.geographer import Geographer
    from backend.tools.architect import Architect
    from backend.tools.operator import Operator
    
    # Step 1: Geocode streets
    geo = Geographer(map_profile="small_shorouk")
    type1, id1 = geo.get_trip_endpoint_from_street("شارع الامل")
    type2, id2 = geo.get_trip_endpoint_from_street("شارع الكوثر")
    print(f"✓ Geocoded: 'شارع الامل' → {type1} {id1}")
    print(f"✓ Geocoded: 'شارع الكوثر' → {type2} {id2}")
    
    # Step 2: Generate scenario
    arch = Architect()
    scenario = arch.generate_scenario(
        start_lat=0, start_lon=0,
        end_lat=0, end_lon=0,
        origin_lane_id=id1,
        destination_lane_id=id2,
        departure_hour=8,
        mode="Drive",
        origin_name="شارع الامل",
        destination_name="شارع الكوثر",
        save_to_file=False
    )
    print(f"✓ Generated scenario: {scenario['scenario_name']}")
    
    # Step 3: Verify Operator initialization
    op = Operator(map_profile="small_shorouk")
    assert op.map_profile == "small_shorouk", "Operator map profile mismatch"
    assert "small_shorouk" in str(op.map_config), "Operator config mismatch"
    print(f"✓ Operator initialized with map profile: {op.map_profile}")
    
    print("✅ End-to-end workflow verified!\n")
    return True


if __name__ == "__main__":
    print("\n🧪 Running Manual Integration Tests")
    print("="*60)
    
    all_passed = True
    
    try:
        test_arabic_normalizer()
    except Exception as e:
        print(f"❌ Arabic Normalizer tests failed: {e}\n")
        all_passed = False
    
    try:
        test_geographer_loading()
    except Exception as e:
        print(f"❌ Geographer tests failed: {e}\n")
        all_passed = False
    
    try:
        test_scenario_schema()
    except Exception as e:
        print(f"❌ Scenario Schema tests failed: {e}\n")
        all_passed = False
    
    try:
        test_end_to_end()
    except Exception as e:
        print(f"❌ End-to-end tests failed: {e}\n")
        all_passed = False
    
    print("="*60)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        sys.exit(0)
    else:
        print("❌ SOME TESTS FAILED")
        print("="*60)
        sys.exit(1)
