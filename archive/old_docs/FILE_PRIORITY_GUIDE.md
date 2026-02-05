# 🔑 Quick Reference: Most Important Files

## Python Files (Priority Order)

### 🥇 **1. `app.py` (321 lines)**
**Role:** Main Flask application - Entry point for all user requests

**Key Functions:**
- `chat()` - Main API endpoint that orchestrates everything
- Uses Conversational Agent for intent detection
- **CRITICAL FIX:** Direct tool calling to preserve location names (lines 132-161)

**Why Critical:**
- Routes between chat and simulation modes
- Manages entire request/response lifecycle
- Implements workaround for LLM location name loss

**Start Here** to understand overall system flow

---

### 🥈 **2. `backend/brain/workflow.py` (732 lines)**
**Role:** LangGraph multi-agent orchestration engine

**Key Components:**
- `AgentState` - Shared state across all agents
- `planning_node()` - Creates execution plans
- `plan_executor_node()` - Manages step-by-step execution  
- `supervisor_node()` - LLM-based tool router
- `reflection_node()` - Analyzes results
- `create_workflow()` - Builds LangGraph state machine

**Why Critical:**
- **THE BRAIN** of the multi-agent system
- Implements LangGraph state machine
- Autonomous planning and reflection
- Conditional routing logic

**Read This Second** to understand multi-agent architecture

---

### 🥉 **3. `backend/conversational.py` (192 lines)**
**Role:** NLP intent detection and parameter extraction

**Key Class:**
```python
class ConversationalAgent:
    def analyze_message(user_message) -> dict:
        """
        Returns:
        {
            "intent": "chat" or "simulate",
            "response": "..." (if chat),
            "parameters": {...} (if simulate)
        }
        """
```

**Why Critical:**
- **FIRST GATE** - decides chat vs. simulate
- NLP intent classification
- Extracts origin, destination, time, mode
- Enforces "both locations required" rule

**Read This Third** to understand NLP pipeline

---

### 4. `backend/tools/geographer.py` (165 lines)
**Role:** Geocoding service (NLP → GPS coordinates)

**Key Method:**
```python
def get_lat_lon(query: str) -> Tuple[float, float]:
    """
    "Egyptian Museum" → (30.0478, 31.2336)
    """
```

**Why Important:**
- Converts natural language to coordinates
- Cairo-aware (adds "Cairo, Egypt" context)
- Validates coordinates within Cairo bounds
- Uses Nominatim API

---

### 5. `backend/tools/architect.py` (323 lines)
**Role:** A/B Street scenario JSON generator

**Key Method:**
```python
def generate_scenario(
    start_lat, start_lon, end_lat, end_lon,
    origin_name=None,          # For filenames
    destination_name=None
) -> Dict[str, Any]:
    """
    Creates ExternalPerson JSON matching A/B Street schema
    Saves to scenarios/ with descriptive filename
    """
```

**Why Important:**
- **Schema-compliant** JSON generation
- **Descriptive file naming** (e.g., `egyptian_museum_to_cairo_tower.json`)
- Automatic validation
- File saving to `scenarios/` directory

---

### 6. `backend/tools/operator.py` (390 lines)
**Role:** A/B Street server manager and simulation executor

**Key Methods:**
```python
def start_server() -> bool:
    """Launch headless A/B Street server"""

def run_simulation(person_scenario, duration_hours=1):
    """
    1. Reset simulation
    2. Add person
    3. Advance time
    4. Collect results
    """
```

**Why Important:**
- Subprocess lifecycle management
- HTTP API client for simulation
- Results collection
- Server health checks

---

### 7. `backend/agents/planner.py` (315 lines)
**Role:** Autonomous planning agent (LLM-based)

**Key Classes:**
```python
@dataclass
class PlanStep:
    step_id: int
    tool_name: str
    parameters: dict
    dependencies: List[int]
    parallel_safe: bool

@dataclass
class ExecutionPlan:
    goal: str
    steps: List[PlanStep]
    complexity_score: int
    requires_user_approval: bool
```

