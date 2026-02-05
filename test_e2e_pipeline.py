"""
End-to-end verification of the traffic simulation workflow.
Tests Geographer -> Architect -> Operator pipeline.
"""

import sys
import json
import logging
from pathlib import Path

# Setup paths
sys.path.insert(0, str(Path(__file__).parent))

from backend.tools.geographer import Geographer
from backend.tools.architect import Architect
from backend.tools.operator import Operator
from backend.utils.config import DEFAULT_MAP_PROFILE

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VERIFY_E2E")

def verify_e2e():
    print("=" * 80)
    print("🚀 E2E WORKFLOW VERIFICATION: Geographer → Architect → Operator")
    print("=" * 80)
    
    # Input parameters
    origin_name = "شارع أم كلثوم"
    dest_name = "طريق السادات"
    mode = "drive"
    
    try:
        # Step 1: Geographer
        print("\n🗺️ Step 1: Geographer - Resolving lane IDs...")
        geo = Geographer(map_profile=DEFAULT_MAP_PROFILE)
        
        origin_type, origin_lane_id = geo.get_trip_endpoint_from_street(origin_name)
        dest_type, dest_lane_id = geo.get_trip_endpoint_from_street(dest_name)
        
        print(f"   [SUCCESS] {origin_name} -> Lane {origin_lane_id} ({origin_type})")
        print(f"   [SUCCESS] {dest_name} -> Lane {dest_lane_id} ({dest_type})")
        
        # Step 2: Architect
        print("\n🏗️ Step 2: Architect - Generating Scenario JSON...")
        arch = Architect()
        
        scenario_json = arch.generate_scenario_from_streets(
            origin_street=origin_name,
            destination_street=dest_name,
            origin_lane_id=origin_lane_id,
            destination_lane_id=dest_lane_id,
            mode=mode,
            save_to_file=True
        )
        
        filename = scenario_json.get("_metadata", {}).get("filename", "unknown.json")
        print(f"   [SUCCESS] Scenario generated: {filename}")
        
        # Step 3: Operator
        print("\n🚗 Step 3: Operator - Running Simulation & Estimate...")
        op = Operator(map_profile=DEFAULT_MAP_PROFILE)
        
        # Ensure server is stopped and fresh for test
        import subprocess
        subprocess.run(["pkill", "-f", "headless"], capture_output=True)
        
        # Simulate trip
        result = op.simulate_trip(
            scenario_json=scenario_json,
            origin_street=origin_name,
            destination_street=dest_name,
            mode=mode
        )
        
        if result["success"]:
            print("\n" + "*" * 40)
            print("🏁 FINAL VERIFICATION SUCCESS!")
            print(f"   Origin:      {result['origin']}")
            print(f"   Destination: {result['destination']}")
            print(f"   Distance:    {result['distance']}")
            print(f"   Time:        {result['time']}")
            print(f"   Scenario:    {result['scenario_filename']}")
            print("*" * 40)
        else:
            print(f"\n❌ FAILED at Operator: {result.get('error')}")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ E2E VERIFICATION FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    verify_e2e()
