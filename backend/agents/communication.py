"""
Agent Communication Protocol
Enables peer-to-peer messaging between agents for true multi-agent collaboration
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
import logging
import uuid

logger = logging.getLogger(__name__)


class MessageType(Enum):
    """Types of inter-agent messages"""
    REQUEST = "request"          # Ask another agent to do something
    RESPONSE = "response"         # Reply to a request
    NOTIFICATION = "notification" # Inform about an event
    QUESTION = "question"         # Ask for information
    ANSWER = "answer"            # Provide information
    ERROR = "error"              # Report an error


@dataclass
class AgentMessage:
    """Message passed between agents"""
    message_id: str
    sender: str          # Agent name (e.g., "Geographer", "Architect")
    receiver: str        # Target agent name, or "ALL" for broadcast
    message_type: MessageType
    content: Dict[str, Any]
    parent_message_id: Optional[str] = None  # For threading
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "message_id": self.message_id,
            "sender": self.sender,
            "receiver": self.receiver,
            "message_type": self.message_type.value,
            "content": self.content,
            "parent_message_id": self.parent_message_id,
            "timestamp": self.timestamp
        }


class MessageRouter:
    """
    Routes messages between agents.
    Implements publish-subscribe pattern for agent communication.
    """
    
    def __init__(self):
        self.agents: Dict[str, Callable] = {}  # Agent name -> handler function
        self.message_history: List[AgentMessage] = []
        self.subscriptions: Dict[str, List[str]] = {}  # Topic -> [agent names]
    
    def register_agent(self, agent_name: str, handler: Callable):
        """Register an agent to receive messages"""
        self.agents[agent_name] = handler
        logger.info(f"📡 Registered agent: {agent_name}")
    
    def unregister_agent(self, agent_name: str):
        """Unregister an agent"""
        if agent_name in self.agents:
            del self.agents[agent_name]
            logger.info(f"📡 Unregistered agent: {agent_name}")
    
    def send_message(self, message: AgentMessage) -> Optional[Dict[str, Any]]:
        """
        Send a message to an agent.
        
        Returns:
            Response from the receiving agent (if synchronous)
        """
        self.message_history.append(message)
        logger.info(f"📨 {message.sender} → {message.receiver}: {message.message_type.value}")
        
        if message.receiver == "ALL":
            # Broadcast to all agents except sender
            responses = []
            for agent_name, handler in self.agents.items():
                if agent_name != message.sender:
                    try:
                        response = handler(message)
                        if response:
                            responses.append({"agent": agent_name, "response": response})
                    except Exception as e:
                        logger.error(f"Error in agent {agent_name}: {e}")
            return {"broadcast_responses": responses}
        else:
            # Send to specific agent
            if message.receiver in self.agents:
                handler = self.agents[message.receiver]
                try:
                    return handler(message)
                except Exception as e:
                    logger.error(f"Error handling message in {message.receiver}: {e}")
                    return None
            else:
                logger.warning(f"⚠️ Agent '{message.receiver}' not found")
                return None
    
    def subscribe(self, agent_name: str, topic: str):
        """Subscribe an agent to a topic"""
        if topic not in self.subscriptions:
            self.subscriptions[topic] = []
        if agent_name not in self.subscriptions[topic]:
            self.subscriptions[topic].append(agent_name)
            logger.info(f"📡 {agent_name} subscribed to topic: {topic}")
    
    def publish(self, topic: str, message: AgentMessage):
        """Publish a message to all subscribers of a topic"""
        if topic in self.subscriptions:
            for agent_name in self.subscriptions[topic]:
                message.receiver = agent_name
                self.send_message(message)
        else:
            logger.warning(f"⚠️ No subscribers for topic: {topic}")
    
    def get_conversation(self, agent1: str, agent2: str) -> List[AgentMessage]:
        """Get all messages between two agents"""
        return [
            msg for msg in self.message_history
            if (msg.sender == agent1 and msg.receiver == agent2) or
               (msg.sender == agent2 and msg.receiver == agent1)
        ]
    
    def get_agent_messages(self, agent_name: str) -> List[AgentMessage]:
        """Get all messages sent or received by an agent"""
        return [
            msg for msg in self.message_history
            if msg.sender == agent_name or msg.receiver == agent_name
        ]
    
    def clear_history(self):
        """Clear message history"""
        self.message_history.clear()
        logger.info("🗑️ Message history cleared")


# Helper function to create messages
def create_message(
    sender: str,
    receiver: str,
    message_type: MessageType,
    content: Dict[str, Any],
    parent_id: Optional[str] = None
) -> AgentMessage:
    """Factory function to create agent messages"""
    return AgentMessage(
        message_id=str(uuid.uuid4()),
        sender=sender,
        receiver=receiver,
        message_type=message_type,
        content=content,
        parent_message_id=parent_id
    )
