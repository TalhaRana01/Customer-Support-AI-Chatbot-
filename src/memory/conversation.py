"""
Conversation State Management for LangGraph
"""
from typing import List, Annotated, TypedDict, Literal
from operator import add

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.checkpoint.memory import MemorySaver


class ConversationState(TypedDict):
    """
    State schema for the customer support conversation.
    
    Attributes:
        messages: List of conversation messages
        intent: Detected user intent (faq, order, complaint, escalate, general)
        context: Retrieved context from knowledge base
        current_tool: Currently executing tool (if any)
        ticket_id: Created ticket ID (if any)
        sentiment_level: Customer sentiment (VERY_NEGATIVE to VERY_POSITIVE)
        sentiment_score: Sentiment score (-1.0 to 1.0)
        emotion: Primary detected emotion
        needs_escalation: Auto-escalation flag for negative sentiment
        priority_boost: Priority increase based on sentiment (0-3)
    """
    messages: Annotated[List[BaseMessage], add]
    intent: str
    context: str
    current_tool: str
    ticket_id: str
    # Sentiment fields
    sentiment_level: str
    sentiment_score: float
    emotion: str
    needs_escalation: bool
    priority_boost: int


def get_initial_state() -> ConversationState:
    """Get initial empty conversation state."""
    return {
        "messages": [],
        "intent": "",
        "context": "",
        "current_tool": "",
        "ticket_id": "",
        "sentiment_level": "NEUTRAL",
        "sentiment_score": 0.0,
        "emotion": "neutral",
        "needs_escalation": False,
        "priority_boost": 0
    }


def get_memory_saver() -> MemorySaver:
    """
    Get memory saver for conversation checkpointing.
    
    Returns:
        MemorySaver instance for LangGraph
    """
    return MemorySaver()


def format_chat_history(messages: List[BaseMessage], max_messages: int = 10) -> str:
    """
    Format chat history for context.
    
    Args:
        messages: List of messages
        max_messages: Maximum number of recent messages to include
        
    Returns:
        Formatted chat history string
    """
    if not messages:
        return "No previous conversation."
    
    # Take only recent messages
    recent_messages = messages[-max_messages:]
    
    formatted_parts = []
    for msg in recent_messages:
        if isinstance(msg, HumanMessage):
            formatted_parts.append(f"Customer: {msg.content}")
        elif isinstance(msg, AIMessage):
            formatted_parts.append(f"Assistant: {msg.content}")
    
    return "\n".join(formatted_parts)

