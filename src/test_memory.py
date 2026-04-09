"""
Memory and State Management Test Script

Tests the memory module for:
- Customer profile management
- Cross-channel identity resolution
- Conversation history tracking
- Ticket lifecycle management
"""

import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from agent.memory import (
    MemoryManager, get_memory_manager, reset_memory_manager,
    CustomerProfile, Conversation, Message, Ticket,
    ConversationStatus, TicketStatus
)


def test_customer_creation():
    """Test customer profile creation."""
    print("\n" + "="*60)
    print("Test: Customer Profile Creation")
    print("="*60)
    
    mm = MemoryManager()
    
    # Create customer with email
    customer1 = mm.create_customer(
        email="john@example.com",
        name="John Doe",
        metadata={"company": "Acme Corp"}
    )
    
    print(f"Created customer: {customer1.id}")
    print(f"  Email: {customer1.primary_email}")
    print(f"  Name: {customer1.name}")
    print(f"  Identifiers: {len(customer1.identifiers)}")
    
    assert customer1.primary_email == "john@example.com"
    assert customer1.name == "John Doe"
    assert len(customer1.identifiers) == 1
    
    print("✓ PASS: Customer creation works correctly")
    return True


def test_cross_channel_resolution():
    """Test cross-channel identity resolution."""
    print("\n" + "="*60)
    print("Test: Cross-Channel Identity Resolution")
    print("="*60)
    
    mm = MemoryManager()
    
    # Create customer with email
    customer1 = mm.create_customer(
        email="sarah@example.com",
        name="Sarah Smith",
        phone="+14155551234"
    )
    
    print(f"Created customer: {customer1.id}")
    print(f"  Email: {customer1.primary_email}")
    print(f"  Phone: {customer1.primary_phone}")
    
    # Resolve by email
    resolved_email = mm.resolve_customer(email="sarah@example.com")
    assert resolved_email is not None
    assert resolved_email.id == customer1.id
    print(f"✓ Resolved by email: {resolved_email.id}")
    
    # Resolve by phone
    resolved_phone = mm.resolve_customer(phone="+14155551234")
    assert resolved_phone is not None
    assert resolved_phone.id == customer1.id
    print(f"✓ Resolved by phone: {resolved_phone.id}")
    
    # Resolve with case-insensitive email
    resolved_case = mm.resolve_customer(email="SARAH@EXAMPLE.COM")
    assert resolved_case is not None
    assert resolved_case.id == customer1.id
    print(f"✓ Case-insensitive email resolution works")
    
    # Get or create (should return existing)
    existing = mm.get_or_create_customer(email="sarah@example.com")
    assert existing.id == customer1.id
    print(f"✓ get_or_create_customer returns existing customer")
    
    # Get or create (should create new)
    new = mm.get_or_create_customer(
        email="new@example.com",
        name="New User"
    )
    assert new.id != customer1.id
    print(f"✓ get_or_create_customer creates new when not found")
    
    print("\n✓ PASS: Cross-channel resolution works correctly")
    return True


def test_conversation_management():
    """Test conversation creation and history."""
    print("\n" + "="*60)
    print("Test: Conversation Management")
    print("="*60)
    
    mm = MemoryManager()
    
    # Create customer
    customer = mm.create_customer(
        email="test@example.com",
        name="Test User"
    )
    
    # Create conversation
    conv1 = mm.create_conversation(customer.id, "email")
    print(f"Created conversation: {conv1.id}")
    print(f"  Channel: {conv1.initial_channel}")
    print(f"  Status: {conv1.status.value}")
    
    assert conv1.customer_id == customer.id
    assert conv1.initial_channel == "email"
    
    # Add messages
    msg1 = Message(
        conversation_id=conv1.id,
        channel="email",
        direction="inbound",
        role="customer",
        content="Hello, I need help with my API key",
        sentiment_score=-0.2
    )
    
    msg2 = Message(
        conversation_id=conv1.id,
        channel="email",
        direction="outbound",
        role="agent",
        content="I'd be happy to help you with your API key!",
        sentiment_score=0.5
    )
    
    mm.add_message_to_conversation(conv1.id, msg1)
    mm.add_message_to_conversation(conv1.id, msg2)
    
    print(f"  Messages: {len(conv1.messages)}")
    print(f"  Sentiment trend: {conv1.sentiment_trend}")
    
    assert len(conv1.messages) == 2
    assert len(conv1.sentiment_trend) == 2
    
    # Get conversation
    retrieved = mm.get_conversation(conv1.id)
    assert retrieved is not None
    assert len(retrieved.messages) == 2
    
    # Get customer history
    history = mm.get_customer_history(customer.id)
    assert len(history) == 1
    print(f"  Customer history entries: {len(history)}")
    
    print("\n✓ PASS: Conversation management works correctly")
    return True


