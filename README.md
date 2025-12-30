# 🤖 Customer Support AI Chatbot

An intelligent, production-ready customer support chatbot powered by **LangChain** and **LangGraph** with sentiment analysis, auto-escalation, and analytics dashboard.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-0.3.14-green.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-0.2.60-purple.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.41-red.svg)

---

## ✨ Features

### Core Capabilities
- **LangGraph Stateful Workflow** - Conditional routing based on user intent
- **RAG System** - Knowledge base search using ChromaDB vector store
- **Custom Tools** - Ticket creation, order status lookup, human escalation
- **Conversation Memory** - Multi-turn chat with context persistence

### Advanced Features
- **Sentiment Analysis** - Real-time customer mood detection
- **Auto-Escalation** - Automatic escalation for angry/frustrated customers
- **Priority Boosting** - Sentiment-aware ticket prioritization
- **Analytics Dashboard** - Performance metrics and insights

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ Chat UI     │  │ Sentiment   │  │ Analytics Dashboard │  │
│  │             │  │ Monitor     │  │                     │  │
│  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘  │
└─────────┼────────────────┼─────────────────────┼────────────┘
          │                │                     │
          ▼                ▼                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   LangGraph Workflow                         │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌────────┐ │
│  │ Router   │───►│ RAG Node │───►│ Response │───►│  END   │ │
│  │ + Sent.  │    └──────────┘    │ Generator│    └────────┘ │
│  │ Analysis │    ┌──────────┐    └──────────┘               │
│  └────┬─────┘───►│ Tools    │────────┘                      │
│       │          │ Node     │                               │
│       │          └──────────┘                               │
└───────┼─────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────┐
│                    External Services                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────────┐  │
│  │ OpenAI   │  │ ChromaDB │  │ SQLite   │  │ Analytics   │  │
│  │ GPT-4    │  │ Vectors  │  │ Tickets  │  │ Database    │  │
│  └──────────┘  └──────────┘  └──────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
customer-support-bot/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
├── README.md                   # Project documentation
│
├── src/                        # Source code
│   ├── __init__.py
│   ├── graph.py                # LangGraph workflow definition
│   │
│   ├── nodes/                  # Graph nodes
│   │   ├── __init__.py
│   │   ├── router.py           # Intent classification + sentiment
│   │   ├── rag.py              # RAG retrieval node
│   │   ├── tools.py            # Tool execution node
│   │   └── response.py         # Response generation node
│   │
│   ├── tools/                  # Custom tools
│   │   ├── __init__.py
│   │   ├── ticket.py           # Support ticket creation
│   │   └── order_status.py     # Order lookup tool
│   │
│   ├── rag/                    # RAG system
│   │   ├── __init__.py
│   │   ├── vectorstore.py      # ChromaDB setup
│   │   └── retriever.py        # Document retrieval
│   │
│   ├── memory/                 # State management
│   │   ├── __init__.py
│   │   └── conversation.py     # Conversation state schema
│   │
│   ├── sentiment/              # Sentiment analysis
│   │   ├── __init__.py
│   │   └── analyzer.py         # Mood detection module
│   │
│   └── analytics/              # Analytics tracking
│       ├── __init__.py
│       └── tracker.py          # Metrics & logging
│
├── pages/                      # Streamlit pages
│   └── analytics.py            # Analytics dashboard
│
├── data/                       # Data files
│   ├── knowledge_base/         # FAQ & policy documents
│   │   ├── faq.txt
│   │   ├── policies.txt
│   │   └── products.txt
│   ├── chroma_db/              # Vector store (gitignored)
│   ├── tickets.db              # Tickets database (gitignored)
│   └── analytics.db            # Analytics database (gitignored)
│
├── scripts/                    # Utility scripts
│   ├── init_kb.py              # Initialize knowledge base
│   └── test_bot.py             # Terminal testing
│
└── tests/                      # Test files
    ├── __init__.py
    └── test_graph.py           # Unit tests
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- OpenAI API key

