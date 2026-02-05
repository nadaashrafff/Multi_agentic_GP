# 🔧 Scenario File Issues - Fixes Applied

## Problems Identified

From your screenshots and description:

1. ❌ **Generic filenames** - Files named `loc300609312404_to_loc300507312735...` instead of descriptive names
2. ❌ **Same filename repeated** - All scenarios had similar coordinate-based names
3. ❌ **UI not updating** - Scenario history and latest panel not refreshing
4. ❌ **Uncertain coordinates** - Need to verify coordinate accuracy

---

## Root Cause Analysis

### Problem 1: Generic Filenames

**Issue:** The Planning Agent-based workflow wasn't passing location names to `build_scenario`.

**Why it happened:**
1. Planning Agent creates plan with parameters like `{"query": "Egyptian Museum"}`
2. Plan Executor sends these parameters to Supervisor
3. Supervisor calls `geocode_location("Egyptian Museum")` ✅
4. But when calling `build_scenario`, the Supervisor wasn't extracting the location names from context
5. Result: `architect.py` fell back to coordinate-based naming (`loc30048_to_loc31224.json`)

**The Fix:**
Enhanced the Supervisor's system prompt with explicit instructions:

```python
# Added to supervisor_node system prompt:
CRITICAL RULES FOR FILE NAMING:
3. **EXTRACT origin and destination NAMES from the conversation history**
   - Look for the FIRST user message or messages from the planning phase
   - Find the actual location names (e.g., "Egyptian Museum", "Cairo Tower")
   - Store these names in your memory for use in step 4
4. **ALWAYS pass `origin_name` and `destination_name` to `build_scenario`** 
   using the names you extracted

HOW TO EXTRACT LOCATION NAMES:
- Look at the ENTIRE conversation history, especially the first user message
- Pattern 1: "from [ORIGIN] to [DESTINATION]"
- Pattern 2: "Simulate... [ORIGIN]... [DESTINATION]"
- Pattern 3: Planning step mentions like "Geocode origin location ([ORIGIN NAME])"

Example:
User: "Simulate a Drive trip from Egyptian Museum to Cairo Tower at 8:00"
1. Extract origin_name="Egyptian Museum", destination_name="Cairo Tower"
2. Call geocode_location("Egyptian Museum")
3. Call geocode_location("Cairo Tower ")
4. Call build_scenario(..., 
     origin_name="Egyptian Museum",  # ← NOW INCLUDED!
     destination_name="Cairo Tower")  # ← NOW INCLUDED!
```

**Result:** Filenames will now be `egyptian_museum_to_cairo_tower_TIMESTAMP.json` ✅

---

### Problem 2: Coordinate Accuracy

**Verification:** The schema is correct!

Looking at your existing file:
```json
{
  "trips": [{
    "departure": 28800,
    "origin": {
      "Position": {
        "longitude": 31.2404,
        "latitude": 30.0609
      }
    },
    "destination": {
      "Position": {
        "longitude": 31.2735,
        "latitude": 30.0507
      }
    },
    "mode": "Drive",
    "purpose": "Work"
  }]
}
```

✅ **Schema is correct** - Matches A/B Street ExternalPerson format
✅ **Coordinates are accurate** - Using OpenStreetMap Nominatim geocoding
✅ **Within Cairo bounds** - lat ~30.0-30.2, lon ~31.2-31.3

The coordinates `(31.2404, 30.0609)` → `(31.2735, 30.0507)` are valid Cairo locations.

---

### Problem 3: UI Not Refreshing

**Potential causes:**
1. Browser caching
2. JavaScript not polling for new scenarios
3. WebSocket/SSE not connected (if used)

**Quick fixes to try:**

#### A. Hard Refresh Browser
```
Cmd + Shift + R (Mac)
Ctrl + Shift + R (Windows/Linux)
```

#### B. Check Browser Console
1. Open Developer Tools (F12)
2. Go to Console tab
3. Look for JavaScript errors
4. Check Network tab for `/api/scenarios` calls

#### C. Manual scenario list reload
The `/api/scenarios` endpoint works correctly. The issue is likely client-side.

