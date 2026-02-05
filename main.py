#!/usr/bin/env python3
"""
Main entry point for the Cairo Traffic Simulation Agent.
Run this to start the interactive chatbot.
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from brain.workflow import TrafficSimulationAgent
from dotenv import load_dotenv
import argparse
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Cairo Traffic Simulation Agent")
    parser.add_argument(
        "--llm",
        choices=["openai", "anthropic", "groq", "ollama"],
        default="groq",
        help="LLM provider to use (default: groq - free!)"
    )
    parser.add_argument(
        "--model",
        default="llama-3.3-70b-versatile",
        help="Model name (default: llama-3.3-70b-versatile for Groq)"
    )
    parser.add_argument(
        "--query",
        help="Single query to run (non-interactive mode)"
    )
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Create agent
    print(f"\n🧠 Initializing agent with {args.llm}/{args.model}...\n")
    agent = TrafficSimulationAgent(llm_provider=args.llm, model=args.model)
    
    if args.query:
        # Single query mode
        result = agent.run(args.query)
        
        # Display result
        last_message = result["messages"][-1]
        if hasattr(last_message, 'content'):
            print(f"\n{last_message.content}\n")
        
        # Show scenario files created
        from pathlib import Path  
        scenarios_dir = Path(__file__).parent / "scenarios"
        if scenarios_dir.exists():
            scenario_files = list(scenarios_dir.glob("*.json"))
            if scenario_files:
                print("\n📁 Scenario Files Created:")
                for f in sorted(scenario_files, reverse=True)[:3]:  # Show last 3
                    print(f"   • {f.name} ({f.stat().st_size} bytes)")
                print(f"\n   Location: {scenarios_dir}\n")
    else:
        # Interactive chat mode
        agent.chat()


if __name__ == "__main__":
    main()
