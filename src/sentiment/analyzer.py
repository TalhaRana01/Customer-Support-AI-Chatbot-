"""
Sentiment Analysis Module
Detects customer mood and emotional state from messages.
"""
import os
from enum import Enum
from typing import NamedTuple
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage


class SentimentLevel(Enum):
    """Sentiment levels for customer messages."""
    VERY_NEGATIVE = -2  # Angry, frustrated, threatening
    NEGATIVE = -1       # Disappointed, unhappy, complaining
    NEUTRAL = 0         # Normal inquiry, no strong emotion
    POSITIVE = 1        # Satisfied, happy
    VERY_POSITIVE = 2   # Very happy, praising, grateful


class SentimentResult(NamedTuple):
    """Result of sentiment analysis."""
    level: SentimentLevel
    score: float  # -1.0 to 1.0
    emotion: str  # Primary emotion detected
    needs_escalation: bool  # Auto-escalate flag
    priority_boost: int  # Priority increase (0-3)
    confidence: float  # Confidence score 0-1


SENTIMENT_SYSTEM_PROMPT = """You are a sentiment analyzer for customer support messages.
Analyze the customer's message and determine their emotional state.

Respond in this EXACT format (one line each):
LEVEL: [VERY_NEGATIVE|NEGATIVE|NEUTRAL|POSITIVE|VERY_POSITIVE]
SCORE: [number from -1.0 to 1.0]
EMOTION: [primary emotion: angry, frustrated, disappointed, neutral, curious, satisfied, happy, grateful]
ESCALATE: [YES|NO]
PRIORITY_BOOST: [0|1|2|3]
CONFIDENCE: [0.0 to 1.0]

Guidelines:
- VERY_NEGATIVE: Contains profanity, threats, extreme frustration, ALL CAPS anger
- NEGATIVE: Complaints, disappointment, unhappiness, demanding tone
- NEUTRAL: Normal questions, no strong emotion
- POSITIVE: Satisfied expressions, thanks
- VERY_POSITIVE: Strong praise, enthusiasm, gratitude

Escalation triggers (ESCALATE: YES):
- Threats to cancel, sue, or report
- Multiple exclamation marks with negative tone
- Profanity or abusive language
- Repeated complaints (mentioning previous issues)
- Expressing extreme frustration

Priority boost:
- 0: Neutral or positive
- 1: Mild negative (disappointed)
- 2: Negative (frustrated, complaining)
- 3: Very negative (angry, threatening)
"""


def get_llm():
    """Get configured LLM for sentiment analysis."""
    model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    return ChatOpenAI(model=model, temperature=0)


def analyze_sentiment(message: str) -> SentimentResult:
    """
    Analyze sentiment of a customer message.
    
    Args:
        message: Customer message text
        
    Returns:
        SentimentResult with detected sentiment details
    """
    if not message or not message.strip():
        return SentimentResult(
            level=SentimentLevel.NEUTRAL,
            score=0.0,
            emotion="neutral",
            needs_escalation=False,
            priority_boost=0,
            confidence=1.0
        )
    
    # Quick keyword-based pre-check for common patterns
    message_lower = message.lower()
    
    # Check for obvious anger indicators
    anger_keywords = ["terrible", "worst", "hate", "awful", "disgusting", "unacceptable", 
                      "ridiculous", "outrageous", "furious", "never again"]
    threat_keywords = ["sue", "lawyer", "refund now", "cancel", "report", "bbb", 
                       "social media", "review"]
    
    has_anger = any(word in message_lower for word in anger_keywords)
    has_threat = any(word in message_lower for word in threat_keywords)
    has_caps_anger = len([c for c in message if c.isupper()]) > len(message) * 0.5 and len(message) > 10
    
    # Fast path for obvious cases
    if has_threat or (has_anger and has_caps_anger):
        return SentimentResult(
            level=SentimentLevel.VERY_NEGATIVE,
            score=-0.9,
            emotion="angry",
            needs_escalation=True,
            priority_boost=3,
            confidence=0.85
        )
    
    # Use LLM for nuanced analysis
    try:
        llm = get_llm()
        
        response = llm.invoke([
            SystemMessage(content=SENTIMENT_SYSTEM_PROMPT),
            HumanMessage(content=f"Analyze this message:\n\n{message}")
        ])
        
        result_text = response.content.strip()
        
        # Parse response
        lines = result_text.split('\n')
        parsed = {}
        for line in lines:
            if ':' in line:
                key, value = line.split(':', 1)
                parsed[key.strip().upper()] = value.strip()
        
        # Extract values with defaults
        level_str = parsed.get('LEVEL', 'NEUTRAL')
        try:
            level = SentimentLevel[level_str]
        except KeyError:
            level = SentimentLevel.NEUTRAL
        
        try:
            score = float(parsed.get('SCORE', '0'))
            score = max(-1.0, min(1.0, score))
        except ValueError:
            score = 0.0
        
        emotion = parsed.get('EMOTION', 'neutral').lower()
        needs_escalation = parsed.get('ESCALATE', 'NO').upper() == 'YES'
        
        try:
            priority_boost = int(parsed.get('PRIORITY_BOOST', '0'))
            priority_boost = max(0, min(3, priority_boost))
        except ValueError:
            priority_boost = 0
        
        try:
            confidence = float(parsed.get('CONFIDENCE', '0.8'))
            confidence = max(0.0, min(1.0, confidence))
        except ValueError:
            confidence = 0.8
        
        return SentimentResult(
            level=level,
            score=score,
            emotion=emotion,
            needs_escalation=needs_escalation,
            priority_boost=priority_boost,
            confidence=confidence
        )
        
    except Exception as e:
        print(f"Sentiment analysis error: {e}")
        # Return neutral on error
        return SentimentResult(
            level=SentimentLevel.NEUTRAL,
            score=0.0,
            emotion="neutral",
            needs_escalation=False,
            priority_boost=0,
            confidence=0.5
        )


def get_sentiment_emoji(level: SentimentLevel) -> str:
    """Get emoji representation of sentiment level."""
    emoji_map = {
        SentimentLevel.VERY_NEGATIVE: "😠",
        SentimentLevel.NEGATIVE: "😟",
        SentimentLevel.NEUTRAL: "😐",
        SentimentLevel.POSITIVE: "🙂",
        SentimentLevel.VERY_POSITIVE: "😄"
    }
    return emoji_map.get(level, "😐")


def get_sentiment_color(level: SentimentLevel) -> str:
    """Get color code for sentiment level."""
    color_map = {
        SentimentLevel.VERY_NEGATIVE: "#ff4444",
        SentimentLevel.NEGATIVE: "#ff8800",
        SentimentLevel.NEUTRAL: "#888888",
        SentimentLevel.POSITIVE: "#44bb44",
        SentimentLevel.VERY_POSITIVE: "#00cc00"
    }
    return color_map.get(level, "#888888")

