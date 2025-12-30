"""
Analytics Dashboard - Customer Support Metrics
"""
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        font-family: 'Outfit', sans-serif;
    }
    
    .main .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
        text-align: center;
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #e94560;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #a0a0a0;
        margin-top: 0.5rem;
    }
    
    .sentiment-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    
    .sentiment-very-negative { background: #ff4444; color: white; }
    .sentiment-negative { background: #ff8800; color: white; }
    .sentiment-neutral { background: #888888; color: white; }
    .sentiment-positive { background: #44bb44; color: white; }
    .sentiment-very-positive { background: #00cc00; color: white; }
    
    .escalation-alert {
        background: linear-gradient(135deg, #ff4444 0%, #cc0000 100%);
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        color: white;
    }
    
    .header-title {
        font-size: 2rem;
        font-weight: 700;
        color: #e94560;
        margin-bottom: 0.5rem;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


def render_header():
    """Render dashboard header."""
    st.markdown("""
    <h1 class="header-title">📊 Analytics Dashboard</h1>
    <p style="color: #a0a0a0;">Customer Support Performance Metrics</p>
    """, unsafe_allow_html=True)
    st.markdown("---")


def render_metrics(summary: dict):
    """Render key metrics cards."""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Messages",
            value=summary.get("total_messages", 0),
            delta=None
        )
    
    with col2:
        st.metric(
            label="Unique Conversations",
            value=summary.get("unique_threads", 0),
            delta=None
        )
    
    with col3:
        escalation_rate = summary.get("escalation_rate", 0)
        st.metric(
            label="Escalation Rate",
            value=f"{escalation_rate}%",
            delta=None
        )
    
    with col4:
        avg_sentiment = summary.get("avg_sentiment", 0)
        sentiment_label = "Positive" if avg_sentiment > 0.2 else "Negative" if avg_sentiment < -0.2 else "Neutral"
        st.metric(
            label="Avg Sentiment",
            value=f"{avg_sentiment:.2f}",
            delta=sentiment_label
        )


def render_sentiment_chart(summary: dict):
    """Render sentiment breakdown chart."""
    st.subheader("Sentiment Distribution")
    
    sentiment_data = summary.get("sentiment_breakdown", {})
    
    if sentiment_data:
        import pandas as pd
        
        # Order sentiments correctly
        order = ["VERY_NEGATIVE", "NEGATIVE", "NEUTRAL", "POSITIVE", "VERY_POSITIVE"]
        colors = ["#ff4444", "#ff8800", "#888888", "#44bb44", "#00cc00"]
        
        df_data = []
        for sentiment in order:
            count = sentiment_data.get(sentiment, 0)
            df_data.append({
                "Sentiment": sentiment.replace("_", " ").title(),
                "Count": count
            })
        
        df = pd.DataFrame(df_data)
        
        st.bar_chart(df.set_index("Sentiment"))
    else:
        st.info("No sentiment data available yet.")


def render_intent_chart(summary: dict):
    """Render intent breakdown chart."""
    st.subheader("Query Types (Intents)")
    
    intent_data = summary.get("intent_breakdown", {})
    
    if intent_data:
        import pandas as pd
        
        df = pd.DataFrame([
            {"Intent": k.upper(), "Count": v}
            for k, v in intent_data.items()
        ])
        
        if not df.empty:
            st.bar_chart(df.set_index("Intent"))
    else:
        st.info("No intent data available yet.")


def render_emotion_breakdown(summary: dict):
    """Render emotion breakdown."""
    st.subheader("Emotion Analysis")
    
    emotion_data = summary.get("emotion_breakdown", {})
    
    if emotion_data:
        cols = st.columns(len(emotion_data))
        
        for i, (emotion, count) in enumerate(sorted(emotion_data.items(), key=lambda x: -x[1])):
            with cols[i % len(cols)]:
                emoji_map = {
                    "angry": "😠",
                    "frustrated": "😤",
                    "disappointed": "😞",
                    "neutral": "😐",
                    "curious": "🤔",
                    "satisfied": "😊",
                    "happy": "😄",
                    "grateful": "🙏"
                }
                emoji = emoji_map.get(emotion, "😐")
                st.metric(label=f"{emoji} {emotion.title()}", value=count)
    else:
        st.info("No emotion data available yet.")


def render_escalations(summary: dict):
    """Render recent escalations."""
    st.subheader("Recent Escalations")
    
    escalations = summary.get("recent_escalations", [])
    
    if escalations:
        for esc in escalations:
            with st.expander(f"⚠️ {esc.get('emotion', 'Unknown').title()} - {esc.get('timestamp', '')[:10]}"):
                st.write(f"**Message:** {esc.get('message', 'N/A')}")
                st.write(f"**Reason:** {esc.get('reason', 'N/A')}")
    else:
        st.success("No recent escalations! 🎉")


def render_quick_stats(summary: dict):
    """Render quick statistics."""
    st.subheader("Quick Stats")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Tickets Created",
            value=summary.get("tickets_created", 0)
        )
    
    with col2:
        st.metric(
            label="Total Escalations",
            value=summary.get("total_escalations", 0)
        )
    
    with col3:
        period = summary.get("period_days", 7)
        st.metric(
            label="Analysis Period",
            value=f"{period} days"
        )


def main():
    """Main dashboard entry point."""
    render_header()
    
    # Time period selector
    col1, col2 = st.columns([3, 1])
    with col2:
        days = st.selectbox(
            "Time Period",
            options=[1, 7, 14, 30],
            index=1,
            format_func=lambda x: f"Last {x} day{'s' if x > 1 else ''}"
        )
    
    # Get analytics data
    try:
        from src.analytics.tracker import get_analytics_summary
        summary = get_analytics_summary(days=days)
    except Exception as e:
        st.error(f"Error loading analytics: {e}")
        summary = {
            "total_messages": 0,
            "unique_threads": 0,
            "sentiment_breakdown": {},
            "intent_breakdown": {},
            "escalation_rate": 0,
            "avg_sentiment": 0
        }
    
    # Render dashboard sections
    render_metrics(summary)
    
    st.markdown("---")
    
    # Two column layout for charts
    col1, col2 = st.columns(2)
    
    with col1:
        render_sentiment_chart(summary)
    
    with col2:
        render_intent_chart(summary)
    
    st.markdown("---")
    
    render_emotion_breakdown(summary)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        render_escalations(summary)
    
    with col2:
        render_quick_stats(summary)
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: #666;'>Customer Support AI - Analytics Dashboard</p>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()

