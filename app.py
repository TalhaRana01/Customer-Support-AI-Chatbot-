"""
Customer Support AI Chatbot - Streamlit Frontend
"""
import os
import uuid
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Customer Support AI",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS for beautiful UI
st.markdown("""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Global styles */
    .stApp {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Main container */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 800px;
    }
    
    /* Header styling */
    .header-container {
        text-align: center;
        padding: 1.5rem 0;
        margin-bottom: 1rem;
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .header-title {
        font-size: 2rem;
        font-weight: 700;
        color: #e94560;
        margin: 0;
        letter-spacing: -0.5px;
    }
    
    .header-subtitle {
        font-size: 0.95rem;
        color: #a0a0a0;
        margin-top: 0.5rem;
    }
    
    /* Chat container */
    .chat-container {
        background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        min-height: 400px;
        max-height: 500px;
        overflow-y: auto;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Message bubbles */
    .message-user {
        background: linear-gradient(135deg, #e94560 0%, #c73e54 100%);
        color: white;
        padding: 12px 16px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0;
        margin-left: 20%;
        font-size: 0.95rem;
        box-shadow: 0 2px 8px rgba(233, 69, 96, 0.3);
    }
    
    .message-bot {
        background: linear-gradient(135deg, #16213e 0%, #1a1a2e 100%);
        color: #e0e0e0;
        padding: 12px 16px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 0;
        margin-right: 20%;
        font-size: 0.95rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .message-bot strong {
        color: #e94560;
    }
    
    /* Input area */
    .stTextInput > div > div > input {
        background: #1a1a2e !important;
        border: 2px solid #0f3460 !important;
        border-radius: 12px !important;
        color: white !important;
        font-family: 'Outfit', sans-serif !important;
        padding: 12px 16px !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #e94560 !important;
        box-shadow: 0 0 0 2px rgba(233, 69, 96, 0.2) !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #666 !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #e94560 0%, #c73e54 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem 2rem !important;
        font-weight: 600 !important;
        font-family: 'Outfit', sans-serif !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(233, 69, 96, 0.4) !important;
    }
    
    /* Sidebar */
    .css-1d391kg, [data-testid="stSidebar"] {
        background: #0f0f1a !important;
    }
    
    /* Quick actions */
    .quick-action {
        background: rgba(233, 69, 96, 0.1);
        border: 1px solid rgba(233, 69, 96, 0.3);
        border-radius: 20px;
        padding: 8px 16px;
        margin: 4px;
        cursor: pointer;
        display: inline-block;
        font-size: 0.85rem;
        color: #e94560;
        transition: all 0.2s ease;
    }
    
    .quick-action:hover {
        background: rgba(233, 69, 96, 0.2);
        border-color: #e94560;
    }
    
    /* Status indicator */
    .status-online {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 0.8rem;
        color: #4ade80;
    }
    
    .status-dot {
        width: 8px;
        height: 8px;
        background: #4ade80;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
</style>
""", unsafe_allow_html=True)


def initialize_session():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "thread_id" not in st.session_state:
        st.session_state.thread_id = str(uuid.uuid4())
    
    if "bot" not in st.session_state:
        try:
            from src.graph import CustomerSupportBot
            st.session_state.bot = CustomerSupportBot(use_memory=True)
        except Exception as e:
            st.error(f"Error initializing bot: {e}")
            st.session_state.bot = None
    
    if "kb_initialized" not in st.session_state:
        st.session_state.kb_initialized = False
    
    # Sentiment tracking
    if "last_sentiment" not in st.session_state:
        st.session_state.last_sentiment = {
            "level": "NEUTRAL",
            "score": 0.0,
            "emotion": "neutral"
        }


def initialize_knowledge_base():
    """Initialize the knowledge base if not already done."""
    if st.session_state.kb_initialized:
        return True
    
    try:
        from src.rag.vectorstore import initialize_vectorstore, get_vectorstore
        
        # Check if vectorstore already exists
        persist_dir = os.getenv("CHROMA_PERSIST_DIRECTORY", "./data/chroma_db")
        if Path(persist_dir).exists() and any(Path(persist_dir).iterdir()):
            st.session_state.kb_initialized = True
            return True
        
        # Initialize with knowledge base documents
        with st.spinner("Initializing knowledge base..."):
            initialize_vectorstore()
        
        st.session_state.kb_initialized = True
        return True
        
    except Exception as e:
        st.warning(f"Could not initialize knowledge base: {e}")
        return False


