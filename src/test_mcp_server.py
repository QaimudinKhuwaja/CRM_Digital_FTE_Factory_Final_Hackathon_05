"""
MCP Server Test Script

Tests all MCP server tools:
1. search_knowledge_base
2. create_ticket
3. get_customer_history
4. escalate_to_human
5. send_response
"""

import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from agent.mcp_server import MCPServer, get_mcp_server, call_mcp_tool, ToolResult
from agent.memory import reset_memory_manager


def test_tool_definitions():
    """Test that tool definitions are properly formatted."""
    print("\n" + "="*60)
    print("Test: Tool Definitions")
    print("="*60)
    
    server = MCPServer()
    definitions = server.get_tool_definitions()
    
    print(f"Number of tools defined: {len(definitions)}")
    
    # Check all expected tools are present
    expected_tools = [
        "search_knowledge_base",
        "create_ticket",
        "get_customer_history",
        "escalate_to_human",
        "send_response"
    ]
    
    defined_names = [t["name"] for t in definitions]
    
    for tool_name in expected_tools:
        assert tool_name in defined_names, f"Missing tool: {tool_name}"
        print(f"  ✓ {tool_name}")
    
    # Check each tool has required fields
    for tool in definitions:
        assert "name" in tool
        assert "description" in tool
        assert "input_schema" in tool
        assert "required" in tool["input_schema"]
    
    print("\n✓ PASS: All tool definitions are properly formatted")
    return True


def test_search_knowledge_base():
    """Test search_knowledge_base tool."""
    print("\n" + "="*60)
    print("Test: search_knowledge_base")
    print("="*60)
    
    server = MCPServer()
    
    # Test 1: Search for API key info
    print("\n1. Searching for 'API key'...")
    result = server.call_tool("search_knowledge_base", {
        "query": "How do I get an API key?"
    })
    
    assert isinstance(result, ToolResult)
    assert result.success == True
    print(f"   Success: {result.success}")
    print(f"   Message: {result.message}")
    
    if result.data:
        assert "found" in result.data
        assert "results" in result.data
        print(f"   Results found: {len(result.data['results'])}")
        
        if result.data["found"] and len(result.data["results"]) > 0:
            first_result = result.data["results"][0]
            assert "title" in first_result
            assert "content" in first_result
            assert "relevance_score" in first_result
            print(f"   First result: {first_result['title']}")
    
    # Test 2: Search with no results
    print("\n2. Searching for nonexistent topic...")
    result = server.call_tool("search_knowledge_base", {
        "query": "xyznonexistent123abc"
    })
    
    assert result.success == True
    print(f"   Success: {result.success}")
    print(f"   Message: {result.message}")
    
    # Test 3: Invalid arguments
    print("\n3. Testing with missing required argument...")
    result = server.call_tool("search_knowledge_base", {})
    
    # Should handle gracefully (may return error or use defaults)
    print(f"   Handled: {result.success}")
    
    print("\n✓ PASS: search_knowledge_base works correctly")
    return True


def test_create_ticket():
    """Test create_ticket tool."""
    print("\n" + "="*60)
    print("Test: create_ticket")
    print("="*60)
    
    # Reset memory for clean test
    reset_memory_manager()
    server = MCPServer()
    
    # Test 1: Create ticket with email
    print("\n1. Creating ticket with email customer...")
    result = server.call_tool("create_ticket", {
        "customer_id": "test@example.com",
        "issue": "Need help with API authentication",
        "priority": "medium",
        "channel": "email",
        "category": "technical",
        "subject": "API Key Help"
    })
    
    assert result.success == True
    assert result.data is not None
    assert "ticket_id" in result.data
    assert "conversation_id" in result.data
    assert "customer_id" in result.data
    
    ticket_id = result.data["ticket_id"]
    print(f"   Ticket ID: {ticket_id}")
    print(f"   Customer ID: {result.data['customer_id']}")
    print(f"   Status: {result.data['status']}")
    
    # Test 2: Create ticket with phone
    print("\n2. Creating ticket with phone customer...")
    result = server.call_tool("create_ticket", {
        "customer_id": "+14155551234",
        "issue": "Tests are timing out",
        "priority": "high",
        "channel": "whatsapp",
        "category": "technical"
    })
    
    assert result.success == True
    print(f"   Ticket ID: {result.data['ticket_id']}")
    
    # Test 3: Create ticket with minimal args
    print("\n3. Creating ticket with minimal arguments...")
    result = server.call_tool("create_ticket", {
        "customer_id": "minimal@example.com",
        "issue": "Quick question"
    })
    
    assert result.success == True
    print(f"   Ticket ID: {result.data['ticket_id']}")
    
    print("\n✓ PASS: create_ticket works correctly")
    return ticket_id


