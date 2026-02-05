"""
Cairo Traffic Simulation - Interactive Web Chatbot
A Flask-based web interface for the multi-agent traffic simulation system.
"""

from flask import Flask, render_template, request, jsonify, Response, send_file
from flask_cors import CORS
from pathlib import Path
import json
import logging
from datetime import datetime
from datetime import datetime
import sys

# Import our existing workflow
from backend.brain.workflow import TrafficSimulationAgent
from backend.conversational import ConversationalAgent
from backend.utils.config import DEFAULT_MAP_PROFILE
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for development

# Load environment variables
load_dotenv()

# Initialize the agents
agent = None
conversational_agent = None
LLM_PROVIDER = "google"
MODEL_NAME = "models/gemini-flash-latest"

# Conversation history per session (in-memory for now)
conversations = {}


def get_agent():
    """Lazy load the agent to avoid startup delays."""
    global agent
    if agent is None:
        logger.info(f"Initializing agent with {LLM_PROVIDER}/{MODEL_NAME} and map profile {DEFAULT_MAP_PROFILE}")
        agent = TrafficSimulationAgent(
            llm_provider=LLM_PROVIDER, 
            model=MODEL_NAME,
            map_profile=DEFAULT_MAP_PROFILE
        )
    return agent


def get_conversational_agent():
    """Lazy load the conversational agent."""
    global conversational_agent
    if conversational_agent is None:
        logger.info("Initializing conversational agent")
        conversational_agent = ConversationalAgent(llm_provider=LLM_PROVIDER, model=MODEL_NAME)
    return conversational_agent


@app.route('/')
def index():
    """Serve the main chatbot interface."""
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Intelligent chat endpoint with two-tier system:
    1. Conversational agent for natural chat and intent detection
    2. Multi-agent workflow only when simulation is requested
    """
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id', 'default')  # Simple session tracking
        
        if not user_message:
            return jsonify({"error": "Message cannot be empty"}), 400
        
        logger.info(f"[{session_id}] User: {user_message}")
        
        # Get conversation history
        if session_id not in conversations:
            conversations[session_id] = []
        
        # Step 1: Use conversational agent to analyze intent
        conv_agent = get_conversational_agent()
        intent_result = conv_agent.analyze_message(user_message, conversations[session_id])
        
        logger.info(f"[{session_id}] Intent: {intent_result['intent']}")
        
        # Handle based on intent
        if intent_result['intent'] == 'chat':
            # Just chatting - respond immediately
            response_text = intent_result['response']
            
            # Store in conversation history
            conversations[session_id].append(HumanMessage(content=user_message))
            conversations[session_id].append(AIMessage(content=response_text))
            
            return jsonify({
                "success": True,
                "response": response_text,
                "scenario": None,
                "intent": "chat",
                "timestamp": datetime.now().isoformat()
            })
        
        elif intent_result['intent'] == 'simulate':
            # User wants to simulate - trigger multi-agent workflow
            params = intent_result['parameters']
            
            logger.info(f"[{session_id}] Simulation params: {params}")
            
            # Validate we have required info
            if not params.get('origin') or not params.get('destination'):
                return jsonify({
                    "success": True,
                    "response": "I'd love to help! Could you specify both the origin and destination? For example: 'Plan a trip from The Ritz-Carlton Cairo to Cairo Tower'",
                    "scenario": None,
                    "intent": "clarification",
                    "timestamp": datetime.now().isoformat()
                })
            
            # Build query for workflow
            workflow_query = f"Simulate a {params.get('mode', 'Drive')} trip from {params['origin']} to {params['destination']}"
            if params.get('departure_hour'):
                workflow_query += f" at {params['departure_hour']}:00"
            
            logger.info(f"[{session_id}] 🧠 Triggering Agentic Workflow: Planning → Supervisor → Tools")
            
            try:
                # Use the LangGraph workflow directly (as shown in architecture diagrams)
                langgraph_agent = get_agent()
                
                # Pass both the query and the pre-extracted parameters!
                result = langgraph_agent.run(workflow_query, intent_params=params)
                
                logger.info(f"[{session_id}] ✅ Multi-Agent Workflow Execution Complete")
                
                # Extract results from the workflow state
                state = result
                step_results = state.get('step_results', {})
                
                # Identify results from specific tools
                distance = 'N/A'
                duration = 'N/A'
                scenario_json = {}
                
                logger.debug(f"[{session_id}] Processing {len(step_results)} step results")
                
                # Find scenario_json and simulation results
                for step_id, res in step_results.items():
                    # Handle stringified results if they happen
                    if isinstance(res, str) and res.strip().startswith('{'):
                        try:
                            import ast
                            res = ast.literal_eval(res)
                        except:
                            try:
                                res = json.loads(res)
                            except:
                                pass
                                
                    if isinstance(res, dict):
                        logger.debug(f"[{session_id}] Step {step_id} keys: {list(res.keys())}")
                        
                        # Capture scenario
                        if "scenario_name" in res or "people" in res:
                            scenario_json = res
                        
                        # Capture simulation results
                        if "distance" in res:
                            distance = res.get("distance", "N/A")
                            duration = res.get("time", res.get("duration", "N/A"))
                        elif "scenario" in res and isinstance(res["scenario"], dict):
                            # Sometimes it might be nested
                            if not scenario_json:
                                scenario_json = res["scenario"]
                            if "distance" in res:
                                distance = res.get("distance", "N/A")
                                duration = res.get("time", "N/A")

                # Get scenario info (ensure it has filepath)
                latest_scenario = None
                if scenario_json:
                    # Find the file on disk to get full metadata
                    scenarios_dir = Path(__file__).parent / "scenarios"
                    filename = scenario_json.get("_metadata", {}).get("filename")
                    if not filename:
                        # Fallback: Find latest
                        files = sorted(scenarios_dir.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True)
                        if files:
                            filename = files[0].name
                    
                    if filename:
                        file_path = scenarios_dir / filename
                        if file_path.exists():
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = json.load(f)
                            latest_scenario = {
                                "filename": filename,
                                "path": str(file_path),
                                "content": content,
                                "size": file_path.stat().st_size,
                                "created": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                            }

                # Build final response
                response_text = f"""✅ Multi-Agent Simulation Complete!

