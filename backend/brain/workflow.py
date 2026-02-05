"""
Workflow: LangGraph-based orchestration for Cairo traffic simulation.
Follows strict Neuro-Symbolic architecture.
"""

from typing import TypedDict, Annotated, Sequence, Literal, Any, Dict, List
import operator
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import logging
import os
import json
import uuid

# Tools
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from tools.geographer import Geographer
from tools.architect import Architect
from tools.operator import Operator
from utils.config import DEFAULT_MAP_PROFILE

# Agents
from agents.planner import PlanningAgent, ExecutionPlan
from agents.supervisor import SupervisorAgent
from agents.reflection import ReflectionAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== State Definition =====

class AgentState(TypedDict):
    """State for the traffic simulation agent."""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    user_input: str
    
    # Planning
    execution_plan: ExecutionPlan
    current_step_index: int
    step_results: Dict[int, Any]
    
    # Context
    location_names: Dict[str, str]
    intent_params: Dict[str, Any]  # New: Store pre-extracted parameters

# ===== Tool Definitions =====

def create_tools_list(map_profile=DEFAULT_MAP_PROFILE):
    """Create tool instances and return list of functions."""
    geo = Geographer(map_profile=map_profile)
    arch = Architect()
    op = Operator(map_profile=map_profile)
    
    from langchain.tools import tool

    @tool
    def geocode_location(query: str) -> dict:
        """
        Geocode a location/street name to get lane ID.
        Works with Arabic and English street names.
        """
        try:
            # Try to get Lane ID first (for Arabic streets)
            try:
                endpoint_type, lane_id = geo.get_trip_endpoint_from_street(query)
                return {
                    "query": query, 
                    "lane_id": lane_id, 
                    "type": endpoint_type,
                    "street_name": query  # Preserve original name
                }
            except ValueError as e:
                # Return error with suggestions
                return {"error": str(e), "query": query}
        except Exception as e:
            return {"error": str(e), "query": query}

    @tool
    def build_scenario(
        origin_street: str,
        destination_street: str,
        origin_lane_id: int,
        destination_lane_id: int = None,
        mode: str = "Drive",
        departure_hour: int = 8
    ) -> dict:
        """
        Build A/B Street scenario JSON from street names and lane IDs.
        Uses the exact format required by A/B Street engine.
        """
        try:
            scenario = arch.generate_scenario_from_streets(
                origin_street=origin_street,
                destination_street=destination_street,
                origin_lane_id=origin_lane_id,
                destination_lane_id=destination_lane_id,
                departure_hour=departure_hour,
                departure_minute=0,
                mode=mode,
                purpose="Work",
                save_to_file=True
            )
            return scenario
        except Exception as e:
            return {"error": str(e)}

    @tool
    def run_simulation(
        scenario_json: dict, 
        origin_street: str, 
        destination_street: str,
        mode: str = "drive"
    ) -> dict:
        """
        Run simulation with scenario JSON and get trip estimate.
        Returns distance and time for the trip.
        """
        try:
            # Use the new simulate_trip method which combines scenario + trip estimate
            result = op.simulate_trip(
                scenario_json=scenario_json,
                origin_street=origin_street,
                destination_street=destination_street,
                mode=mode
            )
            return result
        except Exception as e:
            return {"error": str(e)}

    return [geocode_location, build_scenario, run_simulation]

# ===== Nodes =====

def planning_node(state: AgentState, planner: PlanningAgent) -> AgentState:
    """Planning Node (LLM Agent)"""
    logger.info("🧠 Planning Node")
    
    user_input = state["user_input"]
    intent_params = state.get("intent_params", {})
    
    try:
        # Pass intent_params to help planner if available
        context = f"User Intent: {user_input}\nContext: {json.dumps(intent_params)}" if intent_params else user_input
        plan = planner.create_plan(context)
        
        # Ensure location_names is updated from intent_params
        location_names = dict(state.get("location_names", {}))
        if intent_params.get("origin"):
            location_names["origin"] = intent_params["origin"]
        if intent_params.get("destination"):
            location_names["destination"] = intent_params["destination"]
            
        return {**state, "execution_plan": plan, "current_step_index": 0, "step_results": {}, "location_names": location_names}
    except Exception as e:
        logger.error(f"Planning failed: {e}")
        # Return empty plan or handle error
        return state

def plan_executor_node(state: AgentState) -> AgentState:
    """Plan Executor (No Agent, deterministic loop)"""
    idx = state.get("current_step_index", 0)
    logger.info(f"📍 Execution Hub: At step index {idx}")
    return state

