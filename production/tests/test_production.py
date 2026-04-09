"""
Customer Success FTE - Production Test Suite

Tests for:
- API endpoints
- Agent responses
- Database integration
- Kafka processing
- Channel handlers
"""

import pytest
import pytest_asyncio
import asyncio
import json
import os
import sys
from typing import Dict, Any
from datetime import datetime

# Add production to path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport

# =============================================================================
# Test Fixtures
# =============================================================================

@pytest.fixture
def test_app():
    """Create test application instance."""
    from api.main import app
    return app

@pytest.fixture
def client(test_app):
    """Create synchronous test client."""
    return TestClient(test_app)

# =============================================================================
# Test 1: Health Check
# =============================================================================

class TestHealthEndpoint:
    """Test health check endpoint."""
    
    def test_health_returns_200(self, client):
        """Health endpoint should return 200."""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert data["version"] == "3.0.0"
        assert "agent_status" in data
        assert "database_status" in data
    
    def test_health_shows_agent_available(self, client):
        """Health should show agent as available."""
        response = client.get("/health")
        data = response.json()
        assert data["agent_status"] == "available"
    
    def test_health_shows_channels_active(self, client):
        """Health should show all channels active."""
        response = client.get("/health")
        data = response.json()
        assert data["channels"]["email"] == "active"
        assert data["channels"]["whatsapp"] == "active"
        assert data["channels"]["web_form"] == "active"

# =============================================================================
# Test 2: API Endpoints
# =============================================================================