**Why Important:**
- **Thinks before acting** - creates strategies
- Identifies parallel execution opportunities
- Determines if user approval needed
- LLM-based reasoning for plan creation

---

### 8. `backend/agents/communication.py` (166 lines)
**Role:** Inter-agent messaging protocol

**Key Classes:**
```python
class MessageType(Enum):
    REQUEST, RESPONSE, QUESTION, ANSWER, NOTIFICATION, ERROR

class MessageRouter:
    def send_message(message: AgentMessage)
    def subscribe(agent_name, topic)
    def publish(topic, message)
```

**Why Important:**
- Enables **peer-to-peer** agent communication
- Message threading for conversations
- Pub/sub pattern for events
- Foundation for future agent collaboration

---

## File Priority Summary

| Priority | File | Lines | Role | Read Order |
|----------|------|-------|------|------------|
| 🔴 **CRITICAL** | `app.py` | 321 | Main application | **1st** |
| 🔴 **CRITICAL** | `backend/brain/workflow.py` | 732 | LangGraph engine | **2nd** |
| 🔴 **CRITICAL** | `backend/conversational.py` | 192 | NLP intent | **3rd** |
| 🟡 **IMPORTANT** | `backend/tools/geographer.py` | 165 | Geocoding | 4th |
| 🟡 **IMPORTANT** | `backend/tools/architect.py` | 323 | JSON generation | 5th |
| 🟡 **IMPORTANT** | `backend/tools/operator.py` | 390 | Simulation runner | 6th |
| 🟡 **IMPORTANT** | `backend/agents/planner.py` | 315 | Planning agent | 7th |
| 🟡 **IMPORTANT** | `backend/agents/communication.py` | 166 | Agent messaging | 8th |

**Total:** 2,604 lines of core Python code

---

## Quick Start for Professor Review

### 1. **Understand Overall Flow**
Read: `app.py` → Focus on `chat()` function (lines 65-243)

### 2. **See Multi-Agent Architecture**  
Read: `backend/brain/workflow.py` → Focus on:
- `AgentState` (lines 37-60)
- `create_workflow()` (lines 509-621)
- Node functions (planning, executor, supervisor, reflection)

### 3. **Understand NLP**
Read: `backend/conversational.py` → Focus on:
- System prompt (lines 30-77)
- `analyze_message()` (lines 79-153)

### 4. **See How Tools Work**
Skim: `backend/tools/*.py` to understand geocoding, JSON generation, simulation

---

## Most Interesting Code Sections

### 1. **Intent Detection (conversational.py:111-138)**
Shows LLM extracting structured data from natural language

### 2. **LangGraph Workflow (workflow.py:509-621)**
Complete state machine with conditional routing

### 3. **Planning Agent Prompt (planner.py:90-188)**
LLM prompt engineering for autonomous planning

### 4. **Descriptive Filename Generation (architect.py:205-233)**
Text slugification and intelligent naming

### 5. **Critical Fix for Location Names (app.py:132-161)**
Workaround for LLM not preserving data

---

## Architecture at a Glance

```
User Input
    ↓
app.py (Flask)
    ↓
conversational.py (Intent Detection)
    ↓
    ├─→ Chat → Direct Response
    └─→ Simulate → workflow.py (LangGraph)
                      ↓
                   Planning Agent (planner.py)
                      ↓
                   Plan Executor
                      ↓
                   Supervisor → Tools
                                 ├─ geographer.py
                                 ├─ architect.py
                                 └─ operator.py
                      ↓
                   Reflection Agent
                      ↓
                   Final Response
```

---

## Key Design Patterns

1. **Two-Tier NLP**: Conversational agent (tier 1) filters to LangGraph (tier 2)
2. **Plan-Execute-Reflect**: Agentic pattern with planning, execution, analysis
3. **State Machine**: LangGraph manages complex workflow routing
4. **Direct Tool Calling**: Bypass LLM when data preservation is critical
5. **Descriptive Naming**: Use actual location names, not coordinates

---

**Use This Document** as a quick reference when explaining the system to your professor!
