# 🚀 Running the Multi-Agent System on the Web UI

## Quick Start Guide

### Step 1: Start the Flask Server

```bash
cd /Users/nadaashraf/Desktop/NLP_Project/cairo_sim_workspace
source venv/bin/activate
python app.py
```

Expected output:
```
============================================================
🚦 Cairo Traffic Simulation Chatbot
============================================================
🧠 LLM: ollama/llama3.2
📁 Scenarios: /Users/nadaashraf/Desktop/NLP_Project/cairo_sim_workspace/scenarios
🌐 Starting server...
============================================================

 * Running on http://127.0.0.1:8000
```

### Step 2: Open Your Browser

Navigate to: **http://localhost:8000**

### Step 3: Try the Multi-Agent System!

## 💬 Example Interactions

### Example 1: Simple Simulation (Auto-Approved)

**You type:**
```
Simulate a trip from Egyptian Museum to Cairo Tower
```

**What happens behind the scenes:**
1. ✅ Conversational Agent detects "simulate" intent
2. ✅ Planning Agent creates 4-step execution plan
3. ✅ Plan complexity = 2/10 (simple) → Auto-approved
4. ✅ Executor runs steps: geocode origin, geocode dest, build scenario, simulate
5. ✅ Reflection analyzes execution
6. ✅ Returns scenario file + plan details

**What you see:**
```
✅ Perfect! I've created your traffic scenario.

🗺️ Route: Egyptian Museum → Cairo Tower
🚗 Mode: Drive
⏰ Departure: 8:00

📄 File: egyptian_museum_to_cairo_tower_20251202_143944.json
💾 Size: 0.4 KB

📋 Execution Plan:
• Goal: Simulate a trip from Egyptian Museum to Cairo Tower
• Steps Completed: 4
• Duration: ~6.0s
• Complexity: 2/10

✨ Next steps:
• View the JSON in the panel on the right
• Download it from the scenario history
• Use it with A/B Street for simulation
```

---

### Example 2: General Chat (No Workflow)

**You type:**
```
Hi! What can you do?
```

**What happens:**
1. ✅ Conversational Agent detects "chat" intent
2. ✅ Responds immediately (NO planning, NO workflow)

**What you see:**
```
Hello! I'm Cairo Traffic AI. I can help you create realistic traffic scenarios for Cairo!

Just tell me:
• Where you want to start (e.g., "Egyptian Museum")
• Where you want to go (e.g., "Cairo Tower")
• Optional: time and mode (car/walk/bike)

Example: "Simulate a trip from The Ritz-Carlton Cairo to Cairo Tower at 9 AM"

Try it now!
```

---

### Example 3: Missing Information (Clarification)

**You type:**
```
I want to go to Cairo Tower
```

**What happens:**
1. ✅ Conversational Agent detects only destination
2. ✅ Asks for missing origin

**What you see:**
```
Great choice! Where would you like to start from? 
For example: Egyptian Museum, Tahrir Square, The Ritz-Carlton Cairo, etc.
```

---

## 🎨 UI Features

### 1. **Chat Interface**
- Real-time conversation
- Markdown formatting
- Auto-scroll to latest message

### 2. **Scenario Panel** (Right Side)
- Live JSON viewer
- Syntax highlighting
- Download button

### 3. **Scenario History** (Left Sidebar)
- All generated scenarios
- Click to view
- Descriptive filenames

---

## 🧠 What's Different with Multi-Agent System

### Before (Old System):
```
User: "Simulate A to B"
   ↓
Direct tool execution
   ↓
JSON file created
   ↓
Done
```

### After (New Multi-Agent System):
```
User: "Simulate A to B"
   ↓
Planning Agent: Creates 4-step plan
   ↓
Checks complexity: Simple? → Auto-approve
                   Complex? → Ask user
   ↓
Executor: Runs step 1 (geocode origin)
          Runs step 2 (geocode destination)
          Runs step 3 (build scenario)
          Runs step 4 (simulate)
   ↓
Reflection: Analyzes execution
   ↓
Returns: Scenario + Plan + Reflection
   ↓
Done (with full transparency!)
```

You'll see the execution plan details in the response!

---

## 📊 What You'll See in the Response

When you request a simulation, the bot will show:

### Standard Info:
- ✅ Route (origin → destination)
- ✅ Mode (Drive/Walk/Bike)
- ✅ Departure time
- ✅ File name and size

### NEW: Execution Plan Info:
- 📋 **Goal** - What it accomplished
- 📋 **Steps Completed** - How many steps executed
- 📋 **Duration** - How long it took
- 📋 **Complexity** - Plan complexity score (1-10)

This shows the **agentic planning** in action!

---

## 🔍 Behind the Scenes (What's Running)

When you make a request:

1. **Flask** receives your message
2. **Conversational Agent** analyzes intent
3. If "simulate":
   - **Planning Agent** creates execution plan
   - **Plan Executor** runs steps sequentially
   - **Supervisor** calls appropriate tools
   - **Tools** (Geographer, Architect, Operator) execute
   - **Reflection** analyzes results
4. **Flask** formats response with plan details
5. **Frontend** displays beautiful UI

All of this happens in **~6-10 seconds** for a simple trip!

---

## 🎯 Testing the Planning Agent

### Test 1: Simple Plan (Auto-Approve)
```
"Simulate trip from Ritz to Cairo Tower"
```
**Expected:** 4 steps, complexity 2, auto-approved

### Test 2: Complex Plan (Would Need Approval)
To test approval system, you'd need a request that generates 7+ complexity score.
The LLM determines this based on:
- Number of steps (>5)
- Estimated duration (>10s)
- Dependencies complexity

### Test 3: Natural Language
```
"I want to plan a walking route from Egyptian Museum to Tahrir Square at 3 PM"
```
**Expected:** Mode=Walk, Departure=15:00, plan shows all details

---

## 🐛 Troubleshooting

### Issue: "Agent not initializing"
**Solution:** Make sure Ollama is running:
```bash
ollama serve
```

### Issue: "No scenarios showing"
**Solution:** Check scenarios directory exists:
```bash
ls scenarios/
```

### Issue: "Planning agent not working"
**Solution:** Check logs:
```bash
tail -f app.log
```
Look for: `🧠 Entering Planning Phase`

---

## ✨ Tips for Best Results

1. **Be specific:** "Egyptian Museum" is better than "museum"
2. **Use landmarks:** Well-known Cairo locations work best
3. **Watch the plan:** The bot will show you its execution plan
4. **Try different modes:** Drive, Walk, Bike all work
5. **Specify time:** "at 9 AM" or "at 15:00"

---

## 🎉 Enjoy Your Multi-Agent System!

You now have a **truly agentic traffic simulation chatbot** with:
- ✅ Autonomous planning
- ✅ Transparent execution
- ✅ Beautiful web interface
- ✅ Real-time feedback

**Have fun experimenting!** 🚀
