"""
Planning Agent - Creates execution plans before acting
Implements the Plan-Verify-Execute pattern for agentic behavior
"""

from typing import List, Dict, Any, Optional
from backend.utils.response_parser import extract_text_from_response
from dataclasses import dataclass, asdict
from enum import Enum
from langchain_core.messages import SystemMessage, HumanMessage
import logging
import json
import re
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)


class StepType(Enum):
    """Types of execution steps"""
    GEOCODE = "geocode"
    BUILD_SCENARIO = "build_scenario"
    RUN_SIMULATION = "run_simulation"
    VALIDATE = "validate"
    COMMUNICATE = "communicate"


@dataclass
class PlanStep:
    """A single step in an execution plan"""
    step_id: int
    step_type: StepType
    description: str
    tool_name: str
    parameters: Dict[str, Any]
    expected_output: str
    error_handling: str
    dependencies: List[int]  # IDs of steps that must complete first
    parallel_safe: bool = False  # Can this run in parallel with others?
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.step_id,
            "type": self.step_type.value,
            "description": self.description,
            "tool": self.tool_name,
            "params": self.parameters,
            "expected": self.expected_output,
            "error_handling": self.error_handling,
            "dependencies": self.dependencies,
            "parallel_safe": self.parallel_safe
        }


@dataclass
class ExecutionPlan:
    """Complete execution plan for a task"""
    plan_id: str
    goal: str
    steps: List[PlanStep]
    estimated_duration_seconds: float
    complexity_score: int  # 1-10
    requires_user_approval: bool
    created_at: str
    
    def to_dict(self) -> dict:
        """Convert to dictionary for storage/display"""
        return {
            "plan_id": self.plan_id,
            "goal": self.goal,
            "steps": [step.to_dict() for step in self.steps],
            "estimated_duration": self.estimated_duration_seconds,
            "complexity": self.complexity_score,
            "requires_approval": self.requires_user_approval,
            "created_at": self.created_at
        }


class PlanningAgent:
    """
    LLM-based planning agent that creates execution plans.
    Strictly follows the Planning Node Prompt.
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.system_prompt = self._create_system_prompt()
    
    def _create_system_prompt(self) -> str:
        return """Role: Planning Agent

Your Responsibility

Create a step-by-step execution plan based on user intent.

You MUST:

Output ONLY a numbered plan

Use abstract steps (NOT tool calls)

Never execute anything

Never reference internal code

Never assume tools succeeded

Allowed Output Format (ONLY):
{
  "plan": [
    "Geocode origin location",
    "Geocode destination location",
    "Generate traffic scenario",
    "Run simulation",
    "Analyze results"
  ]
}

Forbidden:

Calling tools

Adding explanations

Skipping validation"""
    
    def create_plan(self, user_request: str, context: Dict[str, Any] = None) -> ExecutionPlan:
        """
        Create an execution plan for a user request.
        
        Args:
            user_request: The user's natural language request
            context: Optional context
        
        Returns:
            ExecutionPlan object
        """
        logger.info(f"🧠 Planning Agent: Creating plan for '{user_request}'")
        
        # Build prompt
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"User Intent: {user_request}")
        ]
        
        # Get plan from LLM
        response = self.llm.invoke(messages)
        
        # Extract text from response (handles dict/list/string formats)
        content_text = extract_text_from_response(response.content)
        plan_json = self._extract_json(content_text)
        
        # Parse into ExecutionPlan
        plan = self._parse_plan(plan_json, user_request)
        
        logger.info(f"✅ Plan created: {len(plan.steps)} steps")
        
        return plan
    
    def _extract_json(self, llm_output: str) -> dict:
        """Extract JSON from LLM output"""
        # Remove markdown code blocks
        clean = llm_output.replace('```json', '').replace('```', '').strip()
        
        # Try to find JSON object structure
        json_match = re.search(r'\{.*\}', clean, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass # Try other methods
        
        # Llama sometimes outputs just the list?
        # Try to find just the list content
        # Note: The prompt asks for {"plan": [...]}.
        
        # Robust fallback: Look for list structure
        try:
            # Maybe the whole thing is valid JSON?
            return json.loads(clean)
        except:
            pass
            
        # If strict parsing fails, create a fallback plan manual parsing
        # (Very simple heuristic for bullet points)
        lines = clean.split('\n')
        steps = []
        for line in lines:
            line = line.strip()
            # numbered list match: "1. Step description" or "- Step"
            match = re.search(r'^(\d+\.|-|\*)\s+(.*)', line)
            if match:
                steps.append(match.group(2))
        
        if steps:
            logger.warning("Falling back to manual line parsing for plan")
            return {"plan": steps}
        
        logger.error(f"Failed to extract JSON from: {llm_output[:200]}")
        raise ValueError("Could not extract valid JSON from LLM output")
    
    def _parse_plan(self, plan_json: dict, original_request: str) -> ExecutionPlan:
        """Parse JSON into ExecutionPlan object"""
        steps = []
        
        raw_steps = plan_json.get("plan", [])
        
        for i, description in enumerate(raw_steps, 1):
            # Create a simple PlanStep
            step = PlanStep(
                step_id=i,
                step_type=StepType.VALIDATE, # Default placeholder
                description=description,
                tool_name="TBD", # To be decided by Supervisor
                parameters={},
                expected_output="",
                error_handling="",
                dependencies=[],
                parallel_safe=False
            )
            steps.append(step)
        
        if not steps:
            raise ValueError("Plan has no valid steps")
        
        return ExecutionPlan(
            plan_id=str(uuid.uuid4()),
            goal=original_request,
            steps=steps,
            estimated_duration_seconds=len(steps) * 2.0,
            complexity_score=1,
            requires_user_approval=False, 
            created_at=datetime.now().isoformat()
        )
    
    def optimize_plan(self, plan: ExecutionPlan) -> ExecutionPlan:
        return plan
    
    def format_plan_for_user(self, plan: ExecutionPlan) -> str:
        """Format plan as human-readable string"""
        lines = [
            f"📋 **Execution Plan**",
            f"",
            f"**Goal:** {plan.goal}",
            f"**Steps:**"
        ]
        
        for i, step in enumerate(plan.steps, 1):
            lines.append(f"{i}. {step.description}")
        
        return "\n".join(lines)
