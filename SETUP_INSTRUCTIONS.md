# Cairo Traffic Simulation - Setup Instructions

## 📍 Where to Place Your Map Data

### Cairo OSM File Location
Place your `cairo.osm` file at:
```
/Users/nadaashraf/Desktop/NLP_Project/cairo_sim_workspace/data/input/eg/cairo.osm
```

### How to Obtain Cairo OSM Data

#### Option 1: OpenStreetMap Export (Recommended for small areas)
1. Go to https://www.openstreetmap.org/export
2. Navigate to Cairo, Egypt
3. Click "Manually select a different area"
4. Draw a bounding box around your area of interest
5. Click "Export"
6. Save as `cairo.osm`

#### Option 2: Geofabrik (Recommended for entire city)
1. Go to https://download.geofabrik.de/africa/egypt.html
2. Download the Egypt OSM file (`.osm.pbf` format)
3. Extract the Cairo region using `osmium` or similar tools
4. Convert to `.osm` format if needed

#### Option 3: Overpass Turbo (For specific queries)
1. Go to https://overpass-turbo.eu/
2. Enter a query for Cairo (e.g., bounding box query)
3. Export as OSM XML
4. Save as `cairo.osm`

**Example Bounding Box for Cairo:**
```
Latitude: 29.9-30.2
Longitude: 31.1-31.5
```

---

## 🚀 Running the Import Script

Once you have placed `cairo.osm` in the correct location:

```bash
cd /Users/nadaashraf/Desktop/NLP_Project/cairo_sim_workspace
./import_cairo.sh
```

The script will:
1. ✅ Verify `cairo.osm` exists
2. 🔨 Build the importer binary (if needed)
3. 🗺️  Convert OSM → A/B Street binary format
4. 📍 Show you where the `.bin` map file was created

---

## ⚙️ Next Steps After Import

### 1. Start the Headless Server

```bash
cd /Users/nadaashraf/Desktop/NLP_Project/cairo_sim_workspace/abstreet_src/headless
cargo run --release -- --port=5000 --ip=127.0.0.1 --scenario=<path-to-scenario.bin>
```

### 2. Test the Server

```bash
# Check if server is running
curl http://localhost:5000/sim/get-time

# Expected response: 00:00:00.0
```

### 3. Use the Python Tools (Phase 3)

Once the server is running, you can use the Python tools to:
- Geocode locations in Cairo
- Generate scenario JSON
- Submit trips to the simulation
- Query results

---

## 📊 Directory Structure

```
cairo_sim_workspace/
├── abstreet_src/              # Cloned A/B Street repository
│   ├── headless/              # Headless server source
│   ├── target/
│   │   └── release/
│   │       ├── headless       # ✅ Compiled binary
│   │       └── importer       # Will be built on first import
│   └── data/
│       └── system/
│           └── maps/          # Generated .bin map files will be here
├── data/
│   └── input/
│       └── eg/
│           └── cairo.osm      # ⬅️ PLACE YOUR OSM FILE HERE
├── import_cairo.sh            # ✅ Map import script
└── schema_notes.md            # ✅ API documentation
```

---

## 🔍 Troubleshooting

### Import fails with "No such file or directory"
- Verify `cairo.osm` is in the exact path: `data/input/eg/cairo.osm`
- Check file permissions: `ls -lh data/input/eg/cairo.osm`

### Import takes too long / runs out of memory
- Your OSM file might be too large
- Consider extracting a smaller region (e.g., just New Cairo or Shorouk City)
- Recommended size: < 500MB OSM file

### Can't find the .bin file after import
- Check: `find abstreet_src/data/system -name "*.bin"`
- The file will be named based on the OSM region

### Headless server won't start
- Make sure you've built it: `cd abstreet_src && cargo build --release --bin headless`
- Check the binary exists: `ls -lh abstreet_src/target/release/headless`

---

## 📝 Notes

- The import process is **one-time** per OSM file
- If you update your OSM data, re-run `./import_cairo.sh`
- The binary `.bin` map files are specific to A/B Street's version
- Keep your OSM source file for reference and re-imports
