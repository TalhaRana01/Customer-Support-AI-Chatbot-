"""
Document Retrieval for RAG System
"""
from typing import List, Optional

from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

from .vectorstore import get_vectorstore


def get_retriever(
    search_type: str = "similarity",
    k: int = 4,
    score_threshold: Optional[float] = None
) -> BaseRetriever:
    """
    Get a retriever from the vector store.
    
    Args:
        search_type: Type of search ("similarity" or "mmr")
        k: Number of documents to retrieve
        score_threshold: Minimum similarity score (optional)
        
    Returns:
        Configured retriever
    """
    vectorstore = get_vectorstore()
    
    search_kwargs = {"k": k}
    
    if score_threshold is not None:
        search_kwargs["score_threshold"] = score_threshold
        search_type = "similarity_score_threshold"
    
    retriever = vectorstore.as_retriever(
        search_type=search_type,
        search_kwargs=search_kwargs
    )
    
    return retriever


def retrieve_documents(
    query: str,
    k: int = 4,
    score_threshold: Optional[float] = None
) -> List[Document]:
    """
    Retrieve relevant documents for a query.
    
    Args:
        query: Search query
        k: Number of documents to retrieve
        score_threshold: Minimum similarity score (optional)
        
    Returns:
        List of relevant documents
    """
    retriever = get_retriever(k=k, score_threshold=score_threshold)
    documents = retriever.invoke(query)
    
    return documents


def format_documents(documents: List[Document]) -> str:
    """
    Format retrieved documents into a string for context.
    
    Args:
        documents: List of documents
        
    Returns:
        Formatted string with document contents
    """
    if not documents:
        return "No relevant information found in the knowledge base."
    
    formatted_parts = []
    for i, doc in enumerate(documents, 1):
        source = doc.metadata.get("source", "Unknown")
        content = doc.page_content.strip()
        formatted_parts.append(f"[Source {i}: {source}]\n{content}")
    
    return "\n\n---\n\n".join(formatted_parts)