### 1. Clone & Install

```bash
# Clone the repository
git clone <repository-url>
cd customer-support-bot

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the project root:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional - Model Configuration
OPENAI_MODEL=gpt-3.5-turbo
EMBEDDING_MODEL=text-embedding-3-small

# Optional - Database Paths
CHROMA_PERSIST_DIRECTORY=./data/chroma_db
SQLITE_DATABASE_PATH=./data/tickets.db
ANALYTICS_DATABASE_PATH=./data/analytics.db
```

### 3. Initialize Knowledge Base

```bash
python scripts/init_kb.py
```

### 4. Run the Application

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## 💬 Usage Examples

### Basic Queries

| Query Type | Example |
|------------|---------|
| FAQ | "What is your return policy?" |
| Order Tracking | "Where is my order ORDER-12345?" |
| Shipping | "How long does shipping take?" |
| Contact | "How can I reach customer support?" |

### Ticket Creation

```
User: My product arrived damaged and I need a replacement
Bot: [Creates HIGH priority ticket with sentiment-based urgency]
```

### Auto-Escalation (Sentiment Triggered)

```
User: This is UNACCEPTABLE! I've been waiting for 3 weeks and NO ONE is helping me!
Bot: [Detects angry sentiment → Auto-escalates to human agent]
```

---

## 🎯 Sentiment Analysis

The bot analyzes customer sentiment in real-time:

| Level | Description | Action |
|-------|-------------|--------|
| 😠 Very Negative | Angry, threatening | Auto-escalate, URGENT priority |
| 😟 Negative | Disappointed, frustrated | HIGH priority ticket |
| 😐 Neutral | Normal inquiry | Standard handling |
| 🙂 Positive | Satisfied | Standard handling |
| 😄 Very Positive | Happy, grateful | Standard handling |

---

## 📊 Analytics Dashboard

Access the analytics dashboard via sidebar → "View Dashboard"

**Metrics Available:**
- Total messages & conversations
- Sentiment distribution
- Intent breakdown (FAQ, Order, Complaint, etc.)
- Emotion analysis
- Escalation rate
- Recent escalations list
- Time-based filtering (1/7/14/30 days)

---

## 🛠️ Development

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src
```

### Terminal Testing

```bash
python scripts/test_bot.py
```

### Adding Knowledge Base Documents

1. Add `.txt` files to `data/knowledge_base/`
2. Re-run `python scripts/init_kb.py`
3. Restart the application

---

## 📦 Tech Stack

| Component | Technology |
|-----------|------------|
| LLM Framework | LangChain 0.3.14 |
| Workflow Engine | LangGraph 0.2.60 |
| LLM Provider | OpenAI GPT-3.5/GPT-4 |
| Vector Database | ChromaDB |
| SQL Database | SQLite |
| Frontend | Streamlit |
| Embeddings | OpenAI text-embedding-3-small |

---

## 🔧 Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | Required | OpenAI API key |
| `OPENAI_MODEL` | gpt-3.5-turbo | LLM model to use |
| `EMBEDDING_MODEL` | text-embedding-3-small | Embeddings model |
| `CHROMA_PERSIST_DIRECTORY` | ./data/chroma_db | Vector store path |
| `SQLITE_DATABASE_PATH` | ./data/tickets.db | Tickets DB path |
| `ANALYTICS_DATABASE_PATH` | ./data/analytics.db | Analytics DB path |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.

---

## 🙏 Acknowledgments

- [LangChain](https://langchain.com/) - LLM application framework
- [LangGraph](https://langchain-ai.github.io/langgraph/) - Stateful agent workflows
- [Streamlit](https://streamlit.io/) - Frontend framework
- [ChromaDB](https://www.trychroma.com/) - Vector database

---

Made with ❤️ using LangChain & LangGraph