def test_get_customer_history(ticket_id: str = None):
    """Test get_customer_history tool."""
    print("\n" + "="*60)
    print("Test: get_customer_history")
    print("="*60)
    
    server = MCPServer()
    
    # Test 1: Get history for existing customer
    print("\n1. Getting history for test@example.com...")
    result = server.call_tool("get_customer_history", {
        "customer_id": "test@example.com",
        "limit": 10
    })
    
    assert result.success == True
    assert result.data is not None
    assert "customer" in result.data
    assert "conversations" in result.data
    
    customer = result.data["customer"]
    print(f"   Customer: {customer.get('name', 'N/A')}")
    print(f"   Email: {customer.get('email', 'N/A')}")
    print(f"   Total conversations: {customer.get('total_conversations', 0)}")
    print(f"   Total tickets: {customer.get('total_tickets', 0)}")
    
    # Test 2: Get history for nonexistent customer
    print("\n2. Getting history for nonexistent customer...")
    result = server.call_tool("get_customer_history", {
        "customer_id": "nonexistent@example.com"
    })
    
    assert result.success == False
    print(f"   Correctly returned failure for nonexistent customer")
    
    # Test 3: Get history with limit
    print("\n3. Getting history with limit...")
    result = server.call_tool("get_customer_history", {
        "customer_id": "test@example.com",
        "limit": 5
    })
    
    assert result.success == True
    print(f"   Conversations returned: {len(result.data['conversations'])}")
    
    print("\n✓ PASS: get_customer_history works correctly")
    return True


def test_escalate_to_human(ticket_id: str):
    """Test escalate_to_human tool."""
    print("\n" + "="*60)
    print("Test: escalate_to_human")
    print("="*60)
    
    server = MCPServer()
    
    # Test 1: Valid escalation
    print("\n1. Escalating ticket with valid reason...")
    result = server.call_tool("escalate_to_human", {
        "ticket_id": ticket_id,
        "reason": "complex_technical_issue",
        "urgency": "normal",
        "notes": "This is a test escalation"
    })
    
    assert result.success == True
    assert result.data is not None
    assert "escalation_reference" in result.data
    assert "reason" in result.data
    assert "urgency" in result.data
    
    print(f"   Escalation Reference: {result.data['escalation_reference']}")
    print(f"   Reason: {result.data['reason']}")
    print(f"   Estimated Response: {result.data['estimated_response']}")
    
    # Test 2: Invalid ticket
    print("\n2. Escalating nonexistent ticket...")
    result = server.call_tool("escalate_to_human", {
        "ticket_id": "INVALID-TICKET",
        "reason": "complex_technical_issue"
    })
    
    assert result.success == False
    print(f"   Correctly returned failure for invalid ticket")
    
    # Test 3: Invalid reason
    print("\n3. Escalating with invalid reason...")
    result = server.call_tool("escalate_to_human", {
        "ticket_id": ticket_id,
        "reason": "invalid_reason_xyz"
    })
    
    assert result.success == False
    print(f"   Correctly rejected invalid reason")
    
    # Test 4: Different escalation reasons
    print("\n4. Testing various escalation reasons...")
    valid_reasons = [
        "pricing_inquiry",
        "angry_customer",
        "customer_requested_human",
        "billing_refund_request",
        "production_emergency"
    ]
    
    for reason in valid_reasons[:3]:  # Test first 3
        # Create new ticket for each reason
        create_result = server.call_tool("create_ticket", {
            "customer_id": f"escalation_{reason}@example.com",
            "issue": f"Testing {reason}"
        })
        
        if create_result.success:
            new_ticket_id = create_result.data["ticket_id"]
            result = server.call_tool("escalate_to_human", {
                "ticket_id": new_ticket_id,
                "reason": reason,
                "urgency": "high" if reason == "production_emergency" else "normal"
            })
            print(f"   {reason}: {'✓' if result.success else '✗'}")
    
    print("\n✓ PASS: escalate_to_human works correctly")
    return True


