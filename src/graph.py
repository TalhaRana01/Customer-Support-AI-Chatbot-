"""
LangGraph Workflow Definition for Customer Support Chatbot
"""
from typing import Optional
from langgraph.graph import StateGraph, END

from src.memory.conversation import ConversationState, get_memory_saver
from src.nodes.router import router_node, route_by_intent
from src.nodes.rag import rag_node
from src.nodes.tools import tools_node
from src.nodes.response import response_node


def create_support_graph() -> StateGraph:
    """
    Create the customer support LangGraph workflow.
    
    The workflow follows this pattern:
    1. Router node classifies user intent
    2. Based on intent, route to:
       - RAG node for FAQ/general queries
       - Tools node for order/complaint/escalation
    3. Response node generates final response
    
    Returns:
        Compiled StateGraph
    """
    # Create the graph with our state schema
    workflow = StateGraph(ConversationState)
    
    # Add nodes
    workflow.add_node("router", router_node)
    workflow.add_node("rag", rag_node)
    workflow.add_node("tools", tools_node)
    workflow.add_node("response", response_node)
    
    # Set entry point
    workflow.set_entry_point("router")
    
    # Add conditional edges from router
    workflow.add_conditional_edges(
        "router",
        route_by_intent,
        {
            "rag": "rag",
            "tools": "tools",
            "response": "response"
        }
    )
    
    # Add edges to response node
    workflow.add_edge("rag", "response")
    workflow.add_edge("tools", "response")
    
    # End after response
    workflow.add_edge("response", END)
    
    return workflow


def get_compiled_graph(checkpointer: Optional[any] = None):
    """
    Get compiled graph with optional checkpointing.
    
    Args:
        checkpointer: Optional checkpointer for state persistence
        
    Returns:
        Compiled graph ready for execution
    """
    workflow = create_support_graph()
    
    if checkpointer:
        return workflow.compile(checkpointer=checkpointer)
    
    return workflow.compile()


class CustomerSupportBot:
    """
    Customer Support Bot wrapper class for easy interaction.
    """
    
    def __init__(self, use_memory: bool = True):
        """
        Initialize the customer support bot.
        
        Args:
            use_memory: Whether to use conversation memory/checkpointing
        """
        self.memory_saver = get_memory_saver() if use_memory else None
        self.graph = get_compiled_graph(self.memory_saver)
    
    def chat(
        self,
        message: str,
        thread_id: str = "default"
    ) -> str:
        """
        Send a message and get a response.
        
        Args:
            message: User message
            thread_id: Conversation thread ID for memory
            
        Returns:
            Bot response
        """
        from langchain_core.messages import HumanMessage
        
        # Prepare input state with sentiment fields
        input_state = {
            "messages": [HumanMessage(content=message)],
            "intent": "",
            "context": "",
            "current_tool": "",
            "ticket_id": "",
            "thread_id": thread_id,
            "sentiment_level": "NEUTRAL",
            "sentiment_score": 0.0,
            "emotion": "neutral",
            "needs_escalation": False,
            "priority_boost": 0
        }
        
        # Configure with thread ID for memory
        config = {"configurable": {"thread_id": thread_id}}
        
        # Run the graph
        result = self.graph.invoke(input_state, config)
        
        # Store last result for sentiment access
        self._last_result = result
        
        # Extract the last AI message
        messages = result.get("messages", [])
        if messages:
            return messages[-1].content
        
        return "I apologize, but I couldn't process your request. Please try again."
    
    def get_last_sentiment(self) -> dict:
        """
        Get sentiment data from the last conversation turn.
        
        Returns:
            Dictionary with sentiment_level, sentiment_score, emotion
        """
        if hasattr(self, '_last_result') and self._last_result:
            return {
                "level": self._last_result.get("sentiment_level", "NEUTRAL"),
                "score": self._last_result.get("sentiment_score", 0.0),
                "emotion": self._last_result.get("emotion", "neutral"),
                "needs_escalation": self._last_result.get("needs_escalation", False),
                "priority_boost": self._last_result.get("priority_boost", 0)
            }
        return {
            "level": "NEUTRAL",
            "score": 0.0,
            "emotion": "neutral",
            "needs_escalation": False,
            "priority_boost": 0
        }
    
    def get_conversation_history(self, thread_id: str = "default") -> list:
        """
        Get conversation history for a thread.
        
        Args:
            thread_id: Conversation thread ID
            
        Returns:
            List of messages in the conversation
        """
        if not self.memory_saver:
            return []
        
        config = {"configurable": {"thread_id": thread_id}}
        
        try:
            state = self.graph.get_state(config)
            return state.values.get("messages", [])
        except Exception:
            return []
    
    def reset_conversation(self, thread_id: str = "default"):
        """
        Reset conversation for a thread.
        
        Args:
            thread_id: Conversation thread ID to reset
        """
        # With MemorySaver, we can start fresh with a new thread ID
        # or the memory will be cleared when starting new conversation
        pass


# Convenience function for quick testing
def quick_chat(message: str) -> str:
    """
    Quick chat function for testing.
    
    Args:
        message: User message
        
    Returns:
        Bot response
    """
    bot = CustomerSupportBot(use_memory=False)
    return bot.chat(message)

