"""
Customer Success FTE - Production Agent Test Script

Test the production agent with Google Gemini API.
This script tests the agent without requiring database or Kafka.
"""

import os
import sys
import asyncio
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add production to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


async def test_agent_initialization():
    """Test 1: Agent Initialization"""
    print("\n" + "="*60)
    print("Test 1: Agent Initialization")
    print("="*60)
    
    try:
        from agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(db_pool=None)  # No database for prototype
        print("✓ Agent initialized successfully")
        print(f"  - Model: {os.getenv('GEMINI_MODEL', 'gemini-pro')}")
        print(f"  - Temperature: {os.getenv('GEMINI_TEMPERATURE', '0.7')}")
        
        return True
        
    except Exception as e:
        print(f"✗ Agent initialization failed: {e}")
        return False


async def test_tools_initialization():
    """Test 2: Tools Initialization"""
    print("\n" + "="*60)
    print("Test 2: Tools Initialization")
    print("="*60)
    
    try:
        from agent import ProductionTools, get_production_tools
        
        tools = get_production_tools(db_pool=None)
        print("✓ Tools initialized successfully")
        
        # Test tool call history
        history = tools.get_tool_call_history()
        print(f"  - Tool call history: {len(history)} calls")
        
        return True
        
    except Exception as e:
        print(f"✗ Tools initialization failed: {e}")
        return False


async def test_create_ticket():
    """Test 3: Create Ticket Tool"""
    print("\n" + "="*60)
    print("Test 3: Create Ticket Tool")
    print("="*60)
    
    try:
        from agent import call_tool
        
        result = await call_tool(
            "create_ticket",
            customer_id="test@example.com",
            issue="Test issue",
            priority="medium",
            channel="web_form",
            category="technical"
        )
        
        if result.get("success"):
            # Handle both result structures (with or without "data" key)
            data = result.get("data", result)
            print("✓ Ticket created successfully")
            print(f"  - Ticket ID: {data.get('ticket_id')}")
            print(f"  - Status: {data.get('status')}")
            print(f"  - Execution time: {data.get('execution_time_ms', 0):.2f}ms")
            return True, data.get('ticket_id')
        else:
            print(f"✗ Ticket creation failed: {result.get('error')}")
            return False, None
            
    except Exception as e:
        print(f"✗ Ticket creation failed: {e}")
        return False, None


