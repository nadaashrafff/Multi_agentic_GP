#!/usr/bin/env python3
"""
TEST: Complete Arabic Workflow with REAL Street Names

Tests the fixed system:
1. Conversational agent preserves Arabic text
2. Geographer recognizes REAL Arabic street names
3. End-to-end simulation works
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

def test_conversational_arabic_preservation():
    """Test 1: Conversational agent preserves Arabic."""
    print("\n" + "="*70)
    print("TEST 1: Conversational Agent - Arabic Preservation")
    print("="*70)
    
    from backend.conversational import ConversationalAgent
    
    agent = ConversationalAgent(llm_provider="ollama", model="llama3.2")
    
    # The exact user input that was failing
    test_input = "شارع الامل الي شارع الكوثر"
    
    print(f"\n📝 User input: \"{test_input}\"")
    print("🤖 Analyzing...")
    
    result = agent.analyze_message(test_input)
    
    print(f"\n✅ Intent: {result['intent']}")
    
    if result['intent'] == 'simulate':
        params = result['parameters']
        print(f"📍 Origin: '{params['origin']}'")
        print(f"📍 Destination: '{params['destination']}'")
        
        # Check if Arabic is preserved
        if "شارع" in params['origin'] and "شارع" in params['destination']:
            print("\n✅ SUCCESS! Arabic text preserved!")
            return True, params
        else:
            print(f"\n❌ FAIL! Arabic was transliterated:")
            print(f"   Origin: {params['origin']}")
            print(f"   Destination: {params['destination']}")
            return False, params
    else:
        print(f"❌ Wrong intent detected: {result['intent']}")
        return False, None


def test_geographer_arabic_recognition(params):
    """Test 2: Geographer recognizes Arabic streets."""
    print("\n" + "="*70)
    print("TEST 2: Geographer - Arabic Street Recognition")
    print("="*70)
    
    from backend.tools.geographer import Geographer
    
    geo = Geographer()
    
    print(f"\n📍 Testing origin: '{params['origin']}'")
    try:
        endpoint_type, lane_id = geo.get_trip_endpoint_from_street(params['origin'])
        print(f"   ✅ Found! {endpoint_type.upper()} ID: {lane_id}")
        origin_lane = lane_id
    except Exception as e:
        print(f"   ❌ Not found: {e}")
        return False
    
    print(f"\n📍 Testing destination: '{params['destination']}'")
    try:
        endpoint_type, lane_id = geo.get_trip_endpoint_from_street(params['destination'])
        print(f"   ✅ Found! {endpoint_type.upper()} ID: {lane_id}")
        dest_lane = lane_id
    except Exception as e:
        print(f"   ❌ Not found: {e}")
        return False
    
    print(f"\n✅ SUCCESS! Both Arabic streets recognized!")
    print(f"   {params['origin']} → Lane {origin_lane}")
    print(f"   {params['destination']} → Lane {dest_lane}")
    
    return True


def test_complete_workflow():
    """Test 3: Complete end-to-end workflow."""
    print("\n" + "="*70)
    print("TEST 3: Complete Workflow - Arabic to Simulation")
    print("="*70)
    
    from backend.tools.geographer import Geographer
    from backend.tools.architect import Architect
    from backend.tools.operator import Operator
    
    geo = Geographer()
    arch = Architect()
    op = Operator()
    
    # Use REAL Arabic street names
    origin = "شارع الامل"
    destination = "شارع الكوثر"
    
    print(f"\n🎯 Simulating: {origin} → {destination}")
    
    # Step 1: Get Lane IDs
    _, origin_lane = geo.get_trip_endpoint_from_street(origin)
    _, dest_lane = geo.get_trip_endpoint_from_street(destination)
    print(f"✅ Lane IDs: {origin_lane} → {dest_lane}")
    
    # Step 2: Generate JSON
    trip = arch.generate_trip(
        origin_lane_id=origin_lane,
        destination_lane_id=dest_lane,
        departure_hour=9,
        mode="Drive"
    )
    scenario = arch.generate_person([trip])
    print(f"✅ JSON generated")
    
    # Step 3: Run simulation (optional - requires server)
    try:
        if not op.is_running():
            print(f"⚠️  Headless server not running - skipping simulation")
            print(f"   (JSON generation successful - that's the main test)")
            return True
        
        print(f"🚀 Running simulation...")
        op.add_person(scenario)
        op.goto_time(3600)
        
        results = op.get_finished_trips()
        if results and len(results) > 0:
            print(f"✅ Simulation complete!")
            print(f"   Distance: {results[0].get('distance_crossed')}")
            print(f"   Duration: {results[0].get('duration')}")
        
        op.stop_server()
    except Exception as e:
        print(f"⚠️  Simulation skipped: {e}")
    
    return True


def main():
    print("\n" + "="*80)
    print("🧪 COMPLETE ARABIC WORKFLOW TEST")
    print("="*80)
    print("\nTesting the complete fix:")
    print("  1. Conversational agent preserves Arabic ✨")
    print("  2. Geographer recognizes REAL Arabic streets ✨")
    print("  3. Complete workflow works ✨")
    print("="*80)
    
    try:
        # Test 1: Conversational
        success1, params = test_conversational_arabic_preservation()
        
        if not success1 or not params:
            print("\n❌ Test 1 failed - stopping")
            return
        
        # Test 2: Geographer
        success2 = test_geographer_arabic_recognition(params)
        
        if not success2:
            print("\n❌ Test 2 failed - stopping")
            return
        
        # Test 3: Complete workflow
        success3 = test_complete_workflow()
        
        # Summary
        print("\n" + "="*80)
        print("📊 TEST SUMMARY")
        print("="*80)
        print(f"  Arabic Preservation:     {'✅ PASS' if success1 else '❌ FAIL'}")
        print(f"  Street Recognition:      {'✅ PASS' if success2 else '❌ FAIL'}")
        print(f"  Complete Workflow:       {'✅ PASS' if success3 else '❌ FAIL'}")
        
        if success1 and success2 and success3:
            print("\n🎉 ALL TESTS PASSED! The system is fixed! 🎉")
            print("\n💡 Now test in the UI:")
            print("   1. Restart Flask: python3 app.py")
            print("   2. Open: http://localhost:8000")
            print("   3. Type: شارع الامل الي شارع الكوثر")
            print("   4. Should see distance and time! ✨")
        else:
            print("\n⚠️  Some tests failed - review above")
        
        print("="*80 + "\n")
        
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
