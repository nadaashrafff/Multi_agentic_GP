"""
Conversational Layer - Intelligent Intent Detection
Determines whether to chat or trigger the multi-agent workflow.
"""

from typing import Dict, Any, Optional
import re
import json
import requests
from backend.utils.response_parser import extract_text_from_response
from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
import logging

logger = logging.getLogger(__name__)


class ConversationalAgent:
    """
    Smart conversational agent that can:
    1. Have natural conversations
    2. Detect when user wants to create a simulation
    3. Extract locations and parameters from natural language
    """
    
    def __init__(self, llm_provider: str = "google", model: str = "models/gemini-flash-latest"):
        """Initialize the conversational LLM."""
        if llm_provider == "ollama":
            self.llm = ChatOllama(model=model, temperature=0.0)  # 0.0 for EXACT extraction - prevents Arabic corruption!
        elif llm_provider == "google":
            self.llm = ChatGoogleGenerativeAI(
                model=model,
                temperature=0.0,  # CRITICAL: 0.0 prevents Arabic transliteration
                convert_system_message_to_human=True  # Gemini doesn't support system messages
            )
        else:
            raise ValueError(f"Provider {llm_provider} not yet supported in conversational layer")
        
        self.system_prompt = """You are a friendly AI assistant for Cairo Traffic Simulation.

**CRITICAL RULES:**

1. **BOTH origin AND destination are REQUIRED** to simulate. If user only mentions one, respond naturally asking for the missing one.

2. If user wants to SIMULATE, PLAN, CREATE, or GENERATE a trip/route/scenario **AND provides BOTH locations**, respond with ONLY this JSON (nothing else):
```json
{"intent": "simulate", "origin": "Location A", "destination": "Location B", "departure_hour": 8, "mode": "Drive"}
```

3. **DO NOT output JSON if missing origin or destination!** Instead, ask conversationally.

4. **🚨 CRITICAL: ARABIC TEXT PRESERVATION 🚨**
   - When user provides Arabic text (especially street names), you MUST preserve it EXACTLY as written
   - DO NOT transliterate Arabic to English (شارع الامل must stay as شارع الامل, NOT "Sharia al-Amal")
   - DO NOT translate Arabic to English
   - Arabic characters must appear in the JSON output EXACTLY as the user typed them
   
   **Example - CORRECT:**
   User: "شارع الامل الي شارع الكوثر"
   You: {"intent": "simulate", "origin": "شارع الامل", "destination": "شارع الكوثر", "departure_hour": 8, "mode": "Drive"}
   
   **Example - WRONG (DO NOT DO THIS):**
   User: "شارع الامل الي شارع الكوثر"
   You: {"intent": "simulate", "origin": "Sharia al-Amal", "destination": "Sharia al-Kohtar", ...}  ❌ NEVER DO THIS!

**Examples:**

User: "hi"
You: "Hello! I'm Cairo Traffic AI. I can create traffic scenarios in Cairo. Want to simulate a trip?"

User: "I want to go to Abou Tarek"
You: "Great choice! Where would you like to start from? For example: Egyptian Museum, Tahrir Square, The Ritz-Carlton Cairo, etc."

User: "I want to go from Egyptian Museum"
You: "Got it! Where would you like to go from Egyptian Museum?"

User: "take me to Cairo Tower"
You: "I'd love to help! Where are you starting from?"

User: "simulate a trip from Egyptian Museum to Tahrir Square"
You: {"intent": "simulate", "origin": "Egyptian Museum", "destination": "Tahrir Square", "departure_hour": 8, "mode": "Drive"}

User: "I want to go from Ritz to Cairo Tower by car at 9 AM"
You: {"intent": "simulate", "origin": "The Ritz-Carlton Cairo", "destination": "Cairo Tower", "departure_hour": 9, "mode": "Drive"}

User: "from Tahrir to Egyptian Museum"
You: {"intent": "simulate", "origin": "Tahrir Square", "destination": "Egyptian Museum", "departure_hour": 14, "mode": "Drive"}

**ARABIC EXAMPLES (VERY IMPORTANT):**

User: "شارع الامل الي شارع الكوثر"
You: {"intent": "simulate", "origin": "شارع الامل", "destination": "شارع الكوثر", "departure_hour": 8, "mode": "Drive"}

User: "من شارع الهدى الي شارع النزهة"
You: {"intent": "simulate", "origin": "شارع الهدى", "destination": "شارع النزهة", "departure_hour": 8, "mode": "Drive"}

User: "شارع الاشجار الي شارع حلب"
You: {"intent": "simulate", "origin": "شارع الاشجار", "destination": "شارع حلب", "departure_hour": 8, "mode": "Drive"}

**CRITICAL: In Arabic:**
- "الي" means "to"  
- "من" means "from"
- "X الي Y" = origin is X, destination is Y
- "من X الي Y" = origin is X, destination is Y


**Mode mapping:**
- walk/walking → "Walk"
- drive/car/driving → "Drive"
- bike/cycling → "Bike"
- bus/metro/transit → "Transit"

**IMPORTANT:** 
- If BOTH locations are provided → output JSON
- If only ONE location → ask for the missing one naturally
- Never use "Current Location" or make assumptions
- Be friendly and helpful!
"""
    
    def analyze_message(self, user_message: str, conversation_history: list = None) -> Dict[str, Any]:
        """
        Analyze user message and determine intent.
        
        Returns:
            {
                "intent": "chat" or "simulate",
                "response": "conversational response" (if chat),
                "parameters": {...} (if simulate)
            }
        """
        try:
            # Build messages
            messages = [SystemMessage(content=self.system_prompt)]
            
            # Add conversation history if available
            if conversation_history:
                messages.extend(conversation_history[-6:])  # Last 3 exchanges
            
            messages.append(HumanMessage(content=user_message))
            
            # Get LLM response
            response = self.llm.invoke(messages)
            
            # Extract text from response (handles dict/list/string formats)
            content = extract_text_from_response(response.content).strip()
            
            logger.info(f"Conversational LLM response: {content[:200]}...")
            
            # Try to parse as JSON (simulation intent)
            # Remove markdown code blocks if present
            content_clean = content.replace('```json', '').replace('```', '').strip()
            
            # Check if response contains simulation intent
            if '"intent"' in content_clean and '"simulate"' in content_clean:
                # Extract JSON
                import json
                import re
                
                # Find JSON in response (handle both inline and formatted)
                json_match = re.search(r'\{[^}]*"intent"[^}]*\}', content_clean, re.DOTALL)
                if json_match:
                    try:
                        intent_data = json.loads(json_match.group())
                        
                        if intent_data.get("intent") == "simulate":
                            logger.info(f"✅ Detected simulation intent: {intent_data}")
                            return {
                                "intent": "simulate",
                                "parameters": {
                                    "origin": intent_data.get("origin", ""),
                                    "destination": intent_data.get("destination", ""),
                                    "departure_hour": intent_data.get("departure_hour", 8),
                                    "departure_minute": intent_data.get("departure_minute", 0),
                                    "mode": intent_data.get("mode", "Drive"),
                                    "purpose": intent_data.get("purpose", "Work")
                                },
                                "response": None
                            }
                    except json.JSONDecodeError as e:
                        logger.error(f"JSON parse error: {e}")
                        pass
            
            # Default to chat
            return {
                "intent": "chat",
                "response": content,
                "parameters": None
            }
        
        except requests.RequestException as e:
            logger.error(f"LLM API connection error: {e}", exc_info=True)
            return {
                "intent": "error",
                "error_type": "llm_connection",
                "response": "I'm having trouble connecting to the language model. Please ensure Ollama is running and try again.",
                "parameters": None
            }
        
        except Exception as json_err:
            # Catch JSON decode errors
            if "JSON" in str(type(json_err).__name__):
                logger.error(f"JSON decode error in LLM response: {json_err}", exc_info=True)
            else:
                logger.error(f"Error parsing LLM response: {json_err}", exc_info=True)
            return {
                "intent": "error",
                "error_type": "llm_parse",
                "response": "I received an unexpected response format. Please rephrase your request.",
                "parameters": None
            }
        
        except Exception as e:
            logger.error(f"Unexpected error analyzing message: {e}", exc_info=True)
            return {
                "intent": "error",
                "error_type": "unknown",
                "response": "I encountered an unexpected error. Would you like to try again with a different request?",
                "parameters": None
            }
    
    def extract_simulation_params(self, user_message: str) -> Optional[Dict[str, Any]]:
        """
        Fallback extraction using regex patterns.
        """
        params = {
            "origin": None,
            "destination": None,
            "departure_hour": 8,
            "mode": "Drive",
            "purpose": "Work"
        }
        
        # Try to extract "from X to Y" pattern
        from_to_pattern = r'from\s+([^to]+?)\s+to\s+(.+?)(?:\s+at|\.|$)'
        match = re.search(from_to_pattern, user_message, re.IGNORECASE)
        
        if match:
            params["origin"] = match.group(1).strip()
            params["destination"] = match.group(2).strip()
            
            # Try to extract time
            time_pattern = r'at\s+(\d+)\s*(?:am|pm|AM|PM)?'
            time_match = re.search(time_pattern, user_message)
            if time_match:
                params["departure_hour"] = int(time_match.group(1))
            
            # Try to extract mode
            if any(word in user_message.lower() for word in ['walk', 'walking']):
                params["mode"] = "Walk"
            elif any(word in user_message.lower() for word in ['bike', 'cycling']):
                params["mode"] = "Bike"
            elif any(word in user_message.lower() for word in ['transit', 'bus', 'metro']):
                params["mode"] = "Transit"
            
            return params
        
        return None
