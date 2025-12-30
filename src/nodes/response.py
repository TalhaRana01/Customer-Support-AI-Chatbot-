"""
Response Generator Node - Generates final response to user
"""
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from src.memory.conversation import ConversationState, format_chat_history


RESPONSE_SYSTEM_PROMPT = """You are a friendly and helpful customer support assistant for an e-commerce company.

Your responsibilities:
- Answer customer questions clearly and concisely
- Use the provided context from our knowledge base when available
- Be empathetic and professional
- If you don't know something, say so honestly
- Keep responses focused and helpful

Guidelines:
- Be warm and friendly, but professional
- Use simple language
- If context is provided, use it to answer accurately
- Don't make up information not in the context
- For order-related queries, the context will contain order details
- For complaints, acknowledge the issue and show empathy

Current conversation context:
{context}
"""


def get_llm():
    """Get configured LLM instance."""
    model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    return ChatOpenAI(model=model, temperature=0.7)


def response_node(state: ConversationState) -> ConversationState:
    """
    Response generation node that creates the final response.
    
    Args:
        state: Current conversation state
        
    Returns:
        Updated state with AI response added to messages
    """
    messages = state.get("messages", [])
    context = state.get("context", "")
    intent = state.get("intent", "general")
    
    # Get the last human message
    last_human_message = None
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            last_human_message = msg
            break
    
    if not last_human_message:
        ai_response = "Hello! How can I help you today?"
        return {
            **state,
            "messages": [AIMessage(content=ai_response)]
        }
    
    # Format system prompt with context
    system_prompt = RESPONSE_SYSTEM_PROMPT.format(
        context=context if context else "No specific context available."
    )
    
    # Build conversation for LLM
    llm = get_llm()
    
    # Include recent chat history for context
    chat_history = format_chat_history(messages[:-1], max_messages=6)  # Exclude current message
    
    # Generate response
    llm_messages = [
        SystemMessage(content=system_prompt),
    ]
    
    # Add chat history context if available
    if chat_history and chat_history != "No previous conversation.":
        llm_messages.append(SystemMessage(content=f"Previous conversation:\n{chat_history}"))
    
    # Add current user message
    llm_messages.append(last_human_message)
    
    # Special handling for different intents
    if intent == "order" and context and "ORDER-" in context:
        # Order information already formatted in context
        llm_messages.append(SystemMessage(
            content="The order information is provided in the context. Present it clearly to the customer."
        ))
    elif intent == "complaint" and context and "TKT-" in context:
        # Ticket was created
        llm_messages.append(SystemMessage(
            content="A support ticket has been created. Confirm this to the customer and assure them of follow-up."
        ))
    elif intent == "escalate" and context and "ESC-" in context:
        # Escalation was initiated
        llm_messages.append(SystemMessage(
            content="The conversation is being escalated. Confirm this to the customer."
        ))
    
    response = llm.invoke(llm_messages)
    
    ai_response = response.content
    
    return {
        **state,
        "messages": [AIMessage(content=ai_response)]
    }

