# 🐛 CRITICAL BUG ANALYSIS

## THE ROOT CAUSE - DOUBLE EDGE DEFINITION

### Location: `backend/brain/workflow.py` lines 568-592

```python
# Line 568-569: UNCONDITIONAL edge (defined FIRST)
# Plan executor -> supervisor (to execute current step)
workflow.add_edge("plan_executor", "supervisor")  ← THIS RUNS!

# Line 571-579: Supervisor routing
workflow.add_conditional_edges(
    "supervisor",
    should_continue,
    {
        "tools": "tools",
        "end": "plan_executor"  # Goes back to executor
    }
)

# Line 581-582: Tools back to executor
workflow.add_edge("tools", "plan_executor")

# Line 585-592: CONDITIONAL edge (defined SECOND)
# Plan executor can route to reflection when done
workflow.add_conditional_edges(
    "plan_executor",  ← NEVER EXECUTES!
    lambda state: "reflect" if state.get("current_step_index") == -1 else "execute",
    {
        "execute": "supervisor",
        "reflect": "reflection"
    }
)
```

### THE BUG:

**LangGraph only uses the FIRST edge definition for each source node!**

Since we defined an unconditional edge first (line 569), the conditional edge (line 585-592) is **IGNORED**!

### WHAT HAPPENS:

```
Flow:
1. planning → plan_executor (index=0)
2. plan_executor → supervisor (ALWAYS via line 569)
3. supervisor → tools OR supervisor → plan_executor
4. tools → plan_executor
5. plan_executor → supervisor (AGAIN via line 569)
6. INFINITE LOOP! Never reaches reflection!
```

### SECOND BUG:

Even if the routing worked, `plan_executor_node` doesn't increment `current_step_index`!

```python
# Line 406-409: Returns state WITHOUT incrementing!
return {
    **state,
    "messages": list(state["messages"]) + [step_message]
    # WHERE IS: "current_step_index": current_idx + 1  ???
}
```

### THE RESULT:

- Plan executor gets stuck on step 0
- Never actually executes ANY tools properly
- Workflow exits early or times out
- app.py sees no new scenario file
- Returns the latest existing file (the old one from Dec 1)

---

## WHY THE SAME FILE KEEPS SHOWING:

In `app.py` line 140-155:

```python
# After workflow runs
scenarios_dir = Path(__file__).parent / "scenarios"
scenario_files = sorted(scenarios_dir.glob("*.json"), reverse=True)

if scenario_files:
    latest_file = scenario_files[0]  ← Gets FIRST (most recent)
    # But NO NEW FILE was created!
    # So this is the OLD file from Dec 1!
```

---

## THE FIX:

### Fix 1: Remove Duplicate Edge Definition

DELETE line 569 (the unconditional edge)

### Fix 2: Increment current_step_index

In `plan_executor_node`, change line 406-409 to:

```python
return {
    **state,
    "current_step_index": current_idx + 1,  ← ADD THIS!
    "messages": list(state["messages"]) + [step_message]
}
```

### Fix 3: Proper Tool Execution Tracking

After each tool execution, we need to actually USE the results!

---

## SEVERITY: 🔴 CRITICAL

- **Breaking:** Yes - workflow doesn't work at all
- **Impact:** 100% of simulation requests fail silently
- **Data Loss:** No, but creates terrible UX
- **Priority:** P0 - Deploy fix immediately

---

## HOW THIS WASN'T CAUGHT:

The test in `test_agentic_system.py` only checked if a plan was created, not if it was EXECUTED!

```python
# test_agentic_system.py line 177:
if "execution_plan" in result:
    plan = result["execution_plan"]
    print(f"\n✅ Plan created: {plan.goal}")  ← Only checks PLAN exists!
    # Didn't check if scenario_json was created!
```

We need better integration tests!