async def test_knowledge_base_search():
    """Test 4: Knowledge Base Search"""
    print("\n" + "="*60)
    print("Test 4: Knowledge Base Search")
    print("="*60)
    
    try:
        from agent import call_tool
        
        result = await call_tool(
            "search_knowledge_base",
            query="How do I get an API key?",
            max_results=3
        )
        
        if result.get("success"):
            # Handle both result structures (with or without "data" key)
            data = result.get("data", result)
            print("✓ Knowledge base search successful")
            print(f"  - Found: {data.get('found')}")
            if data.get('found') and data.get('results'):
                print(f"  - Results: {len(data['results'])}")
                if data['results']:
                    print(f"  - First result: {data['results'][0].get('title', 'N/A')}")
            else:
                print(f"  - Message: {data.get('message', 'No results')}")
            print(f"  - Execution time: {data.get('execution_time_ms', 0):.2f}ms")
            return True
        else:
            print(f"✗ Knowledge base search failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"✗ Knowledge base search failed: {e}")
        return False


async def test_customer_history():
    """Test 5: Customer History Retrieval"""
    print("\n" + "="*60)
    print("Test 5: Customer History Retrieval")
    print("="*60)
    
    try:
        from agent import call_tool
        
        result = await call_tool(
            "get_customer_history",
            customer_id="test@example.com",
            limit=5
        )
        
        if result.get("success"):
            print("✓ Customer history retrieved successfully")
            data = result.get("data", result)
            customer = data.get('customer', {})
            print(f"  - Customer ID: {customer.get('customer_id')}")
            print(f"  - Total conversations: {customer.get('total_conversations')}")
            exec_time = data.get('execution_time_ms', 0)
            print(f"  - Execution time: {exec_time:.2f}ms")
            return True
        else:
            print(f"✗ Customer history retrieval failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"✗ Customer history retrieval failed: {e}")
        return False


async def test_escalation():
    """Test 6: Escalation Tool"""
    print("\n" + "="*60)
    print("Test 6: Escalation Tool")
    print("="*60)

    try:
        from agent import call_tool

        # First create a ticket to escalate
        ticket_result = await call_tool(
            "create_ticket",
            customer_id="test@example.com",
            issue="Escalation test",
            priority="high",
            channel="email"
        )

        # Handle both result structures (with or without "data" key)
        ticket_data = ticket_result.get("data", ticket_result)
        ticket_id = ticket_data.get("ticket_id")

        if not ticket_id:
            print(f"✗ Failed to create ticket for escalation")
            return False

        # Now escalate it
        result = await call_tool(
            "escalate_to_human",
            ticket_id=ticket_id,
            reason="pricing_inquiry",
            urgency="normal",
            notes="Test escalation"
        )

        if result.get("success"):
            # Handle both result structures
            data = result.get("data", result)
            print("✓ Escalation successful")
            print(f"  - Escalation reference: {data.get('escalation_reference', 'N/A')}")
            print(f"  - Reason: {data.get('reason', 'N/A')}")
            print(f"  - Estimated response: {data.get('estimated_response', 'N/A')}")
            print(f"  - Execution time: {data.get('execution_time_ms', 0):.2f}ms")
            return True
        else:
            print(f"✗ Escalation failed: {result.get('error')}")
            return False

    except Exception as e:
        print(f"✗ Escalation failed: {e}")
        return False


async def test_send_response():
    """Test 7: Send Response Tool"""
    print("\n" + "="*60)
    print("Test 7: Send Response Tool")
    print("="*60)
    
    try:
        from agent import call_tool
        
        # First create a ticket
        ticket_result = await call_tool(
            "create_ticket",
            customer_id="test@example.com",
            issue="Response test",
            priority="medium",
            channel="web_form"
        )
        
        # Handle both result structures (with or without "data" key)
        ticket_data = ticket_result.get("data", ticket_result)
        ticket_id = ticket_data.get("ticket_id")
        
        if not ticket_id:
            print(f"✗ Failed to create ticket for response")
            return False
        
        # Now send a response
        result = await call_tool(
            "send_response",
            ticket_id=ticket_id,
            message="Thank you for your inquiry. This is a test response.",
            channel="web_form",
            customer_name="Test User"
        )
        
        if result.get("success"):
            # Handle both result structures
            data = result.get("data", result)
            print("✓ Response sent successfully")
            print(f"  - Channel: {data.get('channel', 'N/A')}")
            print(f"  - Status: {data.get('status', 'N/A')}")
            message_preview = data.get('message', '')
            if len(message_preview) > 100:
                message_preview = message_preview[:100] + "..."
            print(f"  - Message preview: {message_preview}")
            print(f"  - Execution time: {data.get('execution_time_ms', 0):.2f}ms")
            return True
        else:
            print(f"✗ Response sending failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"✗ Response sending failed: {e}")
        return False


async def test_full_message_processing():
    """Test 8: Full Message Processing"""
    print("\n" + "="*60)
    print("Test 8: Full Message Processing")
    print("="*60)
    
    try:
        from agent import process_customer_message
        
        # Test message 1: Technical question
        message1 = {
            "channel": "web_form",
            "customer_email": "john@example.com",
            "customer_name": "John Doe",
            "content": "How do I get an API key for my account?",
            "subject": "API Key Help",
            "category": "technical",
            "priority": "medium"
        }
        
        print("Processing test message 1 (Technical question)...")
        result1 = await process_customer_message(message1)
        
        if result1.get("success"):
            print("✓ Message 1 processed successfully")
            print(f"  - Ticket ID: {result1['ticket_id']}")
            print(f"  - Should escalate: {result1.get('should_escalate', False)}")
            print(f"  - Knowledge found: {result1.get('knowledge_found', False)}")
            print(f"  - Processing time: {result1.get('processing_time_ms', 0):.2f}ms")
            print(f"  - Response preview: {result1.get('response', '')[:100]}...")
        else:
            print(f"✗ Message 1 processing failed: {result1.get('error')}")
            return False
        
        # Test message 2: Pricing inquiry (should escalate)
        message2 = {
            "channel": "email",
            "customer_email": "sales@corp.com",
            "customer_name": "Sales Team",
            "content": "What are your enterprise pricing options?",
            "subject": "Enterprise Pricing",
            "category": "pricing",
            "priority": "high"
        }
        
        print("\nProcessing test message 2 (Pricing inquiry - should escalate)...")
        result2 = await process_customer_message(message2)
        
        if result2.get("success"):
            print("✓ Message 2 processed successfully")
            print(f"  - Ticket ID: {result2['ticket_id']}")
            print(f"  - Should escalate: {result2.get('should_escalate', False)}")
            print(f"  - Escalation reason: {result2.get('escalation_reason', 'N/A')}")
            print(f"  - Processing time: {result2.get('processing_time_ms', 0):.2f}ms")
        else:
            print(f"✗ Message 2 processing failed: {result2.get('error')}")
            return False
        
        # Test message 3: WhatsApp (concise)
        message3 = {
            "channel": "whatsapp",
            "customer_phone": "+14155551234",
            "content": "hey my tests are timing out. how do i increase timeout?",
            "priority": "high"
        }
        
        print("\nProcessing test message 3 (WhatsApp - technical)...")
        result3 = await process_customer_message(message3)
        
        if result3.get("success"):
            print("✓ Message 3 processed successfully")
            print(f"  - Ticket ID: {result3['ticket_id']}")
            print(f"  - Should escalate: {result3.get('should_escalate', False)}")
            print(f"  - Processing time: {result3.get('processing_time_ms', 0):.2f}ms")
            print(f"  - Response preview: {result3.get('response', '')[:100]}...")
        else:
            print(f"✗ Message 3 processing failed: {result3.get('error')}")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Full message processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_agent_stats():
    """Test 9: Agent Statistics"""
    print("\n" + "="*60)
    print("Test 9: Agent Statistics")
    print("="*60)
    
    try:
        from agent import get_customer_success_agent
        
        agent = get_customer_success_agent()
        stats = agent.get_stats()
        
        print("✓ Agent statistics retrieved")
        print(f"  - Messages processed: {stats.get('messages_processed', 0)}")
        print(f"  - Responses sent: {stats.get('responses_sent', 0)}")
        print(f"  - Escalations: {stats.get('escalations', 0)}")
        print(f"  - Errors: {stats.get('errors', 0)}")
        
        if 'tool_usage' in stats:
            tool_stats = stats['tool_usage']
            print(f"  - Total tool calls: {tool_stats.get('total_calls', 0)}")
            calls_by_tool = tool_stats.get('calls_by_tool', {})
            for tool, count in calls_by_tool.items():
                print(f"    - {tool}: {count}")
        
        return True
        
    except Exception as e:
        print(f"✗ Agent statistics retrieval failed: {e}")
        return False


async def run_all_tests():
    """Run all production agent tests."""
    print("\n" + "="*70)
    print("  CUSTOMER SUCCESS FTE - PRODUCTION AGENT TEST SUITE")
    print("="*70)
    print(f"\nStarting tests at {__import__('datetime').datetime.utcnow().isoformat()}")
    print(f"Using Gemini API: {os.getenv('GEMINI_API_KEY', 'NOT_SET')[:10]}...")
    
    results = {
        "Agent Initialization": await test_agent_initialization(),
        "Tools Initialization": await test_tools_initialization(),
        "Create Ticket": await test_create_ticket(),
        "Knowledge Base Search": await test_knowledge_base_search(),
        "Customer History": await test_customer_history(),
        "Escalation": await test_escalation(),
        "Send Response": await test_send_response(),
        "Full Message Processing": await test_full_message_processing(),
        "Agent Statistics": await test_agent_stats()
    }
    
    # Summary
    print("\n" + "="*70)
    print("  TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {test_name}")
    
    print("\n" + "-"*70)
    print(f"  Total: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    print("="*70)
    
    if passed == total:
        print("\n  🎉 ALL TESTS PASSED! Production agent is ready.")
    else:
        print(f"\n  ⚠️  {total - passed} test(s) failed. Review the errors above.")
    
    return passed == total


if __name__ == "__main__":
    # Run tests
    success = asyncio.run(run_all_tests())
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)
