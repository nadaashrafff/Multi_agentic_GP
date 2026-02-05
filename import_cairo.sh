#!/bin/bash
# Cairo Map Import Script for A/B Street
# This script converts cairo.osm to a binary map file that A/B Street can use

set -e  # Exit on error

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== Cairo Map Import for A/B Street ===${NC}\n"

# Configuration
WORKSPACE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OSM_FILE="${WORKSPACE_DIR}/data/input/eg/cairo.osm"
ABSTREET_SRC="${WORKSPACE_DIR}/abstreet_src"
IMPORTER_BIN="${ABSTREET_SRC}/target/release/importer"

# Step 1: Check if cairo.osm exists
echo -e "${YELLOW}[1/4] Checking for cairo.osm...${NC}"
if [ ! -f "$OSM_FILE" ]; then
    echo -e "${RED}ERROR: cairo.osm not found!${NC}"
    echo ""
    echo "Please download your Cairo OpenStreetMap data and place it at:"
    echo "  ${OSM_FILE}"
    echo ""
    echo "You can download Cairo OSM data from:"
    echo "  - https://www.openstreetmap.org/export"
    echo "  - https://download.geofabrik.de/africa/egypt.html"
    echo "  - Or use overpass-turbo: https://overpass-turbo.eu/"
    echo ""
    exit 1
fi
echo -e "${GREEN}✓ Found cairo.osm ($(du -h "$OSM_FILE" | cut -f1))${NC}\n"

# Step 2: Build the cli tool if needed
echo -e "${YELLOW}[2/4] Building the cli tool...${NC}"
cd "$ABSTREET_SRC"
# We'll just let cargo run handle the build in the next step, 
# or we can explicitly build it here to be safe.
cargo build --release --bin cli
echo -e "${GREEN}✓ CLI tool ready${NC}"
echo ""

# Step 3: Import Downtown Cairo using one-step-import
# This downloads OSM data for the boundary and imports it in one command
echo -e "${YELLOW}[3/4] Importing Downtown Cairo map...${NC}"
BOUNDARY_FILE="${WORKSPACE_DIR}/downtown_boundary.geojson"

cd "$ABSTREET_SRC"
cargo run --release --bin cli -- one-step-import \
    --geojson-path="$BOUNDARY_FILE" \
    --map-name="cairo_downtown"

echo -e "${GREEN}✓ Map import complete!${NC}\n"

# Step 4: Locate the generated map file
echo -e "${YELLOW}[4/4] Locating generated map file...${NC}"
MAP_FILES=$(find data/system -name "*.bin" -type f 2>/dev/null || true)

if [ -z "$MAP_FILES" ]; then
    echo -e "${RED}WARNING: Could not automatically locate the .bin file${NC}"
    echo "Please check: ${ABSTREET_SRC}/data/system/maps/"
else
    echo -e "${GREEN}✓ Map file(s) found:${NC}"
    echo "$MAP_FILES" | while read -r map; do
        echo "  - $(basename "$map")"
    done
fi

echo ""
echo -e "${GREEN}=== Import Complete ===${NC}"
echo ""
echo "Next steps:"
echo "  1. Note the path to your .bin map file above"
echo "  2. Use this path when starting the headless server"
echo "  3. Start server: cd headless && cargo run --release -- --port=5000"
echo ""
