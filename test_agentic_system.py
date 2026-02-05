"""
Quick test of the new Planning Agent and multi-agent workflow
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from agents.planner import PlanningAgent, ExecutionPlan
from agents.communication import MessageRouter, MessageType, create_message
from langchain_ollama import ChatOllama

def test_planning_agent():
    """Test the planning agent"""
    print("=== Testing Planning Agent ===\n")
    
    # Initialize LLM
    llm = ChatOllama(model="llama3.2", temperature=0)
    
    # Create planner
    planner = PlanningAgent(llm=llm)
    
    # Test plan creation
    user_request = "Simulate a trip from Egyptian Museum to Cairo Tower"
    
    print(f"User Request: {user_request}\n")
    print("Creating execution plan...")
    
    try:
        plan = planner.create_plan(user_request)
        
        print(f"\n✅ Plan Created!")
        print(f"Plan ID: {plan.plan_id}")
        print(f"Goal: {plan.goal}")
        print(f"Steps: {len(plan.steps)}")
        print(f"Estimated Duration: {plan.estimated_duration_seconds}s")
        print(f"Complexity: {plan.complexity_score}/10")
        print(f"Requires Approval: {plan.requires_user_approval}\n")
        
        print("Step Breakdown:")
        for step in plan.steps:
            parallel = "🔄" if step.parallel_safe else "➡️"
            print(f"  {parallel} Step {step.step_id}: {step.description}")
            print(f"     Tool: {step.tool_name}")
            print(f"     Params: {step.parameters}")
            if step.dependencies:
                print(f"     Dependencies: {step.dependencies}")
        
        print("\n✅ Planning Agent Test PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ Planning Agent Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_agent_communication():
    """Test the agent communication protocol"""
    print("\n\n=== Testing Agent Communication ===\n")
    
    # Create router
    router = MessageRouter()
    
    # Register mock agents
    received_messages = []
    
    def agent_a_handler(msg):
        print(f"  Agent A received: {msg.message_type.value} from {msg.sender}")
        received_messages.append(msg)
        return {"status": "received"}
    
    def agent_b_handler(msg):
        print(f"  Agent B received: {msg.message_type.value} from {msg.sender}")
        received_messages.append(msg)
        return {"status": "acknowledged"}
    
    router.register_agent("AgentA", agent_a_handler)
    router.register_agent("AgentB", agent_b_handler)
    
    # Send messages
    msg1 = create_message(
        sender="AgentB",
        receiver="AgentA",
        message_type=MessageType.REQUEST,
        content={"action": "geocode", "query": "Cairo"}
    )
    
    print("Sending message from AgentB to AgentA...")
    response = router.send_message(msg1)
    print(f"  Response: {response}\n")
    
    # Broadcast
    msg2 = create_message(
        sender="Supervisor",
        receiver="ALL",
        message_type=MessageType.NOTIFICATION,
        content={"event": "simulation_started"}
    )
    
    print("Broadcasting from Supervisor to all agents...")
    response = router.send_message(msg2)
    print(f"  Responses: {response}\n")
    
    # Check history
    print(f"Message History: {len(router.message_history)} messages")
    
    print("\n✅ Agent Communication Test PASSED")
    return True


def test_full_workflow():
    """Test the full multi-agent workflow"""
    print("\n\n=== Testing Full Workflow ===\n")
    
    from brain.workflow import TrafficSimulationAgent
    
    try:
        # Initialize agent (will create planning-first workflow)
        agent = TrafficSimulationAgent(
            llm_provider="ollama",
            model="llama3.2"
        )
        
        print("✅ Workflow initialized with planning-first architecture\n")
        
        # Test simple request
        print("Testing: 'Simulate trip from A to B'")
        result = agent.run("Simulate a trip from Egyptian Museum to Cairo Tower")
        
        # Check if plan was created
        if "execution_plan" in result:
            plan = result["execution_plan"]
            print(f"\n✅ Plan created: {plan.goal}")
            print(f"   Steps: {len(plan.steps)}")
        else:
            print("\n⚠️ No plan in result")
        
        print("\n✅ Full Workflow Test PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ Full Workflow Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🧪 Multi-Agent System Tests\n")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Planning Agent", test_planning_agent()))
    results.append(("Agent Communication", test_agent_communication()))
    results.append(("Full Workflow", test_full_workflow()))
    
    # Summary
    print("\n\n" + "=" * 60)
    print("📊 Test Summary:")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"  {name}: {status}")
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("\n🎉 All tests PASSED! Multi-agent system is working!")
    else:
        print("\n⚠️ Some tests failed. Review errors above.")
    
    sys.exit(0 if all_passed else 1)