def test_send_response(ticket_id: str):
    """Test send_response tool."""
    print("\n" + "="*60)
    print("Test: send_response")
    print("="*60)
    
    server = MCPServer()
    
    # Test 1: Send email response
    print("\n1. Sending email response...")
    result = server.call_tool("send_response", {
        "ticket_id": ticket_id,
        "message": "Thank you for contacting us. Here's how to get your API key: Go to Settings → API Keys → Generate New Key.",
        "channel": "email",
        "customer_name": "Test User"
    })
    
    assert result.success == True
    assert result.data is not None
    assert "status" in result.data
    print(f"   Status: {result.data['status']}")
    print(f"   Channel: {result.data['channel']}")
    
    # Test 2: Send WhatsApp response
    print("\n2. Sending WhatsApp response...")
    result = server.call_tool("send_response", {
        "ticket_id": ticket_id,
        "message": "Hey! Your API key is in Settings → API Keys. Let me know if you need more help! 👋",
        "channel": "whatsapp"
    })
    
    assert result.success == True
    print(f"   Status: {result.data['status']}")
    
    # Test 3: Send web form response
    print("\n3. Sending web form response...")
    result = server.call_tool("send_response", {
        "ticket_id": ticket_id,
        "message": "Your issue has been resolved. Please let us know if you need further assistance.",
        "channel": "web_form",
        "customer_name": "Web User"
    })
    
    assert result.success == True
    print(f"   Status: {result.data['status']}")
    
    # Test 4: Invalid ticket
    print("\n4. Sending response to invalid ticket...")
    result = server.call_tool("send_response", {
        "ticket_id": "INVALID-TICKET",
        "message": "Test",
        "channel": "email"
    })
    
    assert result.success == False
    print(f"   Correctly returned failure for invalid ticket")
    
    # Test 5: Missing required arguments
    print("\n5. Testing with missing required arguments...")
    result = server.call_tool("send_response", {
        "ticket_id": ticket_id
        # Missing message and channel
    })
    
    # Should handle gracefully
    print(f"   Handled missing arguments: success={result.success}")
    
    print("\n✓ PASS: send_response works correctly")
    return True


def test_tool_call_history():
    """Test tool call history tracking."""
    print("\n" + "="*60)
    print("Test: Tool Call History")
    print("="*60)
    
    server = MCPServer()
    
    # Make a few calls
    server.call_tool("search_knowledge_base", {"query": "test"})
    server.call_tool("create_ticket", {"customer_id": "history@example.com", "issue": "test"})
    
    # Check history
    history = server.tool_call_history
    
    assert len(history) >= 2
    print(f"   Total tool calls tracked: {len(history)}")
    
    # Check history entries
    for entry in history[-2:]:
        assert "tool_name" in entry
        assert "arguments" in entry
        assert "timestamp" in entry
        print(f"   - {entry['tool_name']} at {entry['timestamp']}")
    
    print("\n✓ PASS: Tool call history is tracked correctly")
    return True


def test_server_stats():
    """Test server statistics."""
    print("\n" + "="*60)
    print("Test: Server Statistics")
    print("="*60)
    
    server = MCPServer()
    stats = server.get_stats()
    
    assert "tools_available" in stats
    assert "total_tool_calls" in stats
    assert "memory_stats" in stats
    
    print(f"   Tools: {', '.join(stats['tools_available'])}")
    print(f"   Total Calls: {stats['total_tool_calls']}")
    print(f"   Memory Stats: {stats['memory_stats']['total_customers']} customers, "
          f"{stats['memory_stats']['total_tickets']} tickets")
    
    print("\n✓ PASS: Server statistics work correctly")
    return True


def run_all_tests():
    """Run all MCP server tests."""
    print("="*60)
    print("MCP Server - Test Suite")
    print("="*60)
    
    # Reset memory for clean test
    reset_memory_manager()
    
    tests = [
        ("Tool Definitions", test_tool_definitions),
        ("search_knowledge_base", test_search_knowledge_base),
        ("create_ticket", test_create_ticket),
        ("get_customer_history", test_get_customer_history),
        ("escalate_to_human", test_escalate_to_human),
        ("send_response", test_send_response),
        ("Tool Call History", test_tool_call_history),
        ("Server Statistics", test_server_stats),
    ]
    
    passed = 0
    failed = 0
    ticket_id = None
    
    for name, test_func in tests:
        try:
            if name == "get_customer_history":
                if test_func(ticket_id):
                    passed += 1
            elif name == "escalate_to_human":
                if test_func(ticket_id):
                    passed += 1
            elif name == "send_response":
                if test_func(ticket_id):
                    passed += 1
            else:
                result = test_func()
                if result:
                    passed += 1
                    # Capture ticket_id from create_ticket test
                    if name == "create_ticket" and isinstance(result, str):
                        ticket_id = result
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
        print("All MCP server tests passed!")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("Some tests failed!")
        print("="*60)
    
    sys.exit(0 if success else 1)