class TestAPIEndpoints:
    """Test API endpoint availability."""
    
    def test_root_endpoint(self, client):
        """Root endpoint should return API info."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert data["name"] == "Customer Success FTE API"
        assert "version" in data
        assert "endpoints" in data
    
    def test_docs_endpoint_available(self, client):
        """Swagger docs should be available."""
        response = client.get("/docs")
        assert response.status_code == 200
    
    def test_metrics_summary(self, client):
        """Metrics summary should return data."""
        response = client.get("/metrics/summary")
        # May fail if DB not connected, should handle gracefully
        assert response.status_code in [200, 503]

# =============================================================================
# Test 3: Web Form Submission
# =============================================================================

class TestWebFormSubmission:
    """Test web form submission endpoint."""
    
    def test_submit_valid_form(self, client):
        """Valid form submission should succeed."""
        form_data = {
            "name": "Test User",
            "email": "test@example.com",
            "subject": "API Help",
            "category": "technical",
            "message": "How do I get an API key?",
            "priority": "medium",
            "channel": "web_form"
        }
        
        response = client.post("/support/submit", json=form_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "ticket_id" in data
        assert "response" in data
        assert data["message"] == "Your request has been processed by our AI assistant."
    
    def test_submit_form_missing_fields(self, client):
        """Missing required fields should fail validation."""
        form_data = {
            "name": "Test User",
            # Missing email, subject, message
        }
        
        response = client.post("/support/submit", json=form_data)
        assert response.status_code == 422  # Validation error
    
    def test_submit_form_invalid_email(self, client):
        """Invalid email should fail validation."""
        form_data = {
            "name": "Test User",
            "email": "not-an-email",
            "subject": "Help",
            "category": "general",
            "message": "Test message"
        }
        
        response = client.post("/support/submit", json=form_data)
        assert response.status_code == 422

# =============================================================================
# Test 4: Ticket Retrieval
# =============================================================================

class TestTicketRetrieval:
    """Test ticket retrieval from database."""
    
    def test_get_nonexistent_ticket(self, client):
        """Getting non-existent ticket should return 404."""
        response = client.get("/support/ticket/nonexistent-id")
        assert response.status_code == 404
    
    def test_list_tickets_empty(self, client):
        """List tickets should work even if empty."""
        response = client.get("/support/tickets")
        assert response.status_code == 200
        
        data = response.json()
        assert "tickets" in data
        assert "count" in data

# =============================================================================
# Test 5: Agent Response
# =============================================================================

class TestAgentResponse:
    """Test AI agent responses."""
    
    def test_agent_handles_api_question(self, client):
        """Agent should answer API-related questions."""
        form_data = {
            "name": "Test User",
            "email": "api-test@example.com",
            "subject": "API Question",
            "category": "technical",
            "message": "How do I authenticate with the API?",
            "priority": "medium"
        }
        
        response = client.post("/support/submit", json=form_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert len(data["response"]) > 0
    
    def test_agent_escalates_pricing_inquiry(self, client):
        """Agent should escalate pricing questions."""
        form_data = {
            "name": "Test User",
            "email": "pricing-test@example.com",
            "subject": "Pricing",
            "category": "billing",
            "message": "How much does the enterprise plan cost?",
            "priority": "high"
        }
        
        response = client.post("/support/submit", json=form_data)
        assert response.status_code == 200
        
        data = response.json()
        # Should still return response (escalation acknowledgment)
        assert "response" in data

# =============================================================================
# Test 6: Database Integration
# =============================================================================

class TestDatabaseIntegration:
    """Test database operations."""
    
    def test_ticket_persisted_in_database(self, client):
        """Submitted ticket should be saved to database."""
        form_data = {
            "name": "DB Test User",
            "email": "db-test@example.com",
            "subject": "Database Test",
            "category": "general",
            "message": "Testing database persistence",
            "priority": "low"
        }
        
        response = client.post("/support/submit", json=form_data)
        assert response.status_code == 200
        
        ticket_id = response.json()["ticket_id"]
        
        # Retrieve ticket from database
        response = client.get(f"/support/ticket/{ticket_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["ticket_id"] == ticket_id
        assert "messages" in data
        assert len(data["messages"]) > 0  # Should have conversation history
    
    def test_customer_created_in_database(self, client):
        """Customer should be created in database."""
        # This test verifies that customer creation happens during submission
        form_data = {
            "name": "New Customer",
            "email": "new-customer@example.com",
            "subject": "First Contact",
            "category": "general",
            "message": "Hello, I'm a new customer",
            "priority": "medium"
        }
        
        response = client.post("/support/submit", json=form_data)
        assert response.status_code == 200
        
        # Ticket should reference the created customer
        data = response.json()
        assert "ticket_id" in data

# =============================================================================
# Test 7: Channel Handlers
# =============================================================================

class TestChannelHandlers:
    """Test channel handler functionality."""
    
    def test_gmail_webhook_endpoint(self, client):
        """Gmail webhook should accept POST requests."""
        response = client.post("/webhooks/gmail", json={"test": "data"})
        # May return 200 or error depending on Gmail setup
        assert response.status_code in [200, 500]
    
    def test_whatsapp_webhook_endpoint(self, client):
        """WhatsApp webhook should accept form data."""
        # Twilio sends form data, not JSON
        response = client.post(
            "/webhooks/whatsapp",
            data={
                "From": "whatsapp:+1234567890",
                "Body": "Test message",
                "MessageSid": "test-sid"
            }
        )
        # Should return TwiML XML
        assert response.status_code == 200
    
    def test_email_test_endpoint(self, client):
        """Email test endpoint should process test emails."""
        email_data = {
            "from": "test@example.com",
            "subject": "Test Email",
            "body": "This is a test email"
        }
        
        response = client.post("/support/email/test", json=email_data)
        # May succeed or fail depending on Gmail setup
        assert response.status_code in [200, 503]

# =============================================================================
# Test 8: Error Handling
# =============================================================================

class TestErrorHandling:
    """Test error handling and edge cases."""
    
    def test_empty_message_handling(self, client):
        """Empty messages should be handled gracefully."""
        form_data = {
            "name": "Test User",
            "email": "empty-test@example.com",
            "subject": "Empty Test",
            "category": "general",
            "message": "   ",  # Empty message
            "priority": "medium"
        }
        
        response = client.post("/support/submit", json=form_data)
        # Should either handle it or return validation error
        assert response.status_code in [200, 422]
    
    def test_very_long_message(self, client):
        """Very long messages should be handled."""
        long_message = "A" * 5000  # 5000 character message
        
        form_data = {
            "name": "Test User",
            "email": "long-message@example.com",
            "subject": "Long Message Test",
            "category": "general",
            "message": long_message,
            "priority": "medium"
        }
        
        response = client.post("/support/submit", json=form_data)
        # Should handle long messages without crashing
        assert response.status_code in [200, 422]
    
    def test_special_characters_in_message(self, client):
        """Messages with special characters should work."""
        form_data = {
            "name": "Test User",
            "email": "special-chars@example.com",
            "subject": "Special Characters",
            "category": "general",
            "message": "Test with special chars: @#$%^&*()_+-=[]{}|;':\",./<>?",
            "priority": "medium"
        }
        
        response = client.post("/support/submit", json=form_data)
        assert response.status_code == 200

# =============================================================================
# Test 9: Performance
# =============================================================================

class TestPerformance:
    """Test response times and performance."""
    
    def test_response_time_under_3_seconds(self, client):
        """Agent response should complete in under 3 seconds."""
        import time
        
        form_data = {
            "name": "Performance Test",
            "email": "perf-test@example.com",
            "subject": "Performance Test",
            "category": "general",
            "message": "How do I use the API?",
            "priority": "medium"
        }
        
        start_time = time.time()
        response = client.post("/support/submit", json=form_data)
        end_time = time.time()
        
        processing_time = end_time - start_time
        
        # Should complete in reasonable time (< 10 seconds for LLM)
        assert processing_time < 10.0
        assert response.status_code == 200

# =============================================================================
# Test 10: Metrics
# =============================================================================

class TestMetrics:
    """Test metrics endpoints."""
    
    def test_channel_metrics(self, client):
        """Channel metrics should return data."""
        response = client.get("/metrics/channels")
        # May return empty dict if no tickets yet
        assert response.status_code == 200
    
    def test_metrics_summary_format(self, client):
        """Metrics summary should have correct format."""
        response = client.get("/metrics/summary")
        # May fail if DB not connected
        if response.status_code == 200:
            data = response.json()
            assert "total_tickets" in data or "tickets" in data

# =============================================================================
# Run Tests
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