def supervisor_node(state: AgentState, supervisor: SupervisorAgent) -> AgentState:
    """Supervisor Node (LLM Agent)"""
    plan = state.get("execution_plan")
    idx = state.get("current_step_index", 0)
    
    if idx < 0 or not plan or idx >= len(plan.steps):
        return state
        
    step = plan.steps[idx]
    logger.info(f"👀 Supervisor processing step {idx+1}: {step.description}")
    
    # FIXED: Pass user_input and intent_params context to help Supervisor
    user_input = state.get("user_input", "")
    intent_params = state.get("intent_params", {})
    context = f"{step.description}\n\nFull User Request: '{user_input}'\nExtracted Params: {json.dumps(intent_params)}"
    
    decision = supervisor.decide_action(context)
    
    logger.info(f"👉 Supervisor Decision: {decision}")
    
    action = decision.get("action")
    tool_name = decision.get("tool_name")
    args = decision.get("arguments", {})
    
    if action == "NO_ACTION":
        # Step requires no tool (e.g. Validation)
        # Verify success? strictly, we just move on.
        return {**state, "step_results": {**state.get("step_results", {}), step.step_id: "Checked"}}
        
    if action == "CALL_TOOL" and tool_name:
        # Map tool name to actual tool usage
        mapped_tool = None
        mapped_args = args
        
        # MAPPING LOGIC
        if tool_name == "Geographer":
            mapped_tool = "geocode_location"
            
            # FIXED: Preserve Arabic street names from user input
            location = args.get("location", "")
            user_input = state.get("user_input", "")
            
            # If Supervisor gave generic location, extract from user_input
            if not location or location in ["origin", "destination", "origin location", "destination location"]:
                # Extract Arabic street names from user input
                import re
                arabic_streets = re.findall(r'شارع [\u0600-\u06FF]+', user_input)
                if arabic_streets:
                    # Use first for origin, second for destination
                    if "origin" in step.description.lower() and len(arabic_streets) > 0:
                        location = arabic_streets[0]
                    elif "destination" in step.description.lower() and len(arabic_streets) > 1:
                        location = arabic_streets[1]
            
            # FIX: Ensure location is always a string, never a list
            if isinstance(location, list):
                location = location[0] if location else ""
            
            mapped_args = {"query": location} if location else {}
                
                
        elif tool_name == "Architect":
            mapped_tool = "build_scenario"
            
            # Look for results from previous steps
            step_results = state.get("step_results", {})
            
            # Try to find Lane IDs first
            lane_ids = []
            coords = []
            
            for res in step_results.values():
                if isinstance(res, dict):
                    if "lane_id" in res:
                        lane_ids.append(res["lane_id"])
                    if "coords" in res:
                        coords.extend(res["coords"])
            
            mapped_args = {
                "mode": args.get("mode", "Drive"),
                "origin_street": state.get("location_names", {}).get("origin", "Origin"),
                "destination_street": state.get("location_names", {}).get("destination", "Destination"),
                "origin_lane_id": lane_ids[0] if len(lane_ids) > 0 else None,
                "destination_lane_id": lane_ids[1] if len(lane_ids) > 1 else None
            }
            
            if len(lane_ids) < 2 and len(coords) >= 4:
                 # Fallback to coords
                mapped_args["start_lat"] = coords[0]
                mapped_args["start_lon"] = coords[1]
                mapped_args["end_lat"] = coords[2]
                mapped_args["end_lon"] = coords[3]
            elif len(lane_ids) < 2:
                logger.warning("Not enough location info (lanes or coords) for Architect.") 
                
        elif tool_name == "Operator":
            mapped_tool = "run_simulation"
            # Needs scenario_json. Find it from Architect results in step_results
            step_results = state.get("step_results", {})
            
            # Find the most recent scenario JSON (from Architect)
            scenario_json = {}
            for result in reversed(list(step_results.values())):
                if isinstance(result, dict) and "scenario_name" in result:
                    scenario_json = result
                    break
            
            mapped_args = {
                "scenario_json": scenario_json,
                "origin_street": state.get("location_names", {}).get("origin"),
                "destination_street": state.get("location_names", {}).get("destination"),
                "mode": args.get("mode", "drive")
            }
            
        # Construct Tool Call
        if mapped_tool:
            msg = AIMessage(
                content="",
                tool_calls=[{
                    "id": str(uuid.uuid4()),
                    "name": mapped_tool,
                    "args": mapped_args
                }]
            )
            return {**state, "messages": list(state["messages"]) + [msg]}
            
    return state # Should not happen if strictly following?

