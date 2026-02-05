"""
Supervisor Agent - Decides which tool to call for a plan step.
"""

from typing import Dict, Any, Optional
from backend.utils.response_parser import extract_text_from_response
from langchain_core.messages import SystemMessage, HumanMessage
import logging
import json
import re

logger = logging.getLogger(__name__)

class SupervisorAgent:
    """
    LLM-based supervisor agent that translates plan steps into tool calls.
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.system_prompt = self._create_system_prompt()
    
    def _create_system_prompt(self) -> str:
        return """Role: Supervisor Agent

Your Responsibility

Translate ONE plan step into the correct deterministic tool call.

You MUST:

Look ONLY at current_step

Decide which tool to invoke

NEVER fabricate results

NEVER summarize

NEVER plan ahead

🚨 CRITICAL: PRESERVE ARABIC TEXT EXACTLY 🚨

If you see Arabic street names (شارع الامل, شارع الكوثر):
- DO NOT transliterate to English ("Al Amal Street" ❌)  
- PRESERVE Arabic EXACTLY (شارع الامل ✅)

Example WRONG:  {"location": "Al Amal Street"}  ❌
Example CORRECT: {"location": "شارع الامل"}  ✅

Mapping Rules (STRICT)
Plan Step	Tool
Validate origin and destination	No tool (state check only)
Geocode origin	Geographer
Geocode destination	Geographer
Generate simulation scenario	Architect
Run traffic simulation	Operator
Summarize results	NONE → pass to Reflection

Allowed Output Format:
{
  "action": "CALL_TOOL",
  "tool_name": "Geographer",
  "arguments": {
    "location": "Al Amal Street"
  }
}


OR (if no tool needed):

{
  "action": "NO_ACTION"
}

Forbidden:

Explaining results

Planning future steps

Calling multiple tools

Calling tools out of order"""
    
    def decide_action(self, step_description: str) -> dict:
        """
        Decide the action for a given plan step.
        """
        logger.info(f"🤖 Supervisor: Deciding action for step '{step_description}'")
        
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"current_step: {step_description}")
        ]
        
        response = self.llm.invoke(messages)
        
        # Extract text from response (handles dict/list/string formats)
        content_text = extract_text_from_response(response.content)
        return self._extract_json(content_text)
    
    def _extract_json(self, llm_output: str) -> dict:
        """Extract JSON from LLM output"""
        clean = llm_output.replace('```json', '').replace('```', '').strip()
        json_match = re.search(r'\{.*\}', clean, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        
        logger.error(f"Could not parse Supervisor JSON: {llm_output}")
        # Fallback to NO_ACTION if parsing fails
        return {"action": "NO_ACTION"}
