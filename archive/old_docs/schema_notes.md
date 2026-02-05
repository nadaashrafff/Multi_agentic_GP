# A/B Street Schema & API Documentation
*Extracted from Rust source code on 2025-12-01*

---

## 📋 Data Schema (from `synthpop/src/external.rs`)

### `ExternalPerson`
**Source:** Line 13 of `synthpop/src/external.rs`

```rust
pub struct ExternalPerson {
    pub trips: Vec<ExternalTrip>,
}
```

**JSON Format:**
```json
{
  "trips": [/* array of ExternalTrip objects */]
}
```

---

### `ExternalTrip`
**Source:** Line 18 of `synthpop/src/external.rs`

```rust
pub struct ExternalTrip {
    pub departure: Time,
    pub origin: ExternalTripEndpoint,
    pub destination: ExternalTripEndpoint,
    pub mode: TripMode,
    pub purpose: TripPurpose,
}
```

**Field Details:**
- `departure` → Time (format: see Time::parse in A/B Street, e.g., "09:30:00")
- `origin` → ExternalTripEndpoint (see below)
- `destination` → ExternalTripEndpoint (see below)
- `mode` → TripMode (enum: e.g., "Drive", "Walk", "Bike", "Transit")
- `purpose` → TripPurpose (enum: e.g., "Shopping", "Work", "Recreation")

---

### `ExternalTripEndpoint`
**Source:** Line 27 of `synthpop/src/external.rs`

```rust
pub enum ExternalTripEndpoint {
    TripEndpoint(TripEndpoint),
    Position(LonLat),
}
```

**Usage:**
- **Preferred:** Use `{"Position": {"longitude": x, "latitude": y}}`
- **Alternative:** Use `{"TripEndpoint": ...}` for specific buildings/borders

**Important Snapping Behavior (from import logic):**
- Points **within map boundary**: Snapped to nearest building within 100m
- Points **outside map boundary**: Snapped to nearest border intersection (by Euclidean distance)
- **Failure case**: Point is inside map but >100m from any building

---

## 🌐 Headless API Endpoints (from `headless/src/main.rs`)

### Server Startup
```bash
cd headless
cargo run -- --port=1234 --ip=127.0.0.1
```

---

### Simulation Control

#### `/sim/reset`
- **Method:** GET
- **Response:** `"sim reloaded"`
- **Description:** Reset simulation to initial state

#### `/sim/load`
- **Method:** POST
- **Body:** 
  ```json
  {
    "scenario": "/path/to/scenario.bin",
    "modifiers": [],
    "edits": null
  }
  ```
- **Response:** `"flags changed and sim reloaded"`

#### `/sim/load-blank`
- **Method:** GET
- **Parameters:** `?map=/path/to/map.bin`
- **Response:** `"map changed, blank simulation"`

#### `/sim/get-time`
- **Method:** GET
- **Response:** `"00:00:00.0"` (current simulation time)

#### `/sim/goto-time`
- **Method:** GET
- **Parameters:** `?t=01:01:00`
- **Response:** `"it's now 01:01:00"`
- **Error:** Returns 400 if time is in the past

#### `/sim/new-person` ⚠️ **KEY ENDPOINT**
- **Method:** POST
- **Body:** `ExternalPerson` JSON (see schema above)
- **Response:** `"PersonID(...) created"`
- **Validation:** 
  - All trip departure times must be >= current simulation time
  - Coordinates must be valid (within map or snappable to border)
- **Example:**
  ```json
  {
    "trips": [{
      "departure": "08:00:00",
      "origin": {"Position": {"longitude": 31.123, "latitude": 30.456}},
      "destination": {"Position": {"longitude": 31.234, "latitude": 30.567}},
      "mode": "Drive",
      "purpose": "Work"
    }]
  }
  ```

---

### Traffic Signals

#### `/traffic-signals/get`
- **Parameters:** `?id=<IntersectionID>`
- **Response:** JSON of ControlTrafficSignal

#### `/traffic-signals/set`
- **Method:** POST
- **Body:** ControlTrafficSignal JSON

#### `/traffic-signals/get-delays`
- **Parameters:** `?id=<IntersectionID>&t1=<Time>&t2=<Time>`
- **Response:** Delay data per movement direction

#### `/traffic-signals/get-cumulative-thruput`
- **Parameters:** `?id=<IntersectionID>`
- **Response:** Throughput data per movement direction

#### `/traffic-signals/get-all-current-state`
- **Response:** Current state of all traffic signals in the map

---

### Data Querying

#### `/data/get-finished-trips`
- **Response:** Array of finished trips with duration, distance, mode

#### `/data/get-agent-positions`
- **Response:** Current GPS positions of all active agents (vehicles, pedestrians)

#### `/data/get-road-thruput`
- **Response:** Throughput counts per road, agent type, and hour

#### `/data/get-blocked-by-graph`
- **Response:** Agents currently blocked/delayed and the causes

#### `/data/trip-time-lower-bound`
- **Parameters:** `?id=<TripID>`
- **Response:** Lower bound for trip time (seconds)

#### `/data/all-trip-time-lower-bounds`
- **Response:** Map of all TripIDs to their lower bounds

---

### Map Queries

#### `/map/get-edits`
- **Response:** Current map edits in PermanentMapEdits format

#### `/map/get-edit-road-command`
- **Parameters:** `?id=<RoadID>`
- **Response:** Template command for editing a road

#### `/map/get-intersection-geometry`
- **Parameters:** `?id=<IntersectionID>`
- **Response:** GeoJSON of intersection geometry

#### `/map/get-all-geometry`
- **Response:** GeoJSON of entire map

#### `/map/get-nearest-road`
- **Parameters:** `?lon=<longitude>&lat=<latitude>&threshold_meters=<distance>`
- **Response:** Nearest RoadID, or error if none within threshold

---

## 🔑 Key Findings for Implementation

### ✅ What We Know:
1. **No `ExternalScenario` struct exists** - Use `Vec<ExternalPerson>` directly
2. **Primary endpoint:** `/sim/new-person` accepts a single `ExternalPerson`
3. **Field name is `departure`**, not `depart_time` or `start_time`
4. **Coordinate format:** `{"Position": {"longitude": x, "latitude": y}}`

### ⚠️ Critical Constraints:
1. **100m snapping rule**: If a point is inside the map but >100m from any building, it will fail
2. **Time validation**: Cannot add trips with departure times before current sim time
3. **Error handling**: The API uses `skip_problems=false` by default, so invalid coordinates will cause hard failures

### 🎯 Recommended Approach:
1. Always geocode to specific addresses/POIs, not arbitrary points
2. Fallback strategy: If geocoding fails, try nearby landmarks
3. Error recovery: Parse coordinate errors and retry with adjusted locations
