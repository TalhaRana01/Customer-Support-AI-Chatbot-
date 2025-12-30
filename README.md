# Customer Support AI Chatbot

LangChain aur LangGraph se powered intelligent customer support chatbot.

## Features

- **LangGraph Workflow**: Stateful conversation management with conditional routing
- **RAG System**: Knowledge base search using ChromaDB
- **Custom Tools**: Ticket creation, order status lookup
- **Memory**: Conversation history persistence

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Variables

Create a `.env` file in the project root:

```env
# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Model Configuration
OPENAI_MODEL=gpt-3.5-turbo
EMBEDDING_MODEL=text-embedding-3-small

# ChromaDB Configuration
CHROMA_PERSIST_DIRECTORY=./data/chroma_db

# SQLite Database
SQLITE_DATABASE_PATH=./data/tickets.db
```

### 3. Initialize Knowledge Base

Knowledge base documents are in `data/knowledge_base/` folder. Add your FAQ and policy documents there.

### 4. Run the Application

```bash
streamlit run app.py
```

## Project Structure

```
├── app.py                    # Streamlit frontend
├── requirements.txt          # Dependencies
├── src/
│   ├── graph.py              # LangGraph workflow
│   ├── nodes/                # Graph nodes
│   ├── tools/                # Custom tools
│   ├── rag/                  # RAG system
│   └── memory/               # State management
├── data/
│   └── knowledge_base/       # FAQ documents
└── tests/
```

## Usage

1. Start the chatbot using `streamlit run app.py`
2. Ask questions about orders, policies, or create support tickets
3. The bot will automatically route your query to the appropriate handler

## Example Queries

- "What is your return policy?"
- "Check order status for ORDER-12345"
- "I want to create a support ticket"
- "How can I track my order?"

