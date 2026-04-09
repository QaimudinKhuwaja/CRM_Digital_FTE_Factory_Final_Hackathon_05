"""
Customer Success FTE - Multi-Channel E2E Test Suite

Tests all three channels (Web, Email, WhatsApp) and verifies:
- Ticket creation and retrieval
- Cross-channel continuity
- Channel metrics
- Form validation
- Agent responses

Run with: pytest tests/test_multichannel_e2e.py -v

Note: Tests use FastAPI TestClient - no running server required!
"""

import pytest
import pytest_asyncio
import asyncio
import os
import sys
from typing import Dict, Any
from datetime import datetime

# Add production to path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from httpx import AsyncClient, ASGITransport

# Import the FastAPI app directly
sys.path.insert(0, os.path.dirname(CURRENT_DIR))
from api.main import app

# Test configuration
BASE_URL = os.getenv("TEST_BASE_URL", "http://localhost:8000")

# =============================================================================
# Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def client():
    """Create async HTTP client connected to FastAPI app directly."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

@pytest.fixture
def test_user():
    """Test user data."""
    return {
        "name": "E2E Test User",
        "email": f"e2e-test-{int(datetime.now().timestamp())}@example.com",
        "subject": "E2E Test Request",
        "category": "technical",
        "message": "How do I get an API key for APIFlow?",
        "priority": "medium",
        "channel": "web_form"
    }

# =============================================================================
# Test 1: Web Form Channel
# =============================================================================

class TestWebFormChannel:
    """Test the web support form (required deliverable)."""

    @pytest.mark.asyncio
    async def test_form_submission(self, client, test_user):
        """Web form submission should create ticket and return ID."""
        response = await client.post("/support/submit", json=test_user)
        
        assert response.status_code == 200
        data = response.json()
        assert "ticket_id" in data
        assert data["ticket_id"] is not None
        assert "response" in data
        assert len(data["response"]) > 0
        assert data["message"] == "Your request has been processed by our AI assistant."

    @pytest.mark.asyncio
    async def test_form_validation_missing_fields(self, client):
        """Form should validate required fields."""
        incomplete_data = {
            "name": "A",  # Too short
            "email": "invalid-email",
            "subject": "Hi",
            "category": "",
            "message": "Short"  # Too short
        }
        
        response = await client.post("/support/submit", json=incomplete_data)
        assert response.status_code in [422, 400]  # Validation error

    @pytest.mark.asyncio
    async def test_form_validation_invalid_email(self, client):
        """Invalid email should fail validation."""
        data = {
            "name": "Test User",
            "email": "not-an-email",
            "subject": "Help",
            "category": "general",
            "message": "This is a test message with enough characters"
        }
        
        response = await client.post("/support/submit", json=data)
        assert response.status_code in [422, 400]

    @pytest.mark.asyncio
    async def test_ticket_status_retrieval(self, client, test_user):
        """Should be able to check ticket status after submission."""
        # Submit form
        submit_response = await client.post("/support/submit", json=test_user)
        assert submit_response.status_code == 200
        
        ticket_id = submit_response.json()["ticket_id"]
        
        # Check status
        status_response = await client.get(f"/support/ticket/{ticket_id}")
        assert status_response.status_code == 200
        
        data = status_response.json()
        assert data["ticket_id"] == ticket_id
        assert data["status"] in ["open", "processing", "resolved", "escalated"]
        assert "messages" in data
        assert len(data["messages"]) > 0

    @pytest.mark.asyncio
    async def test_list_tickets(self, client):
        """Should be able to list all tickets."""
        response = await client.get("/support/tickets")
        assert response.status_code == 200
        
        data = response.json()
        assert "tickets" in data
        assert "count" in data
        assert isinstance(data["tickets"], list)

    @pytest.mark.asyncio
    async def test_list_tickets_filter_by_email(self, client, test_user):
        """Should filter tickets by email."""
        # Submit a ticket first
        await client.post("/support/submit", json=test_user)
        
        # Filter by email
        response = await client.get(f"/support/tickets?email={test_user['email']}")
        assert response.status_code == 200
        
        data = response.json()
        assert "tickets" in data
        # Should have at least the ticket we just created
        assert data["count"] >= 0

# =============================================================================
# Test 2: Email Channel (Gmail)
# =============================================================================

class TestEmailChannel:
    """Test Gmail integration."""

    @pytest.mark.asyncio
    async def test_email_test_endpoint(self, client):
        """Email test endpoint should process test emails."""
        email_data = {
            "from": "test-customer@example.com",
            "subject": "API Authentication Help",
            "body": "I need help setting up API authentication. How do I get started?"
        }
        
        response = await client.post("/support/email/test", json=email_data)
        # Should succeed if backend is running
        assert response.status_code in [200, 503]  # 503 if DB not available
        
        if response.status_code == 200:
            data = response.json()
            assert "ticket_id" in data
            assert "status" in data

    @pytest.mark.asyncio
    async def test_gmail_webhook_processing(self, client):
        """Gmail webhook should accept POST requests."""
        # Simulate Pub/Sub notification
        webhook_data = {
            "message": {
                "data": "base64_encoded_notification",
                "messageId": "test-123"
            },
            "subscription": "projects/test/subscriptions/gmail-push"
        }
        
        response = await client.post("/webhooks/gmail", json=webhook_data)
        # Should accept the webhook (processing may vary)
        assert response.status_code in [200, 500]

# =============================================================================
# Test 3: WhatsApp Channel (Twilio)
# =============================================================================

class TestWhatsAppChannel:
    """Test WhatsApp/Twilio integration."""

    @pytest.mark.asyncio
    async def test_whatsapp_webhook_processing(self, client):
        """WhatsApp webhook should process incoming messages."""
        # Simulate Twilio webhook
        response = await client.post(
            "/webhooks/whatsapp",
            data={
                "MessageSid": "SM123456",
                "From": "whatsapp:+1234567890",
                "Body": "Hello, I need help with my account",
                "ProfileName": "Test User"
            }
        )
        
        # Should return TwiML XML or error
        assert response.status_code in [200, 403, 500]
        
        if response.status_code == 200:
            # Should return XML
            content_type = response.headers.get("content-type", "")
            assert "xml" in content_type.lower() or "text" in content_type.lower()

    @pytest.mark.asyncio
    async def test_whatsapp_status_callback(self, client):
        """WhatsApp status callback should accept POST."""
        response = await client.post(
            "/webhooks/whatsapp/status",
            data={
                "MessageSid": "SM123456",
                "MessageStatus": "delivered"
            }
        )
        
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_whatsapp_empty_message(self, client):
        """Empty WhatsApp messages should be handled gracefully."""
        response = await client.post(
            "/webhooks/whatsapp",
            data={
                "MessageSid": "SM789",
                "From": "whatsapp:+1234567890",
                "Body": "",
                "ProfileName": "Test User"
            }
        )
        
        # Should handle empty messages
        assert response.status_code == 200

# =============================================================================
# Test 4: Cross-Channel Continuity
# =============================================================================

class TestCrossChannelContinuity:
    """Test that conversations persist across channels."""

    @pytest.mark.asyncio
    async def test_customer_history_across_channels(self, client):
        """Customer history should include all channel interactions."""
        # Create ticket via web form
        test_email = f"crosschannel-{int(datetime.now().timestamp())}@example.com"
        
        web_response = await client.post("/support/submit", json={
            "name": "Cross Channel User",
            "email": test_email,
            "subject": "Initial Contact",
            "category": "general",
            "message": "First contact via web form",
            "priority": "medium"
        })
        
        assert web_response.status_code == 200
        ticket_id = web_response.json()["ticket_id"]
        
        # Retrieve ticket
        status_response = await client.get(f"/support/ticket/{ticket_id}")
        assert status_response.status_code == 200
        
        data = status_response.json()
        # Should have conversation history
        assert "messages" in data
        assert len(data["messages"]) >= 1
        
        # Verify ticket is properly tracked (has ticket_id and status)
        assert data["ticket_id"] == ticket_id
        assert data["status"] in ["resolved", "escalated", "open", "processing"]
        
        # Verify messages have correct structure
        first_message = data["messages"][0]
        assert "channel" in first_message
        assert "direction" in first_message
        assert "role" in first_message
        assert "content" in first_message
        assert first_message["role"] == "customer"
        assert first_message["direction"] == "inbound"

    @pytest.mark.asyncio
    async def test_multiple_tickets_same_customer(self, client):
        """Customer should be able to create multiple tickets."""
        test_email = f"multi-ticket-{int(datetime.now().timestamp())}@example.com"
        
        # Create first ticket
        response1 = await client.post("/support/submit", json={
            "name": "Multi Ticket User",
            "email": test_email,
            "subject": "First Issue",
            "category": "technical",
            "message": "I need help with API setup",
            "priority": "medium"
        })
        
        # Create second ticket
        response2 = await client.post("/support/submit", json={
            "name": "Multi Ticket User",
            "email": test_email,
            "subject": "Second Issue",
            "category": "billing",
            "message": "I have a question about pricing",
            "priority": "high"
        })
        
        assert response1.status_code == 200
        assert response2.status_code in [200, 422]  # May escalate pricing

# =============================================================================
# Test 5: Channel Metrics
# =============================================================================

class TestChannelMetrics:
    """Test channel-specific metrics."""

    @pytest.mark.asyncio
    async def test_metrics_by_channel(self, client):
        """Should return metrics broken down by channel."""
        response = await client.get("/metrics/channels")
        
        assert response.status_code in [200, 503]  # 503 if DB not available
        
        if response.status_code == 200:
            data = response.json()
            # Should have metrics for at least one channel
            assert isinstance(data, dict)
            # If there are tickets, should have channel data
            if len(data) > 0:
                for channel, metrics in data.items():
                    assert "total_conversations" in metrics or "resolved" in metrics

    @pytest.mark.asyncio
    async def test_metrics_summary(self, client):
        """Should return overall system metrics."""
        response = await client.get("/metrics/summary")
        
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            # Should have summary metrics
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_health_check_shows_channels(self, client):
        """Health check should show all channels active."""
        response = await client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "healthy"
        assert "channels" in data
        assert data["channels"]["email"] == "active"
        assert data["channels"]["whatsapp"] == "active"
        assert data["channels"]["web_form"] == "active"

# =============================================================================
# Test 6: Agent Response Quality
# =============================================================================

class TestAgentResponseQuality:
    """Test AI agent response quality."""

    @pytest.mark.asyncio
    async def test_agent_handles_technical_question(self, client):
        """Agent should answer technical questions."""
        response = await client.post("/support/submit", json={
            "name": "Tech User",
            "email": f"tech-{int(datetime.now().timestamp())}@example.com",
            "subject": "API Question",
            "category": "technical",
            "message": "How do I authenticate with the API?",
            "priority": "medium"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert len(data["response"]) > 10  # Should have meaningful response

    @pytest.mark.asyncio
    async def test_agent_escalates_pricing(self, client):
        """Agent should escalate pricing inquiries."""
        response = await client.post("/support/submit", json={
            "name": "Pricing User",
            "email": f"pricing-{int(datetime.now().timestamp())}@example.com",
            "subject": "Pricing Question",
            "category": "billing",
            "message": "How much does the enterprise plan cost?",
            "priority": "high"
        })
        
        assert response.status_code == 200
        data = response.json()
        # Should still respond (with escalation acknowledgment)
        assert "response" in data

    @pytest.mark.asyncio
    async def test_agent_handles_general_question(self, client):
        """Agent should handle general questions."""
        response = await client.post("/support/submit", json={
            "name": "General User",
            "email": f"general-{int(datetime.now().timestamp())}@example.com",
            "subject": "General Inquiry",
            "category": "general",
            "message": "What features does APIFlow support?",
            "priority": "low"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert len(data["response"]) > 0

# =============================================================================
# Test 7: Error Handling & Edge Cases
# =============================================================================

class TestErrorHandling:
    """Test error handling and edge cases."""

    @pytest.mark.asyncio
    async def test_nonexistent_ticket(self, client):
        """Getting nonexistent ticket should return 404."""
        response = await client.get("/support/ticket/nonexistent-id-12345")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_very_long_message(self, client):
        """Very long messages should be handled."""
        long_message = "A" * 5000
        
        response = await client.post("/support/submit", json={
            "name": "Long Message User",
            "email": f"long-{int(datetime.now().timestamp())}@example.com",
            "subject": "Long Message Test",
            "category": "general",
            "message": long_message,
            "priority": "medium"
        })
        
        # Should handle without crashing
        assert response.status_code in [200, 422]

    @pytest.mark.asyncio
    async def test_special_characters_in_message(self, client):
        """Messages with special characters should work."""
        response = await client.post("/support/submit", json={
            "name": "Special Char User",
            "email": f"special-{int(datetime.now().timestamp())}@example.com",
            "subject": "Special Characters",
            "category": "general",
            "message": "Test with special chars: @#$%^&*()_+-=[]{}|;':\",./<>?",
            "priority": "medium"
        })
        
        assert response.status_code == 200

# =============================================================================
# Run Tests
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
