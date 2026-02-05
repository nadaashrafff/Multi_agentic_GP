# 🚦 Cairo Traffic Simulation - Multi-Agent Workflow

A neuro-symbolic traffic simulation system for Cairo using A/B Street, powered by LLM agents.

## 🎯 What This System Does

### Complete Workflow (Step-by-Step)

```
1. User: "Simulate trip from The Ritz-Carlton Cairo to Cairo Tower"
   ↓
2. LLM Brain (Supervisor Agent) analyzes the request
   ↓
3. TOOL: geocode_location("The Ritz-Carlton Cairo")
   → Returns: {lat: 30.045856, lon: 31.232364}
   ↓
4. TOOL: geocode_location("Cairo Tower")  
   → Returns: {lat: 30.046014, lon: 31.224313}
   ↓
5. TOOL: build_scenario(coordinates, departure_hour=8)
   → Creates JSON in memory
   → 📄 SAVES to: scenarios/cairo_scenario_YYYYMMDD_HHMMSS.json
   → 📋 DISPLAYS JSON content in logs
   ↓
6. TOOL: run_simulation(scenario_json)
   → Starts headless server (if not running)
   → Resets simulation to 00:00:00
   → POSTs JSON to http://127.0.0.1:5000/sim/new-person
   → Advances time and collects results
   ↓
7. Returns results to user with scenario file location
```

## 📁 Generated Files

### Scenario JSON Files
- **Location:** `scenarios/cairo_scenario_TIMESTAMP.json`
- **Format:** A/B Street `ExternalPerson` JSON
- **Example:**
```json
{
  "trips": [{
    "departure": 28800,
    "origin": {
      "Position": {
        "longitude": 31.232364,
        "latitude": 30.045856
      }
    },
    "destination": {
      "Position": {
        "longitude": 31.224313,
        "latitude": 30.046014
      }
    },
    "mode": "Drive",
    "purpose": "Work"
  }]
}
```

### Map Files
- **Location:** `abstreet_src/data/system/zz/oneshot/maps/cairo_downtown.bin`
- **Coverage:** Downtown Cairo (Tahrir Square + Cairo Tower area)
- **Stats:** 9,213 intersections, 12,161 roads, 8,077 buildings

## 🔧 Multi-Agent Architecture

### 1. **Supervisor Agent** (`backend/brain/workflow.py`)
- **Role:** Natural language understanding
- **Tech:** LangGraph + Groq/Ollama LLM
- **Job:** Decides which tools to call and in what order

### 2. **Geographer Tool** (`backend/tools/geographer.py`)
- **Role:** Location → Coordinates
- **Tech:** OSMnx + Nominatim
- **Input:** "The Ritz-Carlton Cairo"
- **Output:** `{lat: 30.045856, lon: 31.232364}`

### 3. **Architect Tool** (`backend/tools/architect.py`)
- **Role:** Coordinates → A/B Street JSON
- **Tech:** Pure Python (deterministic)
- **Actions:**
  1. Creates `ExternalPerson` JSON
  2. Validates against schema
  3. **Saves to `scenarios/` directory**
  4. **Logs JSON content**
  5. Returns JSON dict

### 4. **Operator Tool** (`backend/tools/operator.py`)
- **Role:** Run simulation
- **Tech:** Subprocess + HTTP API
- **Actions:**
  1. Starts A/B Street headless server
  2. Resets simulation
  3. POSTs scenario JSON
  4. Advances time
  5. Collects results

## 🚀 Running the System

### Quick Test
```bash
python3 test_system.py
```

This tests all components WITHOUT running a long simulation.

### Full Simulation
```bash
# With Ollama (local, free, unlimited)
python3 main.py --llm ollama --model llama3.2 \
  --query "Simulate trip from The Ritz-Carlton Cairo to Cairo Tower"

# With Groq (API, free, fast)
python3 main.py --query "Simulate trip from The Ritz-Carlton Cairo to Cairo Tower"
```

### Output
```
🧠 Initializing agent with ollama/llama3.2...

INFO:tools.geographer:Geocoded 'The Ritz-Carlton Cairo' → (30.045856, 31.232364)
INFO:tools.geographer:Geocoded 'Cairo Tower' → (30.046014, 31.224313)
INFO:tools.architect:📄 Scenario saved to: scenarios/cairo_scenario_20251201_154830.json
INFO:tools.architect:📋 JSON content:
{
  "trips": [...]
}
INFO:tools.operator:Waiting 30s for server to start...
INFO:tools.operator:✓ Server started successfully. Current time: 00:00:00.0
INFO:tools.operator:✓ Person added: Person 31073 created
INFO:tools.operator:Advancing to 00:15:00...
...

📁 Scenario Files Created:
   • cairo_scenario_20251201_154830.json (423 bytes)

   Location: /Users/you/cairo_sim_workspace/scenarios
```

## 🔍 Where Everything Is

| Component | Location | Purpose |
|-----------|----------|---------|
| **Scenario JSONs** | `scenarios/*.json` | Generated trip scenarios |
| **Map File** | `abstreet_src/data/system/zz/oneshot/maps/cairo_downtown.bin` | Cairo map data |
| **Scenario (server)** | `abstreet_src/data/system/zz/oneshot/scenarios/cairo_downtown/blank.bin` | Background traffic |
| **Headless Server** | `abstreet_src/target/release/headless` | Simulation engine |
| **LLM Brain** | `backend/brain/workflow.py` | Agent orchestration |
| **Tools** | `backend/tools/*.py` | Deterministic components |

## 🐛 Troubleshooting

### "Port 5000 already in use"
```bash
lsof -ti:5000 | xargs kill -9
```

### "Scenario file not created"
Check logs for `📄 Scenario saved to:` - the file is there!

### "Person outside map bounds"
Use specific buildings/landmarks instead of open spaces:
- ✅ "The Ritz-Carlton Cairo"
- ✅ "Cairo Tower"
- ❌ "Tahrir Square" (too open)

## 📊 System Status

- ✅ Map Import: Downtown Cairo loaded
- ✅ Geocoding: OSMnx working
- ✅ Scenario Building: JSON generation + file saving
- ✅ Server Control: Automatic startup
- ✅ LLM Integration: Groq + Ollama supported
- ⚠️ Full Simulation: Works but slow with 31K+ background trips

## 🎓 Understanding the Code

1. **Entry Point:** `main.py` - CLI interface
2. **Brain:** `backend/brain/workflow.py` - LangGraph workflow
3. **Tools:** `backend/tools/` - Geocoder, Architect, Operator  
4. **Schema:** `schema_notes.md` - A/B Street API documentation
5. **Test:** `test_system.py` - Component verification

## 📝 Next Steps

1. ✅ System creates and saves JSON files
2. ✅ Headless server auto-starts
3. ✅ Simulation runs (but slow with many agents)
4. 🔄 **Optimize:** Create truly blank scenario (0 background trips)
5. 🔄 **Enhance:** Multi-trip scenarios
6. 🔄 **Visualize:** Results display

---

**Created:** December 1, 2025  
**Status:** Fully Operational ✅
