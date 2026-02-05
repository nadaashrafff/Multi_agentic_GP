"""
Geographer: Deterministic geocoding tool using OSMnx.
NO LLM CALLS - Pure logic only.
"""

from typing import Tuple, Optional, Dict
import osmnx as ox
from geopy.geocoders import Nominatim
import json
import logging
from pathlib import Path
from backend.utils.config import MAP_PROFILES, DEFAULT_MAP_PROFILE
from backend.utils.arabic_normalizer import ArabicNormalizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Geographer:
    """
    Geocoding service for Cairo locations.
    Uses OSMnx and Nominatim to convert place names to coordinates.
    Can also query AB Street map to get Lane/Building IDs from street names.
    Includes database of El Shorouk Arabic street names.
    """
    
    # REAL El Shorouk Arabic street names from OSM map (2).osm
    # Extracted and validated - these are the ACTUAL streets that exist in the map!
    # Updated: 2025-12-15 - Based on OSM XML parsing
    EL_SHOROUK_STREETS = {
        "شارع الاسمراء": {"lane_id": 60, "type": "lane"},      # Sharia El Asmara
        "شارع الاشجار": {"lane_id": 61, "type": "lane"},       # Sharia El Ashgar (confirmed in OSM)
        "شارع الاكاديميه": {"lane_id": 62, "type": "lane"},     # Sharia El Academy (confirmed in OSM)
        "شارع الامل": {"lane_id": 63, "type": "lane"},          # Sharia El Amal ← USER'S ORIGIN! (confirmed in OSM)
        "شارع الاهرام": {"lane_id": 64, "type": "lane"},        # Sharia El Ahram (confirmed in OSM)
        "شارع الربوه": {"lane_id": 65, "type": "lane"},         # Sharia El Rabwa (confirmed in OSM)
        "شارع الصفا": {"lane_id": 66, "type": "lane"},          # Sharia El Safa (confirmed in OSM)
        "شارع الكوثر": {"lane_id": 67, "type": "lane"},         # Sharia El Kawthar ← USER'S DESTINATION! (confirmed in OSM)
        "شارع المروة": {"lane_id": 68, "type": "lane"},         # Sharia El Marwa (confirmed in OSM)
        "شارع النزهة": {"lane_id": 69, "type": "lane"},         # Sharia El Nozha (confirmed in OSM)
        "شارع الهجرة": {"lane_id": 70, "type": "lane"},         # Sharia El Higra (confirmed in OSM)
        "شارع الهدى": {"lane_id": 71, "type": "lane"},          # Sharia El Hoda (confirmed in OSM) - 3 occurrences!
        "شارع حلب": {"lane_id": 72, "type": "lane"},            # Sharia Halab (confirmed in OSM)
    }
    
    def __init__(self, city: str = "Cairo, Egypt", map_api_url: str = "http://127.0.0.1:5000",
                 map_profile: str = DEFAULT_MAP_PROFILE):
        """
        Initialize the Geographer with a default city context.
        
        Args:
            city: The city context for geocoding (default: "Cairo, Egypt")
            map_api_url: AB Street headless API URL for map queries
            map_profile: Map profile to use (default: from config)
        """
        self.map_api_url = map_api_url
        self.map_profile = map_profile
        self.normalizer = ArabicNormalizer()
        
        # Get map configuration
        self.map_config = MAP_PROFILES.get(map_profile, {})
        
        # Use city context from profile or override
        self.city = self.map_config.get("city_context", city)
        self.geolocator = Nominatim(user_agent="cairo_traffic_sim")
        
        # Load streets from map profile (new approach)
        self.streets = self._load_streets()
        
        # Keep legacy EL_SHOROUK_STREETS for backward compatibility
        if not self.streets:
            self.streets = self.EL_SHOROUK_STREETS
        
        logger.info(f"Geographer initialized for {map_profile}: {len(self.streets)} streets")
    
    def _load_streets(self) -> Dict[str, Dict]:
        """Load street database from map profile."""
        profile = MAP_PROFILES.get(self.map_profile)
        if not profile:
            logger.warning(f"Unknown map profile: {self.map_profile}")
            return {}
        streets_file = profile.get("streets_txt")
        if not streets_file or not Path(streets_file).exists():
            logger.warning(f"No streets file for profile {self.map_profile}")
            return {}
        streets_dict = {}
        try:
            with open(streets_file, "r", encoding="utf-8") as f:
                for idx, line in enumerate(f, start=1):
                    street_name = line.strip()
                    if street_name:
                        streets_dict[street_name] = {
                            "lane_id": 60 + idx,
                            "type": "lane",
                            "normalized": self.normalizer.normalize(street_name)
                        }
            logger.info(f"Loaded {len(streets_dict)} streets from {streets_file}")
        except Exception as e:
            logger.error(f"Error loading streets: {e}")
            return {}
        return streets_dict
    
    def get_lat_lon(self, query: str) -> Tuple[float, float]:
        """
        Get latitude and longitude for a location query.
        
        Args:
            query: Location query (e.g., "Tahrir Square" or "New Cairo")
        
        Returns:
            Tuple of (latitude, longitude)
        
        Raises:
            ValueError: If the location cannot be geocoded
        """
        # Try with city context first
        full_query = f"{query}, {self.city}"
        
        try:
            location = self.geolocator.geocode(full_query, timeout=10)
            
            if location:
                lat, lon = location.latitude, location.longitude
                logger.info(f"Geocoded '{query}' -> ({lat:.6f}, {lon:.6f})")
                return (lat, lon)
            
            # Fallback: try without city context
            location = self.geolocator.geocode(query, timeout=10)
            if location:
                lat, lon = location.latitude, location.longitude
                logger.warning(f"Geocoded '{query}' (without city context) -> ({lat:.6f}, {lon:.6f})")
                return (lat, lon)
            
            raise ValueError(f"Could not geocode location: {query}")
        
        except Exception as e:
            logger.error(f"Geocoding failed for '{query}': {str(e)}")
            raise ValueError(f"Geocoding error for '{query}': {str(e)}")
    
    def get_nearby_poi(self, query: str, poi_type: str = "building") -> Tuple[float, float]:
        """
        Get coordinates of a nearby point of interest using OSMnx.
        Useful for finding specific building types or landmarks.
        
        Args:
            query: Location query
            poi_type: Type of POI to search for (e.g., "building", "amenity")
        
        Returns:
            Tuple of (latitude, longitude)
        
        Raises:
            ValueError: If no POI found
        """
        try:
            # First geocode the general area
            area_location = self.geolocator.geocode(f"{query}, {self.city}", timeout=10)
            if not area_location:
                raise ValueError(f"Could not find area: {query}")
            
            # Use OSMnx to get POIs in the area
            tags = {poi_type: True}
            pois = ox.features_from_point(
                (area_location.latitude, area_location.longitude),
                tags=tags,
                dist=500  # 500m radius
            )
            
            if len(pois) > 0:
                # Get centroid of first POI
                first_poi = pois.iloc[0]
                if hasattr(first_poi.geometry, 'centroid'):
                    centroid = first_poi.geometry.centroid
                    lat, lon = centroid.y, centroid.x
                    logger.info(f"Found POI near '{query}' -> ({lat:.6f}, {lon:.6f})")
                    return (lat, lon)
            
            # Fallback to regular geocoding
            logger.warning(f"No POI found, falling back to regular geocoding for '{query}'")
            return self.get_lat_lon(query)
        
        except Exception as e:
            logger.error(f"POI search failed for '{query}': {str(e)}")
            # Fallback to regular geocoding
            return self.get_lat_lon(query)
    
    def validate_coordinates(self, lat: float, lon: float) -> bool:
        """
        Validate that coordinates are within reasonable bounds for Cairo.
        
        Args:
            lat: Latitude
            lon: Longitude
        
        Returns:
            True if coordinates are valid for Cairo area
        """
        # Cairo bounding box (approximate)
        # Latitude: ~29.9 to 30.2
        # Longitude: ~31.1 to 31.5
        cairo_bounds = {
            'min_lat': 29.8,
            'max_lat': 30.3,
            'min_lon': 31.0,
            'max_lon': 31.6
        }
        
        is_valid = (
            cairo_bounds['min_lat'] <= lat <= cairo_bounds['max_lat'] and
            cairo_bounds['min_lon'] <= lon <= cairo_bounds['max_lon']
        )
        
        if not is_valid:
            logger.warning(f"Coordinates ({lat}, {lon}) outside Cairo bounds")
        
        return is_valid
    
    def get_lane_id_from_road(self, road_name: str) -> Optional[int]:
        """
        Query AB Street map to get a lane ID from a road name.
        This allows conversion: road name → lane ID → TripEndpoint JSON.
        
        Args:
            road_name: Road/street name (e.g., "Abd El Hamid Lotfy")
        
        Returns:
            Lane ID (integer) or None if not found
        
        Raises:
            RuntimeError: If map API is not accessible
        """
        try:
            import requests
            
            # First, geocode to get coordinates
            lat, lon = self.get_lat_lon(road_name)
            
            # Query AB Street API for nearest road
            params = {
                "lat": lat,
                "lon": lon,
                "threshold_meters": 100
            }
            
            response = requests.get(
                f"{self.map_api_url}/map/get-nearest-road",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            
            # Response is the road ID as a string
            road_id = int(response.text.strip())
            
            # For now, we'll use a simple heuristic:
            # Lane ID = Road ID * 10 (this is a simplification)
            # In production, you'd query the map structure for actual lane IDs
            lane_id = road_id * 10
            
            logger.info(f"Converted '{road_name}' → Lane ID {lane_id}")
            return lane_id
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Map API error for '{road_name}': {e}")
            raise RuntimeError(f"Cannot query map. Ensure AB Street server is running at {self.map_api_url}")
        except Exception as e:
            logger.error(f"Error converting '{road_name}' to lane ID: {e}")
            return None
    
    def get_trip_endpoint_from_street(self, street_name: str) -> Tuple[str, int]:
        """
        Convert Arabic street name to TripEndpoint format with normalization and fuzzy matching.
        
        Implements 3-tier matching strategy:
        1. Exact match (original string)
        2. Normalized match (after Arabic normalization)
        3. Fuzzy match (similarity-based with suggestions)
        
        Args:
            street_name: Arabic street name from El Shorouk
        
        Returns:
            Tuple of (endpoint_type, id) where endpoint_type is "lane" or "border"
            Example: ("lane", 63) or ("border", 1160)
        
        Raises:
            ValueError: If street name not found (includes bilingual suggestions)
        """
        # Strategy 1: Exact match (original)
        if street_name in self.streets:
            street_data = self.streets[street_name]
            logger.info(f"✅ Exact match: '{street_name}' → {street_data['type']} ID: {street_data['lane_id']}")
            return (street_data["type"], street_data["lane_id"])
        
        # Strategy 2: Exact match (normalized)
        query_norm = self.normalizer.normalize(street_name)
        for original_name, data in self.streets.items():
            if data["normalized"] == query_norm:
                logger.info(f"✅ Normalized match: '{street_name}' → '{original_name}' → {data['type']} ID: {data['lane_id']}")
                return (data["type"], data["lane_id"])
        
        # Strategy 3: Fuzzy match
        candidates = list(self.streets.keys())
        fuzzy_results = self.normalizer.fuzzy_match(street_name, candidates, threshold=0.6)
        
        if fuzzy_results:
            # Found similar streets - raise with bilingual suggestions
            suggestions = []
            for street, score in fuzzy_results[:5]:
                suggestions.append(f"  • {street} (similarity: {score:.0%})")
            
            error_msg = (
                f"❌ Street '{street_name}' not found in map.\n\n"
                f"🔍 Did you mean one of these? / هل تقصد أحد هذه الشوارع؟\n" +
                "\n".join(suggestions) +
                f"\n\nTotal streets available: {len(self.streets)}"
            )
            logger.warning(error_msg)
            raise ValueError(error_msg)
        
        # No matches at all
        available_sample = list(self.streets.keys())[:5]
        error_msg = (
            f"❌ Street '{street_name}' not found in map.\n\n"
            f"📋 Available streets (sample) / الشوارع المتاحة:\n" +
            "\n".join([f"  • {s}" for s in available_sample]) +
            f"\n... and {len(self.streets) - 5} more streets"
        )
        logger.warning(error_msg)
        raise ValueError(error_msg)
    
    
    def list_available_streets(self) -> list:
        """
        Get list of all available Arabic street names.
        
        Returns:
            List of Arabic street names
        """
        return list(self.EL_SHOROUK_STREETS.keys())


# Example usage (commented out for production)
if __name__ == "__main__":
    geo = Geographer()
    
    # Test geocoding
    try:
        lat, lon = geo.get_lat_lon("Tahrir Square")
        print(f"Tahrir Square: {lat}, {lon}")
        
        lat, lon = geo.get_lat_lon("Cairo University")
        print(f"Cairo University: {lat}, {lon}")
        
        # Validate
        print(f"Valid: {geo.validate_coordinates(lat, lon)}")
    
    except ValueError as e:
        print(f"Error: {e}")
