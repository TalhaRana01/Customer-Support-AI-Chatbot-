"""
Analytics Tracker Module
Tracks conversation metrics, sentiment trends, and escalation patterns.
"""
import os
import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy import create_engine, Column, String, DateTime, Float, Integer, Text, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker


Base = declarative_base()


class ConversationLog(Base):
    """Conversation analytics log entry."""
    __tablename__ = "conversation_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    thread_id = Column(String(100), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Message details
    user_message = Column(Text, nullable=False)
    bot_response = Column(Text, nullable=True)
    intent = Column(String(50), nullable=True)
    
    # Sentiment analysis
    sentiment_level = Column(String(20), nullable=True)
    sentiment_score = Column(Float, nullable=True)
    emotion = Column(String(50), nullable=True)
    
    # Escalation tracking
    was_escalated = Column(Boolean, default=False)
    escalation_reason = Column(String(200), nullable=True)
    priority_boost = Column(Integer, default=0)
    
    # Resolution tracking
    resolved = Column(Boolean, default=False)
    resolution_time_seconds = Column(Integer, nullable=True)
    
    # Ticket tracking
    ticket_created = Column(Boolean, default=False)
    ticket_id = Column(String(50), nullable=True)


class DailySummary(Base):
    """Daily aggregated analytics."""
    __tablename__ = "daily_summaries"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(DateTime, nullable=False, unique=True, index=True)
    
    total_conversations = Column(Integer, default=0)
    total_messages = Column(Integer, default=0)
    
    # Sentiment breakdown
    very_negative_count = Column(Integer, default=0)
    negative_count = Column(Integer, default=0)
    neutral_count = Column(Integer, default=0)
    positive_count = Column(Integer, default=0)
    very_positive_count = Column(Integer, default=0)
    
    avg_sentiment_score = Column(Float, default=0.0)
    
    # Intent breakdown
    faq_count = Column(Integer, default=0)
    order_count = Column(Integer, default=0)
    complaint_count = Column(Integer, default=0)
    escalation_count = Column(Integer, default=0)
    
    # Tickets
    tickets_created = Column(Integer, default=0)
    auto_escalations = Column(Integer, default=0)


def get_engine():
    """Get SQLAlchemy engine for analytics database."""
    db_path = os.getenv("ANALYTICS_DATABASE_PATH", "./data/analytics.db")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    return create_engine(f"sqlite:///{db_path}")


def init_analytics_db():
    """Initialize analytics database tables."""
    engine = get_engine()
    Base.metadata.create_all(engine)
    return engine


def get_session():
    """Get database session."""
    engine = init_analytics_db()
    Session = sessionmaker(bind=engine)
    return Session()


class AnalyticsTracker:
    """
    Tracks and logs conversation analytics.
    """
    
    def __init__(self):
        """Initialize the analytics tracker."""
        self.session = get_session()
    
    def log_message(
        self,
        thread_id: str,
        user_message: str,
        bot_response: Optional[str] = None,
        intent: Optional[str] = None,
        sentiment_level: Optional[str] = None,
        sentiment_score: Optional[float] = None,
        emotion: Optional[str] = None,
        was_escalated: bool = False,
        escalation_reason: Optional[str] = None,
        priority_boost: int = 0,
        ticket_created: bool = False,
        ticket_id: Optional[str] = None
    ) -> ConversationLog:
        """
        Log a conversation message with analytics data.
        
        Returns:
            Created ConversationLog entry
        """
        log_entry = ConversationLog(
            thread_id=thread_id,
            user_message=user_message,
            bot_response=bot_response,
            intent=intent,
            sentiment_level=sentiment_level,
            sentiment_score=sentiment_score,
            emotion=emotion,
            was_escalated=was_escalated,
            escalation_reason=escalation_reason,
            priority_boost=priority_boost,
            ticket_created=ticket_created,
            ticket_id=ticket_id
        )
        
        try:
            self.session.add(log_entry)
            self.session.commit()
            return log_entry
        except Exception as e:
            self.session.rollback()
            print(f"Analytics logging error: {e}")
            return log_entry
    
    def get_recent_logs(self, limit: int = 100) -> List[ConversationLog]:
        """Get recent conversation logs."""
        return (
            self.session.query(ConversationLog)
            .order_by(ConversationLog.timestamp.desc())
            .limit(limit)
            .all()
        )
    
    def get_thread_logs(self, thread_id: str) -> List[ConversationLog]:
        """Get all logs for a specific thread."""
        return (
            self.session.query(ConversationLog)
            .filter(ConversationLog.thread_id == thread_id)
            .order_by(ConversationLog.timestamp.asc())
            .all()
        )
    
    def close(self):
        """Close the database session."""
        self.session.close()


