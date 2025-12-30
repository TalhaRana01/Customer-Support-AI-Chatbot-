"""
Script to initialize the knowledge base vector store.
Run this before starting the chatbot for the first time.
"""
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def main():
    """Initialize the knowledge base."""
    print("=" * 50)
    print("Knowledge Base Initialization")
    print("=" * 50)
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("\n[ERROR] OPENAI_API_KEY not found in environment variables.")
        print("Please create a .env file with your OpenAI API key:")
        print("  OPENAI_API_KEY=your_key_here")
        return
    
    print("\n[INFO] Loading documents from knowledge base...")
    
    try:
        from src.rag.vectorstore import initialize_vectorstore
        
        # Initialize vector store
        vectorstore = initialize_vectorstore(
            knowledge_base_path="./data/knowledge_base",
            chunk_size=500,
            chunk_overlap=50
        )
        
        print("\n[SUCCESS] Knowledge base initialized successfully!")
        print(f"   Persist directory: {os.getenv('CHROMA_PERSIST_DIRECTORY', './data/chroma_db')}")
        
    except Exception as e:
        print(f"\n[ERROR] Error initializing knowledge base: {e}")
        raise


if __name__ == "__main__":
    main()

