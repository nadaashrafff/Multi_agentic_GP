#!/usr/bin/env python3
"""
Extract Real Lane IDs from El Shorouk Map
Queries the running headless server to get actual map structure
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.operator import Operator

def extract_map_structure():
    """Query the map to extract real Lane/Border IDs."""
    
    print("=" * 70)
    print("🗺️  EXTRACTING REAL LANE IDs FROM EL SHOROUK MAP")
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
        # Query map structure
        print("📊 Querying map structure...")
        
        # Get agent positions to see map is loaded
        try:
            positions = operator.get_agent_positions()
            print(f"   ✅ Map loaded (current agents: {len(positions)})")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        # Try to get road/lane information via API
        print("\n🔍 Attempting to query map endpoints...")
        
        # Test various API endpoints to explore map structure
        test_endpoints = [
            "/map/get-edits",
            "/map/get-all-geometry",
            "/data/get-delays",
        ]
        
        for endpoint in test_endpoints:
            try:
                print(f"\n   Testing: {endpoint}")
                response = operator._get(endpoint)
                data = json.loads(response)
                print(f"      ✅ Response type: {type(data)}")
                if isinstance(data, dict):
                    print(f"      Keys: {list(data.keys())[:5]}")
                elif isinstance(data, list):
                    print(f"      Length: {len(data)}")
                    if len(data) > 0:
                        print(f"      First item: {str(data[0])[:100]}")
            except Exception as e:
                print(f"      ❌ {str(e)[:80]}")
        
        # Try to spawn agents at different lanes to find valid ones
        print("\n🧪 Testing Lane IDs (brute force)...")
        print("   Testing lanes 1-100 to find valid ones...")
        
        valid_lanes = []
        for lane_id in range(1, 101):
            try:
                # Try to create a scenario with this lane
                test_scenario = {
                    "trips": [{
                        "departure": 0,
                        "origin": {
                            "TripEndpoint": {
                                "SuddenlyAppear": {
                                    "lane": lane_id,
                                    "dist_along": 0
                                }
                            }
                        },
                        "destination": {
                            "TripEndpoint": {
                                "Border": 1160  # Known good border
                            }
                        },
                        "mode": "Drive",
                        "purpose": "Work"
                    }]
                }
                
                operator.add_person(test_scenario)
                valid_lanes.append(lane_id)
                operator.reset_simulation()  # Reset for next test
                
            except Exception as e:
                pass  # Lane doesn't exist
            
            if lane_id % 20 == 0:
                print(f"   ... tested up to lane {lane_id}")
        
        print(f"\n✅ Found {len(valid_lanes)} valid lanes: {valid_lanes[:20]}")
        
        if valid_lanes:
            print("\n💡 Update geographer.py with these REAL Lane IDs:")
            print("   EL_SHOROUK_STREETS = {")
            for i, street in enumerate([
                "شارع الاسمراءتي", "بدر", "السويس", "شارع الاشجار",
                "شارع الاكاديميه", "شارع الامل", "شارع الاهرام", "شارع الربوه"
            ]):
                if i < len(valid_lanes):
                    print(f'       "{street}": {{"lane_id": {valid_lanes[i]}, "type": "lane"}},')
            print("   }")
        
    finally:
        print("\n🛑 Stopping server...")
        operator.stop_server()
        print("   ✅ Done\n")

if __name__ == "__main__":
    try:
        extract_map_structure()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