def render_header():
    """Render the chat header."""
    st.markdown("""
    <div class="header-container">
        <h1 class="header-title">🤖 Customer Support AI</h1>
        <p class="header-subtitle">Powered by LangChain & LangGraph</p>
        <div class="status-online">
            <span class="status-dot"></span>
            Online - Ready to help
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_chat_messages():
    """Render chat message history."""
    for message in st.session_state.messages:
        role = message["role"]
        content = message["content"]
        
        if role == "user":
            st.markdown(f'<div class="message-user">{content}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="message-bot">{content}</div>', unsafe_allow_html=True)


def render_quick_actions():
    """Render quick action buttons."""
    st.markdown("**Quick Actions:**")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📦 Track Order", use_container_width=True):
            return "I want to track my order"
    
    with col2:
        if st.button("🔄 Return Policy", use_container_width=True):
            return "What is your return policy?"
    
    with col3:
        if st.button("🎫 Create Ticket", use_container_width=True):
            return "I need to create a support ticket"
    
    col4, col5, col6 = st.columns(3)
    
    with col4:
        if st.button("📞 Contact Support", use_container_width=True):
            return "How can I contact support?"
    
    with col5:
        if st.button("🚚 Shipping Info", use_container_width=True):
            return "What are your shipping options?"
    
    with col6:
        if st.button("👤 Talk to Human", use_container_width=True):
            return "I want to speak with a human agent"
    
    return None


def process_message(user_input: str):
    """Process user message and get bot response."""
    if not user_input.strip():
        return
    
    # Add user message to history
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })
    
    # Get bot response
    if st.session_state.bot:
        try:
            with st.spinner("Thinking..."):
                response = st.session_state.bot.chat(
                    user_input,
                    thread_id=st.session_state.thread_id
                )
                
                # Update sentiment in session state
                sentiment = st.session_state.bot.get_last_sentiment()
                st.session_state.last_sentiment = sentiment
                
        except Exception as e:
            response = f"I apologize, but I encountered an error: {str(e)}. Please try again."
    else:
        response = "I'm sorry, but the support system is currently unavailable. Please try again later."
    
    # Add bot response to history
    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })


def get_sentiment_display(sentiment: dict) -> tuple:
    """Get emoji and color for sentiment display."""
    level = sentiment.get("level", "NEUTRAL")
    
    display_map = {
        "VERY_NEGATIVE": ("Angry", "#ff4444"),
        "NEGATIVE": ("Unhappy", "#ff8800"),
        "NEUTRAL": ("Neutral", "#888888"),
        "POSITIVE": ("Happy", "#44bb44"),
        "VERY_POSITIVE": ("Very Happy", "#00cc00")
    }
    
    return display_map.get(level, ("Neutral", "#888888"))


def render_sidebar():
    """Render sidebar with additional options."""
    with st.sidebar:
        st.markdown("### ⚙️ Settings")
        
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.thread_id = str(uuid.uuid4())
            st.session_state.last_sentiment = {"level": "NEUTRAL", "score": 0.0, "emotion": "neutral"}
            st.rerun()
        
        st.markdown("---")
        
        # Sentiment Indicator
        st.markdown("### Sentiment Monitor")
        sentiment = st.session_state.get("last_sentiment", {})
        label, color = get_sentiment_display(sentiment)
        emotion = sentiment.get("emotion", "neutral").title()
        score = sentiment.get("score", 0.0)
        
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {color}22 0%, {color}11 100%);
            border: 2px solid {color};
            border-radius: 12px;
            padding: 1rem;
            text-align: center;
        ">
            <div style="font-size: 1.5rem; color: {color}; font-weight: 600;">{label}</div>
            <div style="font-size: 0.85rem; color: #888; margin-top: 4px;">
                {emotion} (Score: {score:.2f})
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Analytics Link
        st.markdown("### Analytics")
        st.page_link("pages/analytics.py", label="View Dashboard", icon="📊")
        
        st.markdown("---")
        
        st.markdown("### Session Info")
        st.text(f"Thread ID: {st.session_state.thread_id[:8]}...")
        st.text(f"Messages: {len(st.session_state.messages)}")
        
        st.markdown("---")
        
        st.markdown("### Sample Order IDs")
        st.code("ORDER-12345\nORDER-67890\nORDER-11111")
        
        st.markdown("---")
        
        st.markdown("### About")
        st.markdown("""
        AI-powered support chatbot:
        - Order tracking
        - Returns & refunds
        - Support tickets
        - FAQ & policies
        - Sentiment detection
        - Auto-escalation
        """)


def main():
    """Main application entry point."""
    # Initialize session
    initialize_session()
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        st.error("⚠️ Please set your OPENAI_API_KEY in the .env file to use this chatbot.")
        st.code("""
# Create a .env file with:
OPENAI_API_KEY=your_api_key_here
        """)
        return
    
    # Initialize knowledge base
    initialize_knowledge_base()
    
    # Render UI components
    render_header()
    render_sidebar()
    
    # Chat container
    chat_container = st.container()
    
    with chat_container:
        # Render existing messages
        render_chat_messages()
        
        # Show welcome message if no messages
        if not st.session_state.messages:
            st.markdown("""
            <div class="message-bot">
                👋 <strong>Welcome!</strong> I'm your AI customer support assistant. 
                I can help you with order tracking, returns, shipping questions, and more.
                <br><br>
                How can I assist you today?
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick actions
    quick_action = render_quick_actions()
    if quick_action:
        process_message(quick_action)
        st.rerun()
    
    st.markdown("---")
    
    # Chat input
    user_input = st.chat_input("Type your message here...")
    
    if user_input:
        process_message(user_input)
        st.rerun()


if __name__ == "__main__":
    main()

