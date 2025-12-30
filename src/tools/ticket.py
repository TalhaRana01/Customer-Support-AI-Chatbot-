"""
Support Ticket Management Tool
"""
import os
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any

from langchain_core.tools import tool
from sqlalchemy import create_engine, Column, String, DateTime, Text, Enum
from sqlalchemy.orm import declarative_base, sessionmaker
import enum


Base = declarative_base()


class TicketPriority(enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TicketStatus(enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class Ticket(Base):
    """Support Ticket Model"""
    __tablename__ = "tickets"
    
    id = Column(String, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    priority = Column(String(20), default="medium")
    status = Column(String(20), default="open")
    customer_email = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def get_engine():
    """Get SQLAlchemy engine."""
    db_path = os.getenv("SQLITE_DATABASE_PATH", "./data/tickets.db")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    return create_engine(f"sqlite:///{db_path}")


def init_db():
    """Initialize database tables."""
    engine = get_engine()
    Base.metadata.create_all(engine)
    return engine


def get_session():
    """Get database session."""
    engine = init_db()
    Session = sessionmaker(bind=engine)
    return Session()


@tool
def create_ticket(
    title: str,
    description: str,
    priority: str = "medium",
    customer_email: Optional[str] = None
) -> str:
    """
    Create a new support ticket for customer issues.
    
    Use this tool when a customer wants to file a complaint, report an issue,
    or request assistance that requires follow-up from a human agent.
    
    Args:
        title: Brief title describing the issue (max 200 characters)
        description: Detailed description of the customer's issue
        priority: Priority level - 'low', 'medium', 'high', or 'urgent'
        customer_email: Customer's email for follow-up (optional)
        
    Returns:
        Confirmation message with ticket ID
    """
    session = get_session()
    
    try:
        # Validate priority
        valid_priorities = ["low", "medium", "high", "urgent"]
        if priority.lower() not in valid_priorities:
            priority = "medium"
        
        # Generate ticket ID
        ticket_id = f"TKT-{uuid.uuid4().hex[:8].upper()}"
        
        # Create ticket
        ticket = Ticket(
            id=ticket_id,
            title=title[:200],  # Truncate if too long
            description=description,
            priority=priority.lower(),
            status="open",
            customer_email=customer_email
        )
        
        session.add(ticket)
        session.commit()
        
        return (
            f"Support ticket created successfully!\n\n"
            f"Ticket ID: {ticket_id}\n"
            f"Title: {title}\n"
            f"Priority: {priority.upper()}\n"
            f"Status: OPEN\n\n"
            f"Our support team will review your ticket and respond within 24-48 hours. "
            f"Please save your ticket ID for reference."
        )
        
    except Exception as e:
        session.rollback()
        return f"Error creating ticket: {str(e)}. Please try again or contact support directly."
    
    finally:
        session.close()


def get_all_tickets() -> List[Dict[str, Any]]:
    """
    Get all tickets from database.
    
    Returns:
        List of ticket dictionaries
    """
    session = get_session()
    
    try:
        tickets = session.query(Ticket).order_by(Ticket.created_at.desc()).all()
        
        return [
            {
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "priority": t.priority,
                "status": t.status,
                "customer_email": t.customer_email,
                "created_at": t.created_at.isoformat() if t.created_at else None,
                "updated_at": t.updated_at.isoformat() if t.updated_at else None
            }
            for t in tickets
        ]
        
    finally:
        session.close()


@tool
def escalate_to_human(reason: str) -> str:
    """
    Escalate the conversation to a human support agent.
    
    Use this tool when the customer's issue is too complex for automated handling,
    when they explicitly request to speak with a human, or when the issue requires
    human judgment or authorization.
    
    Args:
        reason: Reason for escalation to human agent
        
    Returns:
        Confirmation message about escalation
    """
    escalation_id = f"ESC-{uuid.uuid4().hex[:8].upper()}"
    
    return (
        f"I understand you need additional assistance. I'm escalating your conversation "
        f"to a human support agent.\n\n"
        f"Escalation ID: {escalation_id}\n"
        f"Reason: {reason}\n\n"
        f"A support agent will be with you shortly. During business hours (9 AM - 6 PM EST, "
        f"Monday-Friday), typical wait time is under 5 minutes. Outside business hours, "
        f"you'll receive a response via email within 24 hours.\n\n"
        f"Thank you for your patience!"
    )

