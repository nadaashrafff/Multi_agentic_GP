"""
Reflection Agent - Analyzes execution trace and produces final response.
"""

from typing import Dict, Any, List
from backend.utils.response_parser import extract_text_from_response
from langchain_core.messages import SystemMessage, HumanMessage
import logging
import json
import re

logger = logging.getLogger(__name__)

class ReflectionAgent:
    """
    LLM-based reflection agent.
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.system_prompt = self._create_system_prompt()
    
    def _create_system_prompt(self) -> str:
        return """Role: Reflection Agent

Your Responsibility

Analyze the completed execution trace and produce the final user response.

You MUST:

Use only tool outputs

Detect failures or partial success

Summarize travel time, distance, and feasibility

Provide user-friendly explanation

Allowed Output:

Natural language summary

Structured result block

Example:
{
  "status": "success",
  "origin": "Al Amal Street",
  "destination": "Al Kawthar Street",
  "estimated_time_minutes": 14,
  "distance_km": 6.2,
  "notes": "Traffic conditions are moderate at this time."
}

Forbidden:

Re-running tools

Changing results

Planning new actions"""
    
    def reflect(self, plan: Any, step_results: Dict[int, Any], success: bool) -> str:
        """
        Reflect on the execution.
        """
        logger.info("🤔 Reflection Agent: Analyzing execution...")
        
        if not plan:
            return "❌ **Planning Failed**: I was unable to create an execution plan for your request. Please try rephrasing or check the system logs."
        
        # Prepare context
        trace = f"Plan Goal: {plan.goal}\n\nExecution Trace:\n"
        for step in plan.steps:
            result = step_results.get(step.step_id, "Not executed")
            trace += f"- Step {step.step_id} ({step.description}): {result}\n"
        
        trace += f"\nOverall Success: {success}"
        
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=trace)
        ]
        
        response = self.llm.invoke(messages)
        # Extract text from response (handles dict/list/string formats)
        return extract_text_from_response(response.content)
