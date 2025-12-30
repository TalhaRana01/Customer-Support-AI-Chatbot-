"""
Intent Router Node - Classifies user intent and routes to appropriate handler
Also performs sentiment analysis for customer mood detection.
"""
import os
from typing import Literal

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate

from src.memory.conversation import ConversationState
from src.sentiment.analyzer import analyze_sentiment, SentimentLevel


ROUTER_SYSTEM_PROMPT = """You are an intent classifier for a customer support chatbot. 
Analyze the customer's message and classify their intent into one of the following categories:

1. "faq" - Customer is asking a general question about policies, shipping, returns, etc.
2. "order" - Customer is asking about an order status, tracking, or delivery
3. "complaint" - Customer has a complaint, issue, or wants to create a support ticket
4. "escalate" - Customer explicitly asks to speak with a human agent
5. "general" - General conversation, greeting, or unclear intent

Respond with ONLY the intent category (one word, lowercase).

Examples:
- "What is your return policy?" -> faq
- "Where is my order ORDER-12345?" -> order
- "My product arrived damaged" -> complaint
- "I want to talk to a human" -> escalate
- "Hello, how are you?" -> general
"""


def get_llm():
    """Get configured LLM instance."""
    model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    return ChatOpenAI(model=model, temperature=0)


def router_node(state: ConversationState) -> ConversationState:
    """
    Router node that classifies user intent and analyzes sentiment.
    
    Args:
        state: Current conversation state
        
    Returns:
        Updated state with detected intent and sentiment
    """
    # Get the last human message
    messages = state.get("messages", [])
    if not messages:
        return {
            **state, 
            "intent": "general",
            "sentiment_level": "NEUTRAL",
            "sentiment_score": 0.0,
            "emotion": "neutral",
            "needs_escalation": False,
            "priority_boost": 0
        }
    
    last_message = messages[-1]
    if not isinstance(last_message, HumanMessage):
        return {
            **state, 
            "intent": "general",
            "sentiment_level": "NEUTRAL",
            "sentiment_score": 0.0,
            "emotion": "neutral",
            "needs_escalation": False,
            "priority_boost": 0
        }
    
    user_input = last_message.content
    
    # Analyze sentiment first
    sentiment_result = analyze_sentiment(user_input)
    
    # Use LLM to classify intent
    llm = get_llm()
    
    response = llm.invoke([
        SystemMessage(content=ROUTER_SYSTEM_PROMPT),
        HumanMessage(content=f"Classify this message: {user_input}")
    ])
    
    intent = response.content.strip().lower()
    
    # Validate intent
    valid_intents = ["faq", "order", "complaint", "escalate", "general"]
    if intent not in valid_intents:
        intent = "general"
    
    # Override intent to escalate if sentiment requires auto-escalation
    if sentiment_result.needs_escalation and intent not in ["escalate"]:
        print(f"[SENTIMENT] Auto-escalating due to {sentiment_result.emotion} sentiment")
        intent = "escalate"
    
    # Upgrade complaint priority for negative sentiment
    if intent == "complaint" and sentiment_result.priority_boost > 0:
        print(f"[SENTIMENT] Priority boosted by {sentiment_result.priority_boost} for {sentiment_result.emotion}")
    
    return {
        **state, 
        "intent": intent,
        "sentiment_level": sentiment_result.level.name,
        "sentiment_score": sentiment_result.score,
        "emotion": sentiment_result.emotion,
        "needs_escalation": sentiment_result.needs_escalation,
        "priority_boost": sentiment_result.priority_boost
    }


def route_by_intent(state: ConversationState) -> Literal["rag", "tools", "response"]:
    """
    Routing function for conditional edges.
    
    Args:
        state: Current conversation state
        
    Returns:
        Next node name based on intent
    """
    intent = state.get("intent", "general")
    
    if intent in ["faq", "general"]:
        return "rag"  # Use RAG for FAQ and general queries
    elif intent in ["order", "complaint", "escalate"]:
        return "tools"  # Use tools for order lookup, tickets, escalation
    else:
        return "response"  # Default to response generation

