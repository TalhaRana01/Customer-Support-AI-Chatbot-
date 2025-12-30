"""
Tests for Customer Support Chatbot
"""
import os
import sys
import pytest
from unittest.mock import patch, MagicMock

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestIntentRouter:
    """Tests for intent router functionality."""
    
    def test_router_classifies_faq_intent(self):
        """Test that FAQ questions are classified correctly."""
        from src.nodes.router import router_node
        from langchain_core.messages import HumanMessage
        
        state = {
            "messages": [HumanMessage(content="What is your return policy?")],
            "intent": "",
            "context": "",
            "current_tool": "",
            "ticket_id": ""
        }
        
        # This test requires OpenAI API key
        if not os.getenv("OPENAI_API_KEY"):
            pytest.skip("OPENAI_API_KEY not set")
        
        result = router_node(state)
        assert result["intent"] in ["faq", "general"]
    
    def test_route_by_intent_faq(self):
        """Test routing for FAQ intent."""
        from src.nodes.router import route_by_intent
        
        state = {"intent": "faq"}
        assert route_by_intent(state) == "rag"
    
    def test_route_by_intent_order(self):
        """Test routing for order intent."""
        from src.nodes.router import route_by_intent
        
        state = {"intent": "order"}
        assert route_by_intent(state) == "tools"
    
    def test_route_by_intent_complaint(self):
        """Test routing for complaint intent."""
        from src.nodes.router import route_by_intent
        
        state = {"intent": "complaint"}
        assert route_by_intent(state) == "tools"
    
    def test_route_by_intent_escalate(self):
        """Test routing for escalate intent."""
        from src.nodes.router import route_by_intent
        
        state = {"intent": "escalate"}
        assert route_by_intent(state) == "tools"


class TestTools:
    """Tests for custom tools."""
    
    def test_extract_order_id(self):
        """Test order ID extraction from text."""
        from src.nodes.tools import extract_order_id
        
        assert extract_order_id("Where is ORDER-12345?") == "12345"
        assert extract_order_id("order #67890") == "67890"
        assert extract_order_id("check 11111") == "11111"
    
    def test_get_order_status_known_order(self):
        """Test order status for known order."""
        from src.tools.order_status import get_order_status
        
        result = get_order_status.invoke({"order_id": "ORDER-12345"})
        
        assert "ORDER-12345" in result
        assert "shipped" in result.lower() or "status" in result.lower()
    
    def test_get_order_status_unknown_order(self):
        """Test order status for unknown order format."""
        from src.tools.order_status import get_order_status
        
        result = get_order_status.invoke({"order_id": "12345"})
        
        # Should still work with normalized ID
        assert "ORDER-12345" in result
    
    def test_create_ticket(self):
        """Test ticket creation."""
        from src.tools.ticket import create_ticket
        
        result = create_ticket.invoke({
            "title": "Test Issue",
            "description": "This is a test ticket",
            "priority": "medium"
        })
        
        assert "TKT-" in result
        assert "successfully" in result.lower() or "created" in result.lower()
    
    def test_escalate_to_human(self):
        """Test escalation to human agent."""
        from src.tools.ticket import escalate_to_human
        
        result = escalate_to_human.invoke({"reason": "Complex issue"})
        
        assert "ESC-" in result
        assert "agent" in result.lower() or "escalat" in result.lower()


class TestRAG:
    """Tests for RAG system."""
    
    def test_format_documents_empty(self):
        """Test formatting empty documents."""
        from src.rag.retriever import format_documents
        
        result = format_documents([])
        assert "No relevant information" in result
    
    def test_format_documents_with_docs(self):
        """Test formatting documents with content."""
        from src.rag.retriever import format_documents
        from langchain_core.documents import Document
        
        docs = [
            Document(page_content="Test content 1", metadata={"source": "test1.txt"}),
            Document(page_content="Test content 2", metadata={"source": "test2.txt"})
        ]
        
        result = format_documents(docs)
        
        assert "Test content 1" in result
        assert "Test content 2" in result
        assert "Source" in result


class TestConversationState:
    """Tests for conversation state management."""
    
    def test_initial_state(self):
        """Test initial state creation."""
        from src.memory.conversation import get_initial_state
        
        state = get_initial_state()
        
        assert state["messages"] == []
        assert state["intent"] == ""
        assert state["context"] == ""
    
    def test_format_chat_history_empty(self):
        """Test formatting empty chat history."""
        from src.memory.conversation import format_chat_history
        
        result = format_chat_history([])
        assert result == "No previous conversation."
    
    def test_format_chat_history_with_messages(self):
        """Test formatting chat history with messages."""
        from src.memory.conversation import format_chat_history
        from langchain_core.messages import HumanMessage, AIMessage
        
        messages = [
            HumanMessage(content="Hello"),
            AIMessage(content="Hi there!")
        ]
        
        result = format_chat_history(messages)
        
        assert "Customer: Hello" in result
        assert "Assistant: Hi there!" in result


class TestGraphWorkflow:
    """Tests for LangGraph workflow."""
    
    def test_graph_creation(self):
        """Test that graph can be created."""
        from src.graph import create_support_graph
        
        workflow = create_support_graph()
        assert workflow is not None
    
    def test_compiled_graph(self):
        """Test that graph can be compiled."""
        from src.graph import get_compiled_graph
        
        graph = get_compiled_graph()
        assert graph is not None
    
    def test_bot_initialization(self):
        """Test CustomerSupportBot initialization."""
        from src.graph import CustomerSupportBot
        
        bot = CustomerSupportBot(use_memory=False)
        assert bot is not None
        assert bot.graph is not None


# Integration test (requires API key)
class TestIntegration:
    """Integration tests - require OpenAI API key."""
    
    @pytest.mark.skipif(
        not os.getenv("OPENAI_API_KEY"),
        reason="OPENAI_API_KEY not set"
    )
    def test_full_conversation_flow(self):
        """Test a complete conversation flow."""
        from src.graph import CustomerSupportBot
        
        bot = CustomerSupportBot(use_memory=False)
        
        # Test FAQ query
        response = bot.chat("What is your return policy?")
        assert response is not None
        assert len(response) > 0
    
    @pytest.mark.skipif(
        not os.getenv("OPENAI_API_KEY"),
        reason="OPENAI_API_KEY not set"
    )
    def test_order_lookup_flow(self):
        """Test order lookup flow."""
        from src.graph import CustomerSupportBot
        
        bot = CustomerSupportBot(use_memory=False)
        
        response = bot.chat("Where is my order ORDER-12345?")
        assert response is not None
        assert len(response) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