def test_ticket_lifecycle():
    """Test ticket creation and lifecycle."""
    print("\n" + "="*60)
    print("Test: Ticket Lifecycle Management")
    print("="*60)
    
    mm = MemoryManager()
    
    # Create customer and conversation
    customer = mm.create_customer(email="ticket@example.com")
    conv = mm.create_conversation(customer.id, "web_form")
    
    # Create ticket
    ticket = mm.create_ticket(
        customer_id=customer.id,
        conversation_id=conv.id,
        channel="web_form",
        category="technical",
        priority="high",
        subject="API Integration Help",
        description="Need help integrating the API"
    )
    
    print(f"Created ticket: {ticket.id}")
    print(f"  Category: {ticket.category}")
    print(f"  Priority: {ticket.priority}")
    print(f"  Status: {ticket.status.value}")
    
    assert ticket.status == TicketStatus.OPEN
    assert ticket.category == "technical"
    
    # Resolve ticket
    ticket.resolve("Customer was helped with API integration")
    assert ticket.status == TicketStatus.RESOLVED
    assert ticket.resolution_notes is not None
    print(f"  Resolved: {ticket.status.value}")
    
    # Create another ticket and escalate
    ticket2 = mm.create_ticket(
        customer_id=customer.id,
        conversation_id=conv.id,
        channel="email",
        category="billing",
        priority="urgent",
        subject="Refund Request"
    )
    
    ticket2.escalate("billing_refund_request", "agent_123")
    assert ticket2.status == TicketStatus.ESCALATED
    assert ticket2.escalation_reason == "billing_refund_request"
    print(f"  Escalated: {ticket2.status.value}")
    
    # Get customer tickets
    tickets = mm.get_customer_tickets(customer.id)
    assert len(tickets) == 2
    print(f"  Customer tickets: {len(tickets)}")
    
    # Get open tickets only
    open_tickets = mm.get_customer_tickets(customer.id, status="open")
    assert len(open_tickets) == 0  # Both resolved/escalated
    
    print("\n✓ PASS: Ticket lifecycle works correctly")
    return True


def test_cross_channel_continuity():
    """Test cross-channel conversation continuity."""
    print("\n" + "="*60)
    print("Test: Cross-Channel Continuity")
    print("="*60)
    
    mm = MemoryManager()
    
    # Customer starts on web form
    customer = mm.get_or_create_customer(
        email="multi@example.com",
        name="Multi Channel User"
    )
    
    # First conversation on web form
    conv1 = mm.create_conversation(customer.id, "web_form")
    msg1 = Message(
        conversation_id=conv1.id,
        channel="web_form",
        direction="inbound",
        role="customer",
        content="I need help with timeout settings"
    )
    mm.add_message_to_conversation(conv1.id, msg1)
    mm.update_conversation_status(conv1.id, ConversationStatus.RESOLVED, "answered")
    
    # Same customer follows up on WhatsApp
    conv2 = mm.create_conversation(customer.id, "whatsapp")
    msg2 = Message(
        conversation_id=conv2.id,
        channel="whatsapp",
        direction="inbound",
        role="customer",
        content="follow up on my previous question"
    )
    mm.add_message_to_conversation(conv2.id, msg2)
    
    # Get full history - should include both conversations
    history = mm.get_customer_history(customer.id)
    assert len(history) == 2
    print(f"  Total conversations: {len(history)}")
    
    # Check channels
    channels = [h["channel"] for h in history]
    assert "web_form" in channels
    assert "whatsapp" in channels
    print(f"  Channels: {channels}")
    
    # Get active conversation
    active = mm.get_active_conversation(customer.id)
    assert active is not None
    assert active.id == conv2.id  # Most recent
    print(f"  Active conversation: {active.id}")
    
    print("\n✓ PASS: Cross-channel continuity works correctly")
    return True


