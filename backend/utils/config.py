"""
Configuration constants for map profiles.
Centralized configuration for all map-related paths and settings.
"""
from pathlib import Path

# Project root (cairo_sim_workspace)
WORKSPACE_ROOT = Path(__file__).parent.parent.parent

# Map Profile Configuration
MAP_PROFILES = {
    "small_shorouk": {
        "map_bin": str(WORKSPACE_ROOT / "new_data" / "map_shorouk_small.bin"),
        "map_osm": str(WORKSPACE_ROOT / "new_data" / "map_shorouk_small.osm"),
        "streets_txt": str(WORKSPACE_ROOT / "new_data" / "shorouk_small_names (1).txt"),
        "stats_json": str(WORKSPACE_ROOT / "new_data" / "shorouk_small_stats.json"),
        "scenario_path": str(WORKSPACE_ROOT / "scenarios" / "blank_shorouk.json"),
        "display_name": "El Shorouk City (Small - 170 streets)",
        "city_context": "El Shorouk, Cairo, Egypt"
   },
    "cairo_downtown": {
        "map_bin": "data/system/zz/oneshot/maps/cairo_downtown.bin",
        "scenario_path": "data/system/zz/oneshot/scenarios/cairo_downtown/blank.bin",
        "display_name": "Cairo Downtown",
        "city_context": "Cairo, Egypt"
    }
}

# Default profile
DEFAULT_MAP_PROFILE = "small_shorouk"
