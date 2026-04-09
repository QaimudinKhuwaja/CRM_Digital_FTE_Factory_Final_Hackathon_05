"""
Test Script for Customer Success FTE Prototype

Tests the core agent with sample tickets from the context folder.
"""

import sys
import json
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from agent.core_agent import CustomerSuccessAgent
from agent.sentiment import SentimentAnalyzer
from agent.escalation import EscalationAnalyzer
from agent.knowledge_base import KnowledgeBaseSearch


def load_sample_tickets():
    """Load sample tickets from context folder."""
    context_path = src_path.parent.parent / "context" / "sample-tickets.json"
    with open(context_path, "r") as f:
        data = json.load(f)
    return data["sample_tickets"]


def run_tests():
    """Run prototype tests with sample tickets."""
    print("=" * 70)
    print("Customer Success FTE Prototype - Test Suite")
    print("=" * 70)
    
    # Load sample tickets
    tickets = load_sample_tickets()
    print(f"\nLoaded {len(tickets)} sample tickets for testing")
    print()
    
    # Initialize agent
    agent = CustomerSuccessAgent()
    sentiment_analyzer = SentimentAnalyzer()
    escalation_analyzer = EscalationAnalyzer()
    
    # Test counters
    total_tests = 0
    passed_tests = 0
    escalations_correct = 0
    total_escalations = 0
    
    # Select representative test cases
    test_indices = [0, 1, 3, 4, 5, 10, 13, 15, 19, 37, 51]  # Diverse set
    
    for idx in test_indices:
        if idx >= len(tickets):
            continue
            
        ticket = tickets[idx]
        total_tests += 1
        
        print(f"\n{'='*70}")
        print(f"Test Case #{idx + 1}")
        print(f"{'='*70}")
        print(f"Channel: {ticket['channel']}")
        print(f"Category: {ticket.get('category', 'N/A')}")
        print(f"Priority: {ticket.get('priority', 'N/A')}")
        print(f"Expected Escalation: {ticket.get('expected_escalation', False)}")
        if ticket.get('escalation_reason'):
            print(f"Expected Reason: {ticket['escalation_reason']}")
        print()
        
        # Build raw message
        raw_message = {
            "channel": ticket["channel"],
            "content": ticket.get("content") or ticket.get("message", ""),
            "priority": ticket.get("priority", "medium")
        }
        
        if ticket["channel"] == "email":
            raw_message["customer_email"] = ticket.get("customer_email", "unknown@example.com")
            raw_message["subject"] = ticket.get("subject", "")
        elif ticket["channel"] == "whatsapp":
            raw_message["customer_phone"] = ticket.get("customer_phone", "+1234567890")
        else:  # web_form
            raw_message["customer_email"] = ticket.get("customer_email", "unknown@example.com")
            raw_message["customer_name"] = ticket.get("customer_name", "Unknown")
            raw_message["subject"] = ticket.get("subject", "")
        
        # Process message
        response = agent.process_message(raw_message)
        
        # Display results
        print(f"--- Agent Response ---")
        preview = response.response[:300] + "..." if len(response.response) > 300 else response.response
        print(preview)
        print()
        
        print(f"--- Analysis Results ---")
        print(f"Actual Escalation: {response.should_escalate}")
        if response.escalation_reason:
            print(f"Actual Reason: {response.escalation_reason}")
        if response.sentiment:
            print(f"Sentiment: {response.sentiment.label} (score: {response.sentiment.score})")
        print(f"Ticket ID: {response.ticket_id}")
        
        # Validate results
        expected_escalation = ticket.get("expected_escalation", False)
        if response.should_escalate == expected_escalation:
            passed_tests += 1
            print(f"\n✓ PASS: Escalation decision correct")
        else:
            print(f"\n✗ FAIL: Expected escalation={expected_escalation}, got {response.should_escalate}")
        
        # Track escalation accuracy
        if expected_escalation:
            total_escalations += 1
            if response.should_escalate:
                escalations_correct += 1
    
    # Summary
    print(f"\n{'='*70}")
    print("Test Summary")
    print(f"{'='*70}")
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    if total_escalations > 0:
        print(f"\nEscalation Accuracy: {(escalations_correct/total_escalations)*100:.1f}% ({escalations_correct}/{total_escalations})")
    
    print()
    print("=" * 70)
    print("Prototype testing complete!")
    print("=" * 70)
    
    return passed_tests == total_tests


def run_single_test(message: dict):
    """Run a single test message."""
    agent = CustomerSuccessAgent()
    response = agent.process_message(message)
    
    print(f"Response:\n{response.response}")
    print(f"\nShould Escalate: {response.should_escalate}")
    print(f"Escalation Reason: {response.escalation_reason}")
    print(f"Sentiment: {response.sentiment.label if response.sentiment else 'N/A'} ({response.sentiment.score if response.sentiment else 'N/A'})")
    print(f"Ticket ID: {response.ticket_id}")
    
    return response


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test Customer Success FTE Prototype")
    parser.add_argument("--full", action="store_true", help="Run full test suite")
    parser.add_argument("--demo", action="store_true", help="Run demo with sample messages")
    
    args = parser.parse_args()
    
    if args.full:
        success = run_tests()
        sys.exit(0 if success else 1)
    
    elif args.demo:
        print("Running demo with sample messages...\n")
        
        demo_messages = [
            {
                "channel": "email",
                "customer_email": "john@example.com",
                "customer_name": "John Doe",
                "subject": "How to authenticate API requests?",
                "content": "Hi, I just signed up for APIFlow and I'm trying to make my first API call. Where do I find my API key and how do I use it in my requests? Thanks!",
                "priority": "medium"
            },
            {
                "channel": "whatsapp",
                "customer_phone": "+14155551234",
                "content": "hey my tests are timing out. default timeout is 30s but my endpoints take longer. how do i increase this?",
                "priority": "high"
            },
            {
                "channel": "email",
                "customer_email": "pricing@bigcorp.com",
                "subject": "Enterprise pricing inquiry",
                "content": "We are a Fortune 500 company with 500+ developers. What are your enterprise pricing options? Can we get a volume discount?",
                "priority": "high"
            },
            {
                "channel": "whatsapp",
                "customer_phone": "+14155559876",
                "content": "This is ridiculous! Your API has been down for 2 hours and I'm losing customers! I want a refund NOW!",
                "priority": "urgent"
            }
        ]
        
        for i, msg in enumerate(demo_messages, 1):
            print(f"\n{'='*60}")
            print(f"Demo Message {i} - {msg['channel']}")
            print(f"{'='*60}")
            run_single_test(msg)
    
    else:
        # Default: run full test suite
        success = run_tests()
        sys.exit(0 if success else 1)
