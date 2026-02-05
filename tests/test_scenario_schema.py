"""
Unit tests for scenario JSON schema stability.
Ensures the scenario format remains exactly as expected for A/B Street compatibility.
"""
import pytest
import json
from backend.tools.architect import Architect


class TestScenarioSchema:
    """Test scenario JSON schema stability."""
    
    @pytest.fixture
    def architect(self):
        """Create Architect instance."""
        return Architect()
    
    def test_scenario_top_level_structure(self, architect):
        """Verify scenario has required top-level fields"""
        scenario = architect.generate_scenario(
            start_lat=30.0,
            start_lon=31.0,
            end_lat=30.1,
            end_lon=31.1,
            departure_hour=8,
            mode="Drive",
            save_to_file=False
        )
        
        # Top-level structure
        assert "scenario_name" in scenario
        assert "people" in scenario
        assert isinstance(scenario["people"], list)
        assert len(scenario["people"]) == 1
    
    def test_person_structure(self, architect):
        """Verify person object structure"""
        scenario = architect.generate_scenario(
            start_lat=30.0, start_lon=31.0,
            end_lat=30.1, end_lon=31.1,
            departure_hour=8, mode="Drive",
            save_to_file=False
        )
        
        person = scenario["people"][0]
        assert "trips" in person
        assert isinstance(person["trips"], list)
        assert len(person["trips"]) == 1
    
    def test_trip_structure(self, architect):
        """Verify trip object structure"""
        scenario = architect.generate_scenario(
            start_lat=30.0, start_lon=31.0,
            end_lat=30.1, end_lon=31.1,
            departure_hour=8, mode="Drive",
            save_to_file=False
        )
        
        trip = scenario["people"][0]["trips"][0]
        
        # Required fields
        assert "departure" in trip
        assert "origin" in trip
        assert "destination" in trip
        assert "mode" in trip
        assert "purpose" in trip
        
        # Field types
        assert isinstance(trip["departure"], str)
        assert isinstance(trip["origin"], dict)
        assert isinstance(trip["destination"], dict)
        assert isinstance(trip["mode"], str)
        assert isinstance(trip["purpose"], str)
    
    def test_trip_endpoint_structure(self, architect):
        """Verify TripEndpoint structure"""
        scenario = architect.generate_scenario(
            start_lat=30.0, start_lon=31.0,
            end_lat=30.1, end_lon=31.1,
            departure_hour=8, mode="Drive",
            save_to_file=False
        )
        
        trip = scenario["people"][0]["trips"][0]
        
        # Origin structure
        assert "TripEndpoint" in trip["origin"]
        assert "SuddenlyAppear" in trip["origin"]["TripEndpoint"]
        
        # Destination structure
        assert "TripEndpoint" in trip["destination"]
        assert "SuddenlyAppear" in trip["destination"]["TripEndpoint"]
    
    def test_suddenly_appear_format(self, architect):
        """Verify SuddenlyAppear endpoint format"""
        scenario = architect.generate_scenario(
            start_lat=30.0, start_lon=31.0,
            end_lat=30.1, end_lon=31.1,
            departure_hour=8, mode="Drive",
            save_to_file=False
        )
        
        origin_endpoint = scenario["people"][0]["trips"][0]["origin"]["TripEndpoint"]["SuddenlyAppear"]
        
        # Should have lane and dist
        assert "lane" in origin_endpoint
        assert "dist" in origin_endpoint
        
        # dist should be "0m" format
        assert origin_endpoint["dist"] == "0m"
        
        # lane should be integer
        assert isinstance(origin_endpoint["lane"], int)
    
    def test_lane_id_scenario(self, architect):
        """Test scenario generation with lane IDs"""
        scenario = architect.generate_scenario(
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
        
        trip = scenario["people"][0]["trips"][0]
        origin = trip["origin"]["TripEndpoint"]["SuddenlyAppear"]
        destination = trip["destination"]["TripEndpoint"]["SuddenlyAppear"]
        
        assert origin["lane"] == 63
        assert destination["lane"] == 67
    
    def test_departure_time_format(self, architect):
        """Test departure time format"""
        scenario = architect.generate_scenario(
            start_lat=30.0, start_lon=31.0,
            end_lat=30.1, end_lon=31.1,
            departure_hour=8, departure_minute=30,
            mode="Drive",
            save_to_file=False
        )
        
        trip = scenario["people"][0]["trips"][0]
        assert trip["departure"] == "08:30:00"
    
    def test_mode_values(self, architect):
        """Test different mode values"""
        for mode in ["Drive", "Walk", "Bike", "Transit"]:
            scenario = architect.generate_scenario(
                start_lat=30.0, start_lon=31.0,
                end_lat=30.1, end_lon=31.1,
                departure_hour=8, mode=mode,
                save_to_file=False
            )
            assert scenario["people"][0]["trips"][0]["mode"] == mode
    
    def test_json_serializable(self, architect):
        """Test scenario is JSON serializable"""
        scenario = architect.generate_scenario(
            start_lat=30.0, start_lon=31.0,
            end_lat=30.1, end_lon=31.1,
            departure_hour=8, mode="Drive",
            save_to_file=False
        )
        
        # Should be able to serialize and deserialize
        json_str = json.dumps(scenario, ensure_ascii=False)
        reconstructed = json.loads(json_str)
        
        assert reconstructed == scenario


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