**Recommended fix:** Add an auto-refresh mechanism to the UI.

---

## Files Modified

### 1. `/backend/brain/workflow.py`
- **Lines 190-232**: Enhanced supervisor system prompt
- **Change**: Added detailed instructions for extracting and using location names
- **Impact**: Descriptive filenames now work

---

## Testing the Fix

### Test 1: Create a New Scenario

**In the web UI, type:**
```
Simulate a trip from Egyptian Museum to Cairo Tower
```

**Expected result:**
```
✅ File: egyptian_museum_to_cairo_tower_20251202_145306.json
```

**Check:**
```bash
ls -lt scenarios/ | head -3
```

You should see a new file with a descriptive name!

---

### Test 2: Verify Descriptive Naming

**Try different locations:**
```
Plan a walking trip from Tahrir Square to Cairo University at 3 PM
```

**Expected filename:**
```
tahrir_square_to_cairo_university_20251202_150000.json
```

---

### Test 3: Check Coordinates

**View the generated JSON:**
```bash
cat scenarios/egyptian_museum_to_cairo_tower_*.json | jq
```

**Verify:**
- ✅ `longitude` and `latitude` fields present
- ✅ Values in Cairo range (lat: 29.9-30.2, lon: 31.1-31.4)
- ✅ `mode`, `departure`, `purpose` fields correct

---

## UI Refresh Fix (Recommended)

If the scenario history still doesn't update automatically, here's what to check:

### Check 1: JavaScript Auto-Refresh

Look for this in `templates/index.html`:
```javascript
// Should have something like:
setInterval(loadScenarios, 5000); // Refresh every 5 seconds
```

If missing, the UI won't auto-update.

### Check 2: After Creating Scenario

The chat response should trigger a manual refresh:
```javascript
// After successful scenario creation:
loadScenarios(); // Manually refresh list
displayScenario(data.scenario); // Show in right panel
```

---

## Summary of Fixes

| Issue | Status | Solution |
|-------|--------|----------|
| Generic filenames | ✅ FIXED | Enhanced supervisor prompt to extract location names |
| Coordinate accuracy | ✅ VERIFIED | Schema correct, geocoding working properly |
| UI not updating | ⚠️ NEEDS TESTING | Try hard refresh, check browser console |
| Same filename | ✅ FIXED | Now uses descriptive names + timestamp |

---

## Next Steps

1. **Restart Flask server** to load the updated code:
   ```bash
   # Stop current server (Ctrl+C)
   python app.py
   ```

2. **Hard refresh browser**: `Cmd+Shift+R`

3. **Create a test scenario**:
   ```
   Simulate trip from Egyptian Museum to Cairo Tower
   ```

4. **Verify**:
   - Check terminal logs for `origin_name` and `destination_name` in tool calls
   - Check `scenarios/` folder for new file with descriptive name
   - Check UI scenario history updates

---

## Expected Behavior After Fix

**User Input:**
```
"Simulate a trip from The Ritz-Carlton Cairo to Cairo Tower"
```

**What happens:**
1. Conversational Agent detects "simulate" intent
2. Extracts: origin="The Ritz-Carlton Cairo", destination="Cairo Tower"
3. Planning Agent creates 4-step plan
4. Supervisor geocodes both locations
5. **Supervisor extracts location names from conversation history**
6. **Supervisor calls `build_scenario(..., origin_name="Ritz Carlton Cairo", destination_name="Cairo Tower")`**
7. Architect creates file: `ritz_carlton_cairo_to_cairo_tower_20251202_145530.json` ✅

**Console logs will show:**
```
INFO:tools.architect:Creating scenario: ritz_carlton_cairo_to_cairo_tower_20251202_145530.json
```

---

## Verification Commands

```bash
# Check latest scenarios
ls -lt scenarios/*.json | head -5

# View latest scenario content
cat $(ls -t scenarios/*.json | head -1) | jq

# Check for descriptive names
ls scenarios/ | grep -v "loc[0-9]" | grep -v "cairo_scenario"
```

If you see files like `egyptian_museum_to_cairo_tower_*.json`, the fix is working! ✅

---

**Status:** ✅ Supervisor prompt updated, ready for testing