def test_memory_stats():
    """Test memory statistics."""
    print("\n" + "="*60)
    print("Test: Memory Statistics")
    print("="*60)
    
    mm = MemoryManager()
    
    # Initial stats
    stats = mm.get_stats()
    print(f"Initial stats: {stats}")
    assert stats["total_customers"] == 0
    assert stats["total_conversations"] == 0
    assert stats["total_tickets"] == 0
    
    # Add some data
    for i in range(5):
        customer = mm.create_customer(email=f"user{i}@example.com")
        conv = mm.create_conversation(customer.id, "email")
        ticket = mm.create_ticket(
            customer_id=customer.id,
            conversation_id=conv.id,
            channel="email",
            category="technical"
        )
    
    # Check stats
    stats = mm.get_stats()
    print(f"After adding data: {stats}")
    assert stats["total_customers"] == 5
    assert stats["total_conversations"] == 5
    assert stats["total_tickets"] == 5
    assert stats["active_conversations"] == 5
    assert stats["open_tickets"] == 5
    
    print("\n✓ PASS: Memory statistics work correctly")
    return True


def test_data_export():
    """Test data export for serialization."""
    print("\n" + "="*60)
    print("Test: Data Export")
    print("="*60)
    
    mm = MemoryManager()
    
    # Create some data
    customer = mm.create_customer(
        email="export@example.com",
        name="Export Test"
    )
    conv = mm.create_conversation(customer.id, "email")
    ticket = mm.create_ticket(
        customer_id=customer.id,
        conversation_id=conv.id,
        channel="email"
    )
    
    # Export
    exported = mm.export_data()
    
    print(f"Exported data keys: {list(exported.keys())}")
    assert "customers" in exported
    assert "conversations" in exported
    assert "tickets" in exported
    assert "stats" in exported
    
    assert len(exported["customers"]) == 1
    assert len(exported["conversations"]) == 1
    assert len(exported["tickets"]) == 1
    
    print(f"  Customers: {len(exported['customers'])}")
    print(f"  Conversations: {len(exported['conversations'])}")
    print(f"  Tickets: {len(exported['tickets'])}")
    
    print("\n✓ PASS: Data export works correctly")
    return True


def run_all_tests():
    """Run all memory tests."""
    print("="*60)
    print("Memory and State Management - Test Suite")
    print("="*60)
    
    tests = [
        ("Customer Creation", test_customer_creation),
        ("Cross-Channel Resolution", test_cross_channel_resolution),
        ("Conversation Management", test_conversation_management),
        ("Ticket Lifecycle", test_ticket_lifecycle),
        ("Cross-Channel Continuity", test_cross_channel_continuity),
        ("Memory Statistics", test_memory_stats),
        ("Data Export", test_data_export),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except AssertionError as e:
            print(f"\n✗ FAIL: {name}")
            print(f"  Error: {e}")
            failed += 1
        except Exception as e:
            print(f"\n✗ ERROR: {name}")
            print(f"  Exception: {e}")
            failed += 1
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    print(f"Total Tests: {len(tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed/len(tests))*100:.1f}%")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    
    if success:
        print("\n" + "="*60)
        print("All memory tests passed!")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("Some tests failed!")
        print("="*60)
    
    sys.exit(0 if success else 1)
