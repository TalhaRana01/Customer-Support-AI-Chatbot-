"""
ChromaDB Vector Store Setup and Management
"""
import os
from pathlib import Path
from typing import Optional

from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import DirectoryLoader, TextLoader


def get_embeddings() -> OpenAIEmbeddings:
    """Get OpenAI embeddings model."""
    model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    return OpenAIEmbeddings(model=model)


def get_vectorstore(persist_directory: Optional[str] = None) -> Chroma:
    """
    Get or create ChromaDB vector store.
    
    Args:
        persist_directory: Directory to persist the vector store
        
    Returns:
        Chroma vector store instance
    """
    if persist_directory is None:
        persist_directory = os.getenv("CHROMA_PERSIST_DIRECTORY", "./data/chroma_db")
    
    embeddings = get_embeddings()
    
    vectorstore = Chroma(
        collection_name="customer_support_kb",
        embedding_function=embeddings,
        persist_directory=persist_directory
    )
    
    return vectorstore


def initialize_vectorstore(
    knowledge_base_path: str = "./data/knowledge_base",
    persist_directory: Optional[str] = None,
    chunk_size: int = 500,
    chunk_overlap: int = 50
) -> Chroma:
    """
    Initialize vector store with documents from knowledge base.
    
    Args:
        knowledge_base_path: Path to knowledge base documents
        persist_directory: Directory to persist the vector store
        chunk_size: Size of text chunks
        chunk_overlap: Overlap between chunks
        
    Returns:
        Initialized Chroma vector store
    """
    if persist_directory is None:
        persist_directory = os.getenv("CHROMA_PERSIST_DIRECTORY", "./data/chroma_db")
    
    # Create persist directory if it doesn't exist
    Path(persist_directory).mkdir(parents=True, exist_ok=True)
    
    # Load documents from knowledge base
    loader = DirectoryLoader(
        knowledge_base_path,
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )
    documents = loader.load()
    
    if not documents:
        print(f"Warning: No documents found in {knowledge_base_path}")
        return get_vectorstore(persist_directory)
    
    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    splits = text_splitter.split_documents(documents)
    
    print(f"Loaded {len(documents)} documents, split into {len(splits)} chunks")
    
    # Create vector store with documents
    embeddings = get_embeddings()
    
    vectorstore = Chroma.from_documents(
        documents=splits,
        embedding=embeddings,
        collection_name="customer_support_kb",
        persist_directory=persist_directory
    )
    
    print(f"Vector store initialized with {len(splits)} documents")
    
    return vectorstore

