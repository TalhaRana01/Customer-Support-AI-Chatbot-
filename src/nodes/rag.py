"""
RAG Node - Retrieves relevant context from knowledge base
"""
from langchain_core.messages import HumanMessage

from src.memory.conversation import ConversationState
from src.rag.retriever import retrieve_documents, format_documents


def rag_node(state: ConversationState) -> ConversationState:
    """
    RAG node that retrieves relevant documents from knowledge base.
    
    Args:
        state: Current conversation state
        
    Returns:
        Updated state with retrieved context
    """
    # Get the last human message
    messages = state.get("messages", [])
    if not messages:
        return {**state, "context": ""}
    
    last_message = messages[-1]
    if not isinstance(last_message, HumanMessage):
        # Find the last human message
        for msg in reversed(messages):
            if isinstance(msg, HumanMessage):
                last_message = msg
                break
        else:
            return {**state, "context": ""}
    
    query = last_message.content
    
    try:
        # Retrieve relevant documents
        documents = retrieve_documents(query, k=3)
        
        # Format documents for context
        context = format_documents(documents)
        
    except Exception as e:
        print(f"RAG retrieval error: {e}")
        context = "Knowledge base temporarily unavailable."
    
    return {**state, "context": context}

