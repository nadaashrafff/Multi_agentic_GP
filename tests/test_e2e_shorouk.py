"""
End-to-end integration test for small_shorouk map profile.
Tests complete workflow: Arabic street names → geocoding → scenario generation → verification.
"""
import pytest
from backend.tools.geographer import Geographer
from backend.tools.architect import Architect
from backend.tools.operator import Operator


class TestEndToEndShoroukWorkflow:
    """Test complete workflow with small_shorouk profile."""
    
    def test_geographer_resolves_arabic_streets(self):
        """Test Geographer resolves Arabic street names to lane IDs"""
        geo = Geographer(map_profile="small_shorouk")
        
        # Resolve origin
        origin_type, origin_id = geo.get_trip_endpoint_from_street("شارع الامل")
        assert origin_type == "lane"
        assert isinstance(origin_id, int)
        assert origin_id > 0
        
        # Resolve destination
        dest_type, dest_id = geo.get_trip_endpoint_from_street("شارع الكوثر")
        assert dest_type == "lane"
        assert isinstance(dest_id, int)
        assert dest_id > 0
        
        # Should be different lane IDs
        assert origin_id != dest_id
    
    def test_architect_generates_scenario(self):
        """Test Architect generates valid scenario JSON"""
        geo = Geographer(map_profile="small_shorouk")
        arch = Architect()
        
        # Get lane IDs
        origin_type, origin_id = geo.get_trip_endpoint_from_street("شارع الامل")
        dest_type, dest_id = geo.get_trip_endpoint_from_street("شارع الكوثر")
        
        # Generate scenario
        scenario = arch.generate_scenario(
            start_lat=0, start_lon=0, end_lat=0, end_lon=0,
            origin_lane_id=origin_id,
            destination_lane_id=dest_id,
            departure_hour=8,
            mode="Drive",
            origin_name="شارع الامل",
            destination_name="شارع الكوثر",
            save_to_file=False
        )
        
        # Verify scenario structure
        assert "scenario_name" in scenario
        assert "people" in scenario
        assert len(scenario["people"]) == 1
        
        # Verify lane IDs made it through
        trip = scenario["people"][0]["trips"][0]
        assert trip["origin"]["TripEndpoint"]["SuddenlyAppear"]["lane"] == origin_id
        assert trip["destination"]["TripEndpoint"]["SuddenlyAppear"]["lane"] == dest_id
    
    def test_operator_initialization(self):
        """Test Operator initializes with small_shorouk profile"""
        op = Operator(map_profile="small_shorouk")
        
        assert op.map_profile == "small_shorouk"
        assert "small_shorouk" in str(op.map_config)
        assert op.map_config.get("display_name") == "El Shorouk City (Small - 170 streets)"
    
    def test_complete_workflow_no_server(self):
        """Test complete workflow (without starting server)"""
        # 1. Geographer: Resolve streets
        geo = Geographer(map_profile="small_shorouk")
        origin_type, origin_id = geo.get_trip_endpoint_from_street("شارع الامل")
        dest_type, dest_id = geo.get_trip_endpoint_from_street("شارع الكوثر")
        
        assert origin_type == "lane"
        assert dest_type == "lane"
        
        # 2. Architect: Generate scenario
        arch = Architect()
        scenario = arch.generate_scenario(
            start_lat=0, start_lon=0, end_lat=0, end_lon=0,
            origin_lane_id=origin_id,
            destination_lane_id=dest_id,
            departure_hour=8,
            mode="Drive",
            origin_name="شارع الامل",
            destination_name="شارع الكوثر",
            save_to_file=False
        )
        
        # Verify scenario
        assert scenario["scenario_name"] == "trip-estimate"
        assert len(scenario["people"]) == 1
        
        # 3. Operator: Verify initialization
        op = Operator(map_profile="small_shorouk")
        assert op.map_profile == "small_shorouk"
        
        print("✅ End-to-end workflow verified (without simulation)")
    
    def test_multiple_street_resolution(self):
        """Test resolving multiple different streets"""
        geo = Geographer(map_profile="small_shorouk")
        
        # Test various streets
        streets_to_test = ["شارع الامل", "شارع الكوثر", "طريق السادات"]
        resolved_ids = set()
        
        for street in streets_to_test:
            try:
                endpoint_type, lane_id =geo.get_trip_endpoint_from_street(street)
                assert endpoint_type == "lane"
                resolved_ids.add(lane_id)
            except ValueError:
                # Street may not exist in database
                pass
        
        # Should have resolved at least 2 different streets
        assert len(resolved_ids) >= 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
