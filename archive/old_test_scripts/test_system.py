#!/usr/bin/env python3
"""
Quick test to verify the system works without running a long simulation.
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from backend.tools.geographer import Geographer
from backend.tools.architect import Architect
from backend.tools.operator import Operator

def main():
    print("🧪 Testing Cairo Traffic Simulation Components\n")
    
    # Test 1: Geocoding
    print("1️⃣  Testing Geocoder...")
    geo = Geographer()
    lat, lon = geo.get_lat_lon("The Ritz-Carlton Cairo")
    print(f"   ✅ Geocoded: ({lat}, {lon})\n")
    
    # Test 2: Scenario Building
    print("2️⃣  Testing Scenario Builder...")
    arch = Architect()
    scenario = arch.generate_scenario(
        start_lat=30.045856,
        start_lon=31.232364,
        end_lat=30.046014,
        end_lon=31.224313,
        departure_hour=8,
        mode="Drive"
    )
    arch.validate_scenario(scenario)
    print(f"   ✅ Built scenario: {scenario}\n")
    
    # Test 3: Server Startup
    print("3️⃣  Testing Server...")
    op = Operator()
    try:
        op.start_server()
        print(f"   ✅ Server started at {op.base_url}")
        print(f"   ✅ Current time: {op.get_time()}\n")
        
        # Test 4: Add Person
        print("4️⃣  Testing Add Person...")
        response = op.add_person(scenario)
        print(f"   ✅ {response}\n")
        
        print("🎉 ALL TESTS PASSED!\n")
        print("The system is ready. Now you can run full simulations with:")
        print("   python3 main.py --query 'Your request here'")
        
    finally:
        print("\n🛑 Stopping server...")
        op.stop_server()

if __name__ == "__main__":
    main()