🗺️ **Route:** {params['origin']} → {params['destination']}
🚗 **Mode:** {params.get('mode', 'Drive')}
⏰ **Departure:** {params.get('departure_hour', 8)}:00

📊 **Reasoning Results:**
📏 Distance: {distance}
⏱️ Duration: {duration}

📄 **Generated Scenario:** `{latest_scenario['filename'] if latest_scenario else 'N/A'}`

Developed using Gemini 2.0 Flash & LangGraph 0.2"""
                
                return jsonify({
                    "success": True,
                    "response": response_text,
                    "scenario": latest_scenario,
                    "simulation_results": {
                        "distance": distance,
                        "duration": duration
                    },
                    "workflow": "langgraph_multi_agent",
                    "tools": ["Geographer", "Architect", "Operator"],
                    "intent": "simulate",
                    "timestamp": datetime.now().isoformat()
                })

            except Exception as e:
                logger.error(f"Agentic workflow failed: {e}", exc_info=True)
                return jsonify({
                    "success": False,
                    "error": f"Agent reasoning failed: {str(e)}",
                    "timestamp": datetime.now().isoformat()
                }), 500
        
        else:
            # Unknown intent
            return jsonify({
                "success": True,
                "response": "I'm not sure I understood that. I can help you simulate traffic in Cairo. Try asking: 'Plan a trip from A to B'",
                "scenario": None,
                "intent": "unknown",
                "timestamp": datetime.now().isoformat()
            })
    
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Sorry, I encountered an error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/api/scenarios', methods=['GET'])
def list_scenarios():
    """List all created scenario files."""
    try:
        scenarios_dir = Path(__file__).parent / "scenarios"
        
        if not scenarios_dir.exists():
            return jsonify({"scenarios": []})
        
        scenario_files = sorted(scenarios_dir.glob("*.json"), reverse=True)
        
        scenarios = []
        for file in scenario_files:
            scenarios.append({
                "filename": file.name,
                "path": str(file),
                "size": file.stat().st_size,
                "created": datetime.fromtimestamp(file.stat().st_mtime).isoformat()
            })
        
        return jsonify({"scenarios": scenarios})
    
    except Exception as e:
        logger.error(f"Error listing scenarios: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/scenario/<filename>', methods=['GET'])
def get_scenario(filename):
    """Download a specific scenario file."""
    try:
        scenarios_dir = Path(__file__).parent / "scenarios"
        file_path = scenarios_dir / filename
        
        if not file_path.exists():
            return jsonify({"error": "File not found"}), 404
        
        return send_file(file_path, as_attachment=True, download_name=filename)
    
    except Exception as e:
        logger.error(f"Error downloading scenario: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "llm_provider": LLM_PROVIDER,
        "model": MODEL_NAME,
        "timestamp": datetime.now().isoformat()
    })


if __name__ == '__main__':
    # Ensure scenarios directory exists
    scenarios_dir = Path(__file__).parent / "scenarios"
    scenarios_dir.mkdir(exist_ok=True)
    
    print("\n" + "="*60)
    print("🚦 Cairo Traffic Simulation Chatbot")
    print("="*60)
    print(f"🧠 LLM: {LLM_PROVIDER}/{MODEL_NAME}")
    print(f"📁 Scenarios: {scenarios_dir}")
    print("🌐 Starting server...")
    print("="*60 + "\n")
    
    # Run Flask server
    app.run(
        host='0.0.0.0',
        port=8000,
        debug=True,
        threaded=True
    )