def reflection_node(state: AgentState, reflector: ReflectionAgent) -> AgentState:
    """Reflection Node"""
    logger.info("🤔 Reflection Node")
    plan = state.get("execution_plan")
    results = state.get("step_results", {})
    success = True # Simplified check
    
    response = reflector.reflect(plan, results, success)
    return {**state, "messages": list(state["messages"]) + [AIMessage(content=response)]}

# ===== Edges & Graph =====

def should_continue(state: AgentState) -> Literal["tools", "next_step"]:
    messages = state["messages"]
    if messages and isinstance(messages[-1], AIMessage) and messages[-1].tool_calls:
        return "tools"
    return "next_step"

def after_tools(state: AgentState) -> AgentState:
    """After tools run, update state and increment step counter."""
    messages = state["messages"]
    last_msg = messages[-1]
    
    idx = state["current_step_index"]
    step_results = dict(state.get("step_results", {}))
    
    if isinstance(last_msg, ToolMessage):
        # Save tool result
        try:
            res = json.loads(last_msg.content)
        except:
            res = last_msg.content
        step_results[idx + 1] = res
    
    # Increment step counter to move forward
    new_idx = idx + 1
    logger.info(f"✓ Step {idx+1} done -> moving to step {new_idx+1}")
    
    return {**state, "step_results": step_results, "current_step_index": new_idx}

def check_completion(state: AgentState) -> Literal["supervisor", END]:
    """Check if all steps are complete."""
    idx = state.get("current_step_index", 0)
    plan = state.get("execution_plan")
    if not plan or idx >= len(plan.steps):
        return END  # ✅ End workflow when all steps complete
    return "supervisor"

def create_workflow(llm_provider: str = "google", model: str = "models/gemini-flash-latest", 
                   map_profile: str = DEFAULT_MAP_PROFILE):
    """
    Create LangGraph workflow with map profile support.
    
    Args:
        llm_provider: LLM provider name
        model: Model identifier
        map_profile: Map profile to use
    """
    # Init LLM
    if llm_provider == "ollama":
        llm = ChatOllama(model=model, temperature=0)
    elif llm_provider == "google":
        llm = ChatGoogleGenerativeAI(
            model=model,
            temperature=0,
            convert_system_message_to_human=True  # Gemini doesn't support system messages
        )
    else:
        llm = ChatOpenAI(model=model, temperature=0)
        
    planner = PlanningAgent(llm)
    supervisor = SupervisorAgent(llm)
    # ❌ Removed ReflectionAgent - caused infinite loops
    
    tools = create_tools_list(map_profile=map_profile)
    tool_node = ToolNode(tools)
    
    workflow = StateGraph(AgentState)
    
    workflow.add_node("planning", lambda s: planning_node(s, planner))
    workflow.add_node("plan_executor", plan_executor_node)
    workflow.add_node("supervisor", lambda s: supervisor_node(s, supervisor))
    workflow.add_node("tools", tool_node)
    # ❌ Removed reflection node
    
    workflow.set_entry_point("planning")
    
    workflow.add_edge("planning", "plan_executor")
    
    workflow.add_conditional_edges(
        "plan_executor",
        check_completion,
        {
            "supervisor": "supervisor",
            END: END  # ✅ Explicitly map END to END to terminate workflow
        }
    )
    
    workflow.add_conditional_edges(
        "supervisor",
        should_continue,
        {
            "tools": "tools",
            "next_step": "post_tool" # Go to post_tool to increment index
        }
    )
    
    # Custom edge logic for Tool -> Executor is hard with standard components
    # We need a node that handles the Tool output and updates step_results.
    # We'll use a wrapper node or custom edge. 
    # Let's add a post_tool node.
    workflow.add_node("post_tool", lambda s: after_tools(s))
    workflow.add_edge("tools", "post_tool")
    workflow.add_edge("post_tool", "plan_executor")
    
    return workflow.compile()

class TrafficSimulationAgent:
    def __init__(self, llm_provider="openai", model="gpt-4", map_profile=DEFAULT_MAP_PROFILE):
        self.workflow = create_workflow(llm_provider, model, map_profile)
        
    def run(self, user_input: str, intent_params: dict = None) -> dict:
        initial_state: AgentState = {
            "messages": [HumanMessage(content=user_input)],
            "user_input": user_input,
            "execution_plan": None,
            "current_step_index": 0,
            "step_results": {},
            "location_names": {},
            "intent_params": intent_params or {}
        }
        return self.workflow.invoke(initial_state, {"recursion_limit": 50})
