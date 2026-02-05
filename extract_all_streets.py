#!/usr/bin/env python3
"""
Extract ALL streets from El Shorouk OSM map file.
Creates a comprehensive database of all street names (Arabic and English).
"""

import xml.etree.ElementTree as ET
import json
from pathlib import Path
from typing import Dict, List, Set
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def extract_all_streets_from_osm(osm_path: str) -> Dict[str, dict]:
    """
    Extract ALL streets from OSM XML file.
    
    Returns:
        Dictionary mapping street names to their metadata:
        {
            "street_name": {
                "arabic": "Arabic name" or None,
                "english": "English name" or None,
                "variations": [list of name variations],
                "osm_id": OSM way ID,
                "highway_type": "primary", "residential", etc.
            }
        }
    """
    logger.info(f"Parsing OSM file: {osm_path}")
    
    tree = ET.parse(osm_path)
    root = tree.getroot()
    
    streets = {}
    street_count = 0
    
    # Parse all <way> elements with highway tag
    for way in root.findall('way'):
        tags = {tag.get('k'): tag.get('v') for tag in way.findall('tag')}
        
        # Check if it's a street/road
        if 'highway' not in tags:
            continue
        
        highway_type = tags['highway']
        
        # Skip non-drivable ways
        if highway_type in ['footway', 'path', 'cycleway', 'steps', 'track']:
            continue
        
        # Extract names
        name = tags.get('name')
        name_ar = tags.get('name:ar')
        name_en = tags.get('name:en')
        
        # Skip unnamed streets
        if not name and not name_ar and not name_en:
            continue
        
        osm_id = way.get('id')
        
        # Use Arabic name as primary key if available, otherwise English, otherwise generic name
        primary_name = name_ar or name or name_en
        
        if not primary_name:
            continue
        
        # Collect variations
        variations = set()
        if name:
            variations.add(name)
        if name_ar:
            variations.add(name_ar)
        if name_en:
            variations.add(name_en)
        
        # Add common variations (without "شارع" / "Street" prefix)
        for var in list(variations):
            # Remove "شارع" prefix if present
            if var.startswith('شارع '):
                variations.add(var[5:])  # Remove "شارع "
            # Remove "Street" suffix if present
            if var.endswith(' Street'):
                variations.add(var[:-7])
            # Remove "طريق" prefix if present  
            if var.startswith('طريق '):
                variations.add(var[5:])
        
        # Store street info
        streets[primary_name] = {
            "arabic": name_ar,
            "english": name_en or name,
            "variations": list(variations),
            "osm_id": osm_id,
            "highway_type": highway_type
        }
        
        street_count += 1
    
    logger.info(f"✅ Extracted {street_count} streets from OSM file")
    return streets


def save_street_database(streets: Dict[str, dict], output_path: str):
    """Save street database to JSON file."""
    output = {
        "total_streets": len(streets),
        "streets": streets
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    logger.info(f"✅ Saved street database to: {output_path}")
    logger.info(f"   Total streets: {len(streets)}")


def main():
    """Main extraction process."""
    # Paths
    workspace = Path(__file__).parent
    osm_file = workspace / "abstreet_ahmed" / "map (2).osm"
    output_file = workspace / "backend" / "data" / "shorouk_streets.json"
    
    # Create output directory if needed
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Extract streets
    streets = extract_all_streets_from_osm(str(osm_file))
    
    # Save database
    save_street_database(streets, str(output_file))
    
    # Print sample
    logger.info("\n📋 Sample streets:")
    for i, (name, info) in enumerate(list(streets.items())[:10]):
        logger.info(f"  {i+1}. {name}")
        if info['arabic']:
            logger.info(f"     Arabic: {info['arabic']}")
        if info['english']:
            logger.info(f"     English: {info['english']}")
        logger.info(f"     Type: {info['highway_type']}")
    
    logger.info(f"\n✅ Complete! Database has {len(streets)} streets")


if __name__ == "__main__":
    main()