def get_analytics_summary(days: int = 7) -> Dict[str, Any]:
    """
    Get analytics summary for the specified number of days.
    
    Args:
        days: Number of days to include in summary
        
    Returns:
        Dictionary with analytics summary
    """
    session = get_session()
    
    try:
        start_date = datetime.utcnow() - timedelta(days=days)
        
        logs = (
            session.query(ConversationLog)
            .filter(ConversationLog.timestamp >= start_date)
            .all()
        )
        
        if not logs:
            return {
                "period_days": days,
                "total_messages": 0,
                "unique_threads": 0,
                "sentiment_breakdown": {},
                "intent_breakdown": {},
                "escalation_rate": 0,
                "avg_sentiment": 0,
                "emotion_breakdown": {},
                "recent_escalations": []
            }
        
        # Calculate metrics
        total_messages = len(logs)
        unique_threads = len(set(log.thread_id for log in logs))
        
        # Sentiment breakdown
        sentiment_counts = {}
        sentiment_scores = []
        for log in logs:
            if log.sentiment_level:
                sentiment_counts[log.sentiment_level] = sentiment_counts.get(log.sentiment_level, 0) + 1
            if log.sentiment_score is not None:
                sentiment_scores.append(log.sentiment_score)
        
        avg_sentiment = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0
        
        # Intent breakdown
        intent_counts = {}
        for log in logs:
            if log.intent:
                intent_counts[log.intent] = intent_counts.get(log.intent, 0) + 1
        
        # Emotion breakdown
        emotion_counts = {}
        for log in logs:
            if log.emotion:
                emotion_counts[log.emotion] = emotion_counts.get(log.emotion, 0) + 1
        
        # Escalation metrics
        escalations = [log for log in logs if log.was_escalated]
        escalation_rate = (len(escalations) / total_messages * 100) if total_messages > 0 else 0
        
        # Recent escalations
        recent_escalations = [
            {
                "timestamp": log.timestamp.isoformat(),
                "message": log.user_message[:100] + "..." if len(log.user_message) > 100 else log.user_message,
                "emotion": log.emotion,
                "reason": log.escalation_reason
            }
            for log in sorted(escalations, key=lambda x: x.timestamp, reverse=True)[:5]
        ]
        
        # Tickets created
        tickets = [log for log in logs if log.ticket_created]
        
        return {
            "period_days": days,
            "total_messages": total_messages,
            "unique_threads": unique_threads,
            "sentiment_breakdown": sentiment_counts,
            "intent_breakdown": intent_counts,
            "escalation_rate": round(escalation_rate, 2),
            "total_escalations": len(escalations),
            "avg_sentiment": round(avg_sentiment, 3),
            "emotion_breakdown": emotion_counts,
            "tickets_created": len(tickets),
            "recent_escalations": recent_escalations
        }
        
    finally:
        session.close()


def get_hourly_sentiment_trend(hours: int = 24) -> List[Dict[str, Any]]:
    """
    Get hourly sentiment trend data.
    
    Args:
        hours: Number of hours to include
        
    Returns:
        List of hourly sentiment data points
    """
    session = get_session()
    
    try:
        start_time = datetime.utcnow() - timedelta(hours=hours)
        
        logs = (
            session.query(ConversationLog)
            .filter(ConversationLog.timestamp >= start_time)
            .filter(ConversationLog.sentiment_score.isnot(None))
            .order_by(ConversationLog.timestamp.asc())
            .all()
        )
        
        # Group by hour
        hourly_data = {}
        for log in logs:
            hour_key = log.timestamp.replace(minute=0, second=0, microsecond=0)
            if hour_key not in hourly_data:
                hourly_data[hour_key] = {"scores": [], "count": 0}
            hourly_data[hour_key]["scores"].append(log.sentiment_score)
            hourly_data[hour_key]["count"] += 1
        
        # Calculate averages
        result = []
        for hour, data in sorted(hourly_data.items()):
            avg_score = sum(data["scores"]) / len(data["scores"]) if data["scores"] else 0
            result.append({
                "hour": hour.isoformat(),
                "avg_sentiment": round(avg_score, 3),
                "message_count": data["count"]
            })
        
        return result
        
    finally:
        session.close()

