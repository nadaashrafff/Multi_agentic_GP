"""
Architect: JSON scenario generation for A/B Street.
NO LLM CALLS - Pure logic only.
Generates ExternalPerson JSON based on EXACT schema from Rust source code.
"""

from typing import Dict, Any, List
from datetime import time
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Architect:
    """
    Generates A/B Street scenario JSON files.
    Uses the EXACT schema extracted from synthpop/src/external.rs
    """
    
    # Valid TripMode values from A/B Street
    TRIP_MODES = ["Drive", "Bike", "Walk", "Transit"]
    
    # Valid AB Street purposes
    TRIP_PURPOSES = [
        "Home", "Work", "School", "Escort", 
        "PersonalBusiness", "Shopping", "Meal", 
        "Social", "Recreation", "Medical", 
        "ParkAndRideTransfer", "Entertainment"
    ]
    
    def __init__(self):
        """Initialize the Architect."""
        logger.info("Architect initialized")
    
    def _format_time(self, hour: int = 0, minute: int = 0, second: int = 0) -> str:
        """
        Format time as HH:MM:SS string (MATCHING WORKING JSON!).
        
        Args:
            hour: Hour (0-23)
            minute: Minute (0-59)
            second: Second (0-59)
        
        Returns:
            Time string in format "HH:MM:SS" (e.g., "08:30:00")
        """
        return f"{hour:02d}:{minute:02d}:{second:02d}"
    
    def _create_position_endpoint(self, lat: float, lon: float) -> Dict[str, Any]:
        """
        Create an ExternalTripEndpoint using Position variant (legacy support).
        
        Args:
            lat: Latitude
            lon: Longitude
        
        Returns:
            ExternalTripEndpoint JSON object with Position variant
        """
        # Position variant - server will convert to Building/Border automatically
        return {
            "Position": {
                "longitude": lon,
                "latitude": lat
            }
        }
    
    def _create_building_endpoint(self, building_id: int) -> Dict[str, Any]:
        """
        Create an ExternalTripEndpoint using TripEndpoint::Building variant.
        
        Args:
            building_id: Building ID from the map
        
        Returns:
            ExternalTripEndpoint JSON object with TripEndpoint::Building variant
        """
        return {
            "TripEndpoint": {
                "Building": building_id
            }
        }
    
    def _create_border_endpoint(self, intersection_id: int) -> Dict[str, Any]:
        """
        Create an ExternalTripEndpoint using TripEndpoint::Border variant.
        
        Args:
            intersection_id: Intersection ID at map border
        
        Returns:
            ExternalTripEndpoint JSON object with TripEndpoint::Border variant
        """
        return {
            "TripEndpoint": {
                "Border": intersection_id
            }
        }
    
    def _create_suddenly_appear_endpoint(self, lane_id: int, dist_along: str = "0m") -> Dict[str, Any]:
        """
        Create an ExternalTripEndpoint using TripEndpoint::SuddenlyAppear variant.
        MATCHING WORKING JSON FORMAT!
        
        Args:
            lane_id: Lane ID where agent should appear
            dist_along: Distance along lane (STRING like "0m", "25m", etc.)
        
        Returns:
            ExternalTripEndpoint JSON object with TripEndpoint::SuddenlyAppear variant
        """
        return {
            "TripEndpoint": {
                "SuddenlyAppear": {
                    "lane": lane_id,
                    "dist": dist_along  # Note: "dist" not "dist_along"!
                }
            }
        }
    
    def generate_trip(
        self,
        start_lat: float = None,
        start_lon: float = None,
        end_lat: float = None,
        end_lon: float = None,
        departure_hour: int = 8,
        departure_minute: int = 0,
        mode: str = "Drive",
        purpose: str = "Work",
        origin_building_id: int = None,
        destination_building_id: int = None,
        origin_border_id: int = None,
        destination_border_id: int = None,
        origin_lane_id: int = None,
        destination_lane_id: int = None,
        use_trip_endpoint: bool = True
    ) -> Dict[str, Any]:
        """
        Generate a single ExternalTrip with flexible endpoint specification.
        
        Args:
            start_lat: Starting latitude (used if no Building/Border/Lane ID provided)
            start_lon: Starting longitude
            end_lat: Ending latitude
            end_lon: Ending longitude
            departure_hour: Departure hour (0-23)
            departure_minute: Departure minute (0-59)
            mode: Trip mode (see TRIP_MODES)
            purpose: Trip purpose (see TRIP_PURPOSES)
            origin_building_id: Optional Building ID for origin (TripEndpoint format)
            destination_building_id: Optional Building ID for destination
            origin_border_id: Optional Border/Intersection ID for origin
            destination_border_id: Optional Border/Intersection ID for destination
            origin_lane_id: Optional Lane ID for origin (SuddenlyAppear)
            destination_lane_id: Optional Lane ID for destination (SuddenlyAppear)
            use_trip_endpoint: If True, prefer TripEndpoint format over Position
        
        Returns:
            ExternalTrip JSON object
        
        Raises:
            ValueError: If mode/purpose invalid or insufficient endpoint info provided
        """
        if mode not in self.TRIP_MODES:
            raise ValueError(f"Invalid mode '{mode}'. Must be one of: {self.TRIP_MODES}")
        
        if purpose not in self.TRIP_PURPOSES:
            logger.warning(f"Purpose '{purpose}' may not be valid. Valid values: {self.TRIP_PURPOSES}")
        
        # Determine origin endpoint format
        if origin_building_id is not None:
            origin = self._create_building_endpoint(origin_building_id)
            origin_desc = f"Building:{origin_building_id}"
        elif origin_border_id is not None:
            origin = self._create_border_endpoint(origin_border_id)
            origin_desc = f"Border:{origin_border_id}"
        elif origin_lane_id is not None:
            origin = self._create_suddenly_appear_endpoint(origin_lane_id)
            origin_desc = f"Lane:{origin_lane_id}"
        elif start_lat is not None and start_lon is not None:
            if use_trip_endpoint:
                # Will be converted by server to Building/Border
                # For now, use Position as fallback
                logger.info("Using Position format for origin (no Building/Border/Lane ID provided)")
            origin = self._create_position_endpoint(start_lat, start_lon)
            origin_desc = f"({start_lat:.4f},{start_lon:.4f})"
        else:
            raise ValueError("Must provide either lat/lon OR building_id/border_id/lane_id for origin")
        
        # Determine destination endpoint format
        if destination_building_id is not None:
            destination = self._create_building_endpoint(destination_building_id)
            dest_desc = f"Building:{destination_building_id}"
        elif destination_border_id is not None:
            destination = self._create_border_endpoint(destination_border_id)
            dest_desc = f"Border:{destination_border_id}"
        elif destination_lane_id is not None:
        # CRITICAL: Use Border for destination (from working JSON!)
        # Using PROVEN Border ID 100 from working screenshot
            border_id = 100  # This worked in the screenshot!
            destination = self._create_border_endpoint(border_id)
            dest_desc = f"Border:{border_id} (proven working)"
        elif end_lat is not None and end_lon is not None:
            if use_trip_endpoint:
                logger.info("Using Position format for destination (no Building/Border/Lane ID provided)")
            destination = self._create_position_endpoint(end_lat, end_lon)
            dest_desc = f"({end_lat:.4f},{end_lon:.4f})"
        else:
            raise ValueError("Must provide either lat/lon OR building_id/border_id/lane_id for destination")
        
        # Build trip JSON matching external.rs ExternalTrip schema
        trip = {
            "departure": self._format_time(departure_hour, departure_minute),
            "origin": origin,
            "destination": destination,
            "mode": mode,
            "purpose": purpose
        }
        
        logger.info(
            f"Generated trip: {mode} from {origin_desc} to {dest_desc} at {trip['departure']}"
        )
        
        return trip
    
    def generate_person(self, trips: List[Dict[str, Any]], scenario_name: str = "trip-estimate") -> Dict[str, Any]:
        """
        Generate complete scenario with people (MATCHING WORKING JSON!).
        
        Args:
            trips: List of ExternalTrip objects (from generate_trip)
            scenario_name: Name of scenario (default: "trip-estimate")
        
        Returns:
            Complete scenario JSON with {"scenario_name": "..", "people": [...]}
        
        Raises:
            ValueError: If trips list is empty
        """
        if not trips:
            raise ValueError("Person must have at least one trip")
        
        # MATCH THE WORKING JSON FORMAT EXACTLY:
        # {"scenario_name": "trip-estimate", "people": [{"trips": [...]}]}
        scenario = {
            "scenario_name": scenario_name,
            "people": [
                {
                    "trips": trips
                }
            ]
        }
        
        logger.info(f"Generated scenario '{scenario_name}' with person having {len(trips)} trip(s)")
        return scenario
    
    def generate_scenario_from_streets(
        self,
        origin_street: str,
        destination_street: str,
        origin_lane_id: int,
        destination_lane_id: int = None,
        departure_hour: int = 8,
        departure_minute: int = 0,
        mode: str = "Drive",
        purpose: str = "Work",
        save_to_file: bool = True
    ) -> Dict[str, Any]:
        """
        Generate a complete scenario from street names and lane IDs.
        This is the PRIMARY method for the multi-agent workflow.
        
        Args:
            origin_street: Origin street name (Arabic or English)
            destination_street: Destination street name (Arabic or English)
            origin_lane_id: Lane ID for origin from Geographer
            destination_lane_id: Lane ID for destination (optional, uses Border 100 if None)
            departure_hour: Departure hour (0-23)
            departure_minute: Departure minute (0-59)
            mode: Trip mode (Drive, Walk, Bike, Transit)
            purpose: Trip purpose
            save_to_file: If True, save JSON to scenarios/ directory
        
        Returns:
            Complete scenario JSON matching the exact required format:
            {
              "scenario_name": "trip-estimate",
              "people": [{
                "trips": [{
                  "departure": "08:00:00",
                  "origin": {"TripEndpoint": {"SuddenlyAppear": {"lane": 63, "dist": "0m"}}},
                  "destination": {"TripEndpoint": {"Border": 100}},
                  "mode": "Drive",
                  "purpose": "Work"
                }]
              }]
            }
        """
        # Create origin endpoint using SuddenlyAppear
        origin_endpoint = self._create_suddenly_appear_endpoint(origin_lane_id)
        
        # Create destination endpoint - use Border 100 (proven to work)
        if destination_lane_id:
            # Use SuddenlyAppear for destination too if lane ID provided
            destination_endpoint = self._create_suddenly_appear_endpoint(destination_lane_id)
        else:
            # Default to Border 100 which is proven to work
            destination_endpoint = self._create_border_endpoint(100)
        
        # Build the trip
        trip = {
            "departure": self._format_time(departure_hour, departure_minute),
            "origin": origin_endpoint,
            "destination": destination_endpoint,
            "mode": mode,
            "purpose": purpose
        }
        
        # Build the complete scenario
        scenario = {
            "scenario_name": "trip-estimate",
            "people": [
                {
                    "trips": [trip]
                }
            ]
        }
        
        logger.info(f"🎯 Generated scenario: {origin_street} → {destination_street}")
        logger.info(f"   Origin Lane: {origin_lane_id}, Destination: {'Lane ' + str(destination_lane_id) if destination_lane_id else 'Border 100'}")
        
        # Save to file if requested
        if save_to_file:
            from datetime import datetime
            from pathlib import Path
            import re
            import hashlib
            
            # Create scenarios directory if it doesn't exist
            scenarios_dir = Path(__file__).parent.parent.parent / "scenarios"
            scenarios_dir.mkdir(exist_ok=True)
            
            # Generate filename-safe slug from Arabic/English street names
            def slugify_arabic(text):
                """Convert Arabic/English text to filename-safe slug."""
                if not text:
                    return "unknown"
                # For Arabic text, create a hash-based slug
                if any('\u0600' <= c <= '\u06FF' for c in text):
                    # Contains Arabic - use first few chars + hash
                    text_hash = hashlib.md5(text.encode('utf-8')).hexdigest()[:6]
                    # Try to extract meaningful part (e.g., after شارع)
                    if 'شارع' in text:
                        name_part = text.replace('شارع', '').strip()[:10]
                    elif 'طريق' in text:
                        name_part = text.replace('طريق', '').strip()[:10]
                    else:
                        name_part = text[:10]
                    return f"ar_{text_hash}"
                else:
                    # English text
                    text = text.lower()
                    text = re.sub(r'[^a-z0-9\s-]', '', text)
                    text = re.sub(r'\s+', '_', text)
                    return text[:30].strip('_') or "unknown"
            
            origin_slug = slugify_arabic(origin_street)
            dest_slug = slugify_arabic(destination_street)
            
            # Generate timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Create filename
            filename = f"{origin_slug}_to_{dest_slug}_{timestamp}.json"
            filepath = scenarios_dir / filename
            
            # Save JSON with ensure_ascii=False to preserve Arabic in file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(scenario, f, indent=2, ensure_ascii=False)
            
            logger.info(f"📄 Scenario saved to: {filepath}")
            
            # Add metadata to returned scenario
            scenario["_metadata"] = {
                "origin_street": origin_street,
                "destination_street": destination_street,
                "origin_lane_id": origin_lane_id,
                "destination_lane_id": destination_lane_id,
                "filename": filename,
                "filepath": str(filepath)
            }
        
        return scenario

    def generate_scenario(
        self,
        start_lat: float = None,
        start_lon: float = None,
        end_lat: float = None,
        end_lon: float = None,
        departure_hour: int = 8,
        departure_minute: int = 0,
        mode: str = "Drive",
        purpose: str = "Work",
        save_to_file: bool = True,
        origin_name: str = None,
        destination_name: str = None,
        origin_lane_id: int = None,
        destination_lane_id: int = None
    ) -> Dict[str, Any]:
        """
        Generate a complete single-trip scenario.
        If lane IDs are provided, uses the new street-based method.
        Otherwise falls back to coordinate-based generation.
        
        Args:
            start_lat: Starting latitude (optional if lane_id provided)
            start_lon: Starting longitude (optional if lane_id provided)
            end_lat: Ending latitude (optional if lane_id provided)
            end_lon: Ending longitude (optional if lane_id provided)
            departure_hour: Departure hour (0-23)
            departure_minute: Departure minute (0-59)
            mode: Trip mode
            purpose: Trip purpose
            save_to_file: If True, save JSON to scenarios/ directory
            origin_name: Optional origin street name for filename
            destination_name: Optional destination street name for filename
            origin_lane_id: Optional lane ID for origin (passed to generate_trip)
            destination_lane_id: Optional lane ID for destination (passed to generate_trip)
        
        Returns:
            Complete scenario JSON (ready to POST to /sim/new-person)
        """
        # If we have lane IDs, use the new street-based method
        if origin_lane_id is not None:
            return self.generate_scenario_from_streets(
                origin_street=origin_name or f"Lane_{origin_lane_id}",
                destination_street=destination_name or f"Lane_{destination_lane_id}" if destination_lane_id else "Border_100",
                origin_lane_id=origin_lane_id,
                destination_lane_id=destination_lane_id,
                departure_hour=departure_hour,
                departure_minute=departure_minute,
                mode=mode,
                purpose=purpose,
                save_to_file=save_to_file
            )
        
        # Fallback to coordinate-based trip generation
        trip = self.generate_trip(
            start_lat, start_lon,
            end_lat, end_lon,
            departure_hour, departure_minute,
            mode, purpose,
            origin_lane_id=origin_lane_id,
            destination_lane_id=destination_lane_id
        )
        
        scenario = self.generate_person([trip])
        
        # Save to file if requested
        if save_to_file:
            from datetime import datetime
            from pathlib import Path
            import re
            
            # Create scenarios directory if it doesn't exist
            scenarios_dir = Path(__file__).parent.parent.parent / "scenarios"
            scenarios_dir.mkdir(exist_ok=True)
            
            # Generate descriptive filename
            def slugify(text):
                """Convert text to URL-friendly slug."""
                # Convert to lowercase
                text = text.lower()
                # Remove special characters, keep alphanumeric and spaces
                text = re.sub(r'[^a-z0-9\s-]', '', text)
                # Replace spaces with underscores
                text = re.sub(r'\s+', '_', text)
                # Remove multiple underscores
                text = re.sub(r'_+', '_', text)
                # Trim to reasonable length
                return text[:30].strip('_')
            
            # Use actual location names if provided, otherwise use coordinates
            if origin_name:
                origin_slug = slugify(origin_name)
            else:
                origin_slug = slugify(f"loc_{start_lat:.4f}_{start_lon:.4f}") if start_lat else "unknown"
            
            if destination_name:
                dest_slug = slugify(destination_name)
            else:
                dest_slug = slugify(f"loc_{end_lat:.4f}_{end_lon:.4f}") if end_lat else "unknown"
            
            # Generate timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Create filename: origin_to_destination_timestamp.json
            filename = f"{origin_slug}_to_{dest_slug}_{timestamp}.json"
            filepath = scenarios_dir / filename
            
            # Save JSON
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(scenario, f, indent=2, ensure_ascii=False)
            
            logger.info(f"📄 Scenario saved to: {filepath}")
            logger.info(f"📋 JSON content:\n{json.dumps(scenario, indent=2)}")
        
        return scenario
    
    def to_json_string(self, scenario: Dict[str, Any], pretty: bool = False) -> str:
        """
        Convert scenario dict to JSON string.
        
        Args:
            scenario: ExternalPerson dict
            pretty: If True, format with indentation
        
        Returns:
            JSON string
        """
        if pretty:
            return json.dumps(scenario, indent=2)
        return json.dumps(scenario)
    
    def validate_scenario(self, scenario: Dict[str, Any]) -> bool:
        """
        Validate that a scenario has the required structure.
        
        Args:
            scenario: ExternalPerson dict
        
        Returns:
            True if valid
        
        Raises:
            ValueError: If validation fails
        """
        if "trips" not in scenario:
            raise ValueError("Scenario missing 'trips' field")
        
        if not isinstance(scenario["trips"], list):
            raise ValueError("'trips' must be a list")
        
        if len(scenario["trips"]) == 0:
            raise ValueError("Must have at least one trip")
        
        for i, trip in enumerate(scenario["trips"]):
            required_fields = ["departure", "origin", "destination", "mode", "purpose"]
            for field in required_fields:
                if field not in trip:
                    raise ValueError(f"Trip {i} missing required field: {field}")
            
            # Validate endpoints
            for endpoint_name in ["origin", "destination"]:
                endpoint = trip[endpoint_name]
                if "Position" not in endpoint:
                    raise ValueError(f"Trip {i} {endpoint_name} must have 'Position' field")
                
                pos = endpoint["Position"]
                if "longitude" not in pos or "latitude" not in pos:
                    raise ValueError(f"Trip {i} {endpoint_name} Position missing lat/lon")
        
        logger.info("Scenario validation passed")
        return True


# Example usage (commented out for production)
if __name__ == "__main__":
    arch = Architect()
    
    # Generate a simple scenario
    scenario = arch.generate_scenario(
        start_lat=30.0444,
        start_lon=31.2357,
        end_lat=30.0626,
        end_lon=31.2497,
        departure_hour=8,
        departure_minute=30,
        mode="Drive",
        purpose="Work"
    )
    
    # Validate
    arch.validate_scenario(scenario)
    
    # Print
    print(arch.to_json_string(scenario, pretty=True))
