"""
Tools Node - Executes appropriate tools based on intent
Includes sentiment-aware priority handling and auto-escalation.
"""
import re
from langchain_core.messages import HumanMessage

from src.memory.conversation import ConversationState
from src.tools.ticket import create_ticket, escalate_to_human
from src.tools.order_status import get_order_status
from src.analytics.tracker import AnalyticsTracker


def extract_order_id(text: str) -> str:
    """Extract order ID from text."""
    # Pattern for ORDER-XXXXX or just numbers
    patterns = [
        r'ORDER-(\d+)',
        r'order[:\s#]*(\d+)',
        r'#(\d{4,})',
        r'\b(\d{5,})\b'  # 5+ digit numbers
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1) if match.group(1) else match.group(0)
    
    return ""


def get_priority_from_sentiment(state: ConversationState) -> str:
    """
    Determine ticket priority based on sentiment analysis.
    
    Args:
        state: Current conversation state with sentiment data
        
    Returns:
        Priority level: 'low', 'medium', 'high', or 'urgent'
    """
    priority_boost = state.get("priority_boost", 0)
    sentiment_level = state.get("sentiment_level", "NEUTRAL")
    
    # Map priority boost to priority levels
    if priority_boost >= 3 or sentiment_level == "VERY_NEGATIVE":
        return "urgent"
    elif priority_boost >= 2 or sentiment_level == "NEGATIVE":
        return "high"
    elif priority_boost >= 1:
        return "medium"
    else:
        return "medium"


def tools_node(state: ConversationState) -> ConversationState:
    """
    Tools node that executes appropriate tools based on intent.
    Includes sentiment-aware priority handling.
    
    Args:
        state: Current conversation state
        
    Returns:
        Updated state with tool execution results
    """
    intent = state.get("intent", "")
    messages = state.get("messages", [])
    needs_escalation = state.get("needs_escalation", False)
    emotion = state.get("emotion", "neutral")
    sentiment_level = state.get("sentiment_level", "NEUTRAL")
    
    # Get the last human message
    last_message = None
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            last_message = msg
            break
    
    if not last_message:
        return {**state, "context": "I need more information to help you."}
    
    user_input = last_message.content
    context = ""
    ticket_id = state.get("ticket_id", "")
    was_escalated = False
    escalation_reason = None
    
    try:
        if intent == "order":
            # Extract order ID and look up status
            order_id = extract_order_id(user_input)
            
            if order_id:
                result = get_order_status.invoke({"order_id": order_id})
                context = result
            else:
                context = (
                    "I'd be happy to help you check your order status! "
                    "Could you please provide your order ID? "
                    "It should look like ORDER-12345 and can be found in your confirmation email."
                )
        
        elif intent == "complaint":
            # Determine priority based on sentiment
            priority = get_priority_from_sentiment(state)
            
            # Add sentiment context to ticket description
            sentiment_note = ""
            if sentiment_level in ["VERY_NEGATIVE", "NEGATIVE"]:
                sentiment_note = f"\n\n[Auto-detected: Customer appears {emotion}. Priority set to {priority.upper()}]"
            
            # Create a support ticket with sentiment-aware priority
            result = create_ticket.invoke({
                "title": f"Customer Issue: {user_input[:50]}...",
                "description": user_input + sentiment_note,
                "priority": priority
            })
            context = result
            
            # Add empathetic prefix for negative sentiment
            if sentiment_level == "VERY_NEGATIVE":
                context = (
                    "I sincerely apologize for the frustration you're experiencing. "
                    "I've marked this as an URGENT priority issue.\n\n" + context
                )
            elif sentiment_level == "NEGATIVE":
                context = (
                    "I'm sorry to hear about this issue. "
                    "I've prioritized your ticket for faster resolution.\n\n" + context
                )
            
            # Extract ticket ID from result
            if "TKT-" in result:
                ticket_id = re.search(r'TKT-[A-Z0-9]+', result).group(0)
        
        elif intent == "escalate":
            was_escalated = True
            
            # Determine escalation reason
            if needs_escalation:
                escalation_reason = f"Auto-escalated due to {emotion} sentiment"
                reason = f"{user_input}\n\n[Auto-escalation triggered: Customer sentiment detected as {emotion}]"
            else:
                escalation_reason = "Customer requested human agent"
                reason = user_input
            
            # Escalate to human agent
            result = escalate_to_human.invoke({
                "reason": reason
            })
            
            # Add empathetic context for auto-escalation
            if needs_escalation:
                context = (
                    "I can sense this is really important to you, and I want to make sure "
                    "you get the best possible assistance. " + result
                )
            else:
                context = result
        
        else:
            context = "I'm processing your request..."
        
        # Log analytics
        try:
            tracker = AnalyticsTracker()
            tracker.log_message(
                thread_id=state.get("thread_id", "unknown"),
                user_message=user_input,
                intent=intent,
                sentiment_level=sentiment_level,
                sentiment_score=state.get("sentiment_score", 0.0),
                emotion=emotion,
                was_escalated=was_escalated,
                escalation_reason=escalation_reason,
                priority_boost=state.get("priority_boost", 0),
                ticket_created=bool(ticket_id),
                ticket_id=ticket_id
            )
            tracker.close()
        except Exception as analytics_error:
            print(f"Analytics logging error (non-critical): {analytics_error}")
            
    except Exception as e:
        print(f"Tool execution error: {e}")
        context = (
            "I apologize, but I encountered an issue processing your request. "
            "Please try again or contact our support team directly."
        )
    
    return {**state, "context": context, "ticket_id": ticket_id}

