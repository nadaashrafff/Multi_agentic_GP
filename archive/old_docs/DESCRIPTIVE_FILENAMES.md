# 📝 Descriptive Scenario Filenames - Feature Summary

## ✅ What Changed

### Before:
```
scenarios/
├── cairo_scenario_20251201_143021.json  ❌ (What is this?)
├── cairo_scenario_20251201_143515.json  ❌ (Can't tell what it is)
└── cairo_scenario_20251201_144201.json  ❌ (Need to open to see)
```

### After:
```
scenarios/
├── egyptian_museum_to_cairo_tower_20251201_164500.json  ✅
├── ritz_carlton_to_tahrir_square_20251201_165230.json   ✅
└── downtown_cairo_to_zamalek_20251201_170145.json       ✅
```

## 🔧 How It Works

### 1. **Slugification Function**
Converts location names to URL-friendly format:
```python
"The Ritz-Carlton Cairo" → "ritz_carlton_cairo"
"Egyptian Museum" → "egyptian_museum"
"Tahrir Square" → "tahrir_square"
```

### 2. **Filename Pattern**
```
{origin}_to_{destination}_{timestamp}.json
```

### 3. **Fallback Logic**
If location names aren't provided:
```python
# With names (preferred)
"egyptian_museum_to_cairo_tower_20251201_164500.json"

# Without names (fallback to coordinates)
"loc_30_0461_31_2324_to_loc_30_0507_31_2243_20251201_164500.json"
```

## 📊 Benefits

| Benefit | Description |
|---------|-------------|
| **Easy Identification** | See what the scenario is at a glance |
| **Better Organization** | Group related scenarios together |
| **Search Friendly** | Find scenarios by location name |
| **History Tracking** | Track which routes you've tested |
| **Professional** | Clean, descriptive names |

## 🎯 Usage Examples

### Example 1: Simple Trip
**Input:** "simulate trip from Egyptian Museum to Tahrir Square"  
**File:** `egyptian_museum_to_tahrir_square_20251201_164532.json`

### Example 2: With Mode
**Input:** "plan a walking route from Ritz Carlton to Cairo Tower"  
**File:** `ritz_carlton_cairo_to_cairo_tower_20251201_164621.json`

### Example 3: With Time
**Input:** "create scenario from Downtown to Zamalek at 9 AM"  
**File:** `downtown_to_zamalek_20251201_164702.json`

## 🏗️ Technical Details

### Modified Files:
1. **`backend/tools/architect.py`**
   - Added `origin_name` and `destination_name` parameters
   - Added `slugify()` function for text normalization
   - Updated filename generation logic

2. **`backend/brain/workflow.py`**
   - Added optional parameters to `build_scenario` tool
   - LLM can now pass location names along with coordinates

### Slugify Rules:
- Convert to lowercase
- Remove special characters  
- Replace spaces with underscores
- Limit to 30 characters
- Trim leading/trailing underscores

## 📂 File Naming Convention

```
Format: {origin}_{to}_{destination}_{date}_{time}.json

Components:
- origin: Slugified origin location name
- to: Literal "to" separator  
- destination: Slugified destination location name
- date: YYYYMMDD format
- time: HHMMSS format

Example Breakdown:
egyptian_museum_to_cairo_tower_20251201_164532.json
│               │  │           │        │      
origin          │  destination │        time   
                separator      date            
```

## 🎨 Sidebar Display

The sidebar will now show descriptive names:
```
Scenario History
├─ egyptian_museum_to_cairo_tower
│  Dec 1, 04:45 PM  |  0.4 KB
│
├─ ritz_carlton_to_tahrir_square  
│  Dec 1, 04:52 PM  |  0.4 KB
│
└─ downtown_to_zamalek
   Dec 1, 05:01 PM  |  0.4 KB
```

## 🚀 Future Enhancements

Possible additions:
- [ ] Add mode to filename (`drive_`, `walk_`, etc.)
- [ ] Add duration estimate
- [ ] Custom user-defined names
- [ ] Tagging system
- [ ] Scenario collections/folders

---

**Status:** ✅ IMPLEMENTED  
**Date:** December 1, 2025  
**Impact:** HIGH - Much better UX!
