"""
MCP (Model Context Protocol) Server for Customer Success FTE

Exposes the agent's capabilities as tools that can be called by an LLM agent.
This implements the MCP specification for tool definitions and execution.

Tools exposed:
1. search_knowledge_base(query) - Search product documentation
2. create_ticket(customer_id, issue, priority, channel) - Create support ticket
3. get_customer_history(customer_id) - Get customer's interaction history
4. escalate_to_human(ticket_id, reason) - Escalate to human support
5. send_response(ticket_id, message, channel) - Send response to customer
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Optional, Union
from enum import Enum
import json
import uuid
from datetime import datetime

# Import agent modules
from .normalizer import Channel, Priority
from .knowledge_base import KnowledgeBaseSearch
from .memory import (
    MemoryManager, get_memory_manager,
    CustomerProfile, Conversation, Message, Ticket,
    ConversationStatus, TicketStatus
)
from .escalation import EscalationAnalyzer, EscalationReason


# =============================================================================
# Tool Input/Output Schemas
# =============================================================================

@dataclass
class SearchKnowledgeBaseInput:
    """Input schema for search_knowledge_base tool."""
    query: str
    max_results: int = 5
    category: Optional[str] = None


@dataclass
class CreateTicketInput:
    """Input schema for create_ticket tool."""
    customer_id: str
    issue: str
    priority: str = "medium"
    channel: str = "web_form"
    category: Optional[str] = None
    subject: Optional[str] = None


@dataclass
class GetCustomerHistoryInput:
    """Input schema for get_customer_history tool."""
    customer_id: str
    limit: int = 20


@dataclass
class EscalateToHumanInput:
    """Input schema for escalate_to_human tool."""
    ticket_id: str
    reason: str
    urgency: str = "normal"
    notes: Optional[str] = None


@dataclass
class SendResponseInput:
    """Input schema for send_response tool."""
    ticket_id: str
    message: str
    channel: str
    customer_name: Optional[str] = None


# =============================================================================
# Tool Result Types
# =============================================================================

@dataclass
class ToolResult:
    """Base class for tool results."""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        result = {
            "success": self.success,
            "message": self.message
        }
        if self.data:
            result["data"] = self.data
        if self.error:
            result["error"] = self.error
        return result


# =============================================================================
# MCP Server Class
# =============================================================================

class MCPServer:
    """
    MCP Server for Customer Success FTE.
    
    Exposes agent capabilities as tools that can be called by an LLM.
    Implements the Model Context Protocol specification.
    
    Tools:
    1. search_knowledge_base - Search product documentation
    2. create_ticket - Create support ticket
    3. get_customer_history - Get customer interaction history
    4. escalate_to_human - Escalate to human support
    5. send_response - Send response to customer
    """
    
    def __init__(self, memory_manager: MemoryManager = None):
        """
        Initialize the MCP server.
        
        Args:
            memory_manager: Optional memory manager instance
        """
        self.memory_manager = memory_manager or get_memory_manager()
        self.knowledge_base = KnowledgeBaseSearch()
        self.escalation_analyzer = EscalationAnalyzer()
        
        # Tool registry
        self.tools = {
            "search_knowledge_base": self.search_knowledge_base,
            "create_ticket": self.create_ticket,
            "get_customer_history": self.get_customer_history,
            "escalate_to_human": self.escalate_to_human,
            "send_response": self.send_response
        }
        
        # Tool call history for debugging
        self.tool_call_history: List[Dict[str, Any]] = []
    
    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """
        Get MCP tool definitions for LLM consumption.
        
        Returns:
            List of tool definitions with name, description, and input schema
        """
        return [
            {
                "name": "search_knowledge_base",
                "description": """Search product documentation for relevant information.

Use this tool when the customer asks questions about:
- Product features and how to use them
- API authentication and API keys
- Testing and test configuration
- Monitoring and alerts
- Integrations (GitHub, PagerDuty, webhooks)
- Team management and permissions
- Account settings

Args:
    query: The search query (customer's question)
    max_results: Maximum number of results to return (default: 5)
    category: Optional category filter (technical, account, etc.)

Returns:
    Formatted search results with relevance scores, or message if no results found.""",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query"
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum results to return",
                            "default": 5
                        },
                        "category": {
                            "type": "string",
                            "description": "Optional category filter",
                            "enum": ["technical", "account", "billing", "general"]
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "create_ticket",
                "description": """Create a support ticket for tracking customer interactions.

ALWAYS call this tool at the START of every customer interaction.
This ensures all interactions are logged and trackable.

Args:
    customer_id: Unique customer identifier (email or UUID)
    issue: Description of the customer's issue or question
    priority: Priority level (low, medium, high, urgent, critical)
    channel: Source channel (email, whatsapp, web_form)
    category: Issue category (technical, billing, account, general)
    subject: Optional subject line

Returns:
    Ticket ID for tracking the interaction.""",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "customer_id": {
                            "type": "string",
                            "description": "Customer identifier (email or UUID)"
                        },
                        "issue": {
                            "type": "string",
                            "description": "Description of the issue"
                        },
                        "priority": {
                            "type": "string",
                            "description": "Priority level",
                            "enum": ["low", "medium", "high", "urgent", "critical"],
                            "default": "medium"
                        },
                        "channel": {
                            "type": "string",
                            "description": "Source channel",
                            "enum": ["email", "whatsapp", "web_form"],
                            "default": "web_form"
                        },
                        "category": {
                            "type": "string",
                            "description": "Issue category",
                            "enum": ["technical", "billing", "account", "general", "legal", "security"]
                        },
                        "subject": {
                            "type": "string",
                            "description": "Optional subject line"
                        }
                    },
                    "required": ["customer_id", "issue"]
                }
            },
            {
                "name": "get_customer_history",
                "description": """Get customer's complete interaction history across ALL channels.

Use this tool to understand context from previous conversations.
This helps identify if the customer has contacted us before about this issue.
Works across channels - shows email, WhatsApp, and web form interactions.

Args:
    customer_id: Unique customer identifier
    limit: Maximum number of conversations to return (default: 20)

Returns:
    List of conversations with messages, sorted by date (most recent first).""",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "customer_id": {
                            "type": "string",
                            "description": "Customer identifier"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Maximum conversations to return",
                            "default": 20
                        }
                    },
                    "required": ["customer_id"]
                }
            },
            {
                "name": "escalate_to_human",
                "description": """Escalate a ticket to human support.

Use this tool when:
- Customer asks about pricing or refunds
- Customer sentiment is negative (frustrated/angry)
- You cannot find relevant information after 2 search attempts
- Customer explicitly requests human help
- Legal, security, or compliance questions
- Competitor comparisons requested

Args:
    ticket_id: The ticket to escalate
    reason: Reason for escalation (pricing_inquiry, angry_customer, etc.)
    urgency: Escalation urgency (normal, high, urgent, critical)
    notes: Additional context for the human agent

Returns:
    Confirmation of escalation with reference ID.""",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "ticket_id": {
                            "type": "string",
                            "description": "Ticket ID to escalate"
                        },
                        "reason": {
                            "type": "string",
                            "description": "Reason for escalation",
                            "enum": [
                                "pricing_inquiry",
                                "billing_dispute",
                                "billing_refund_request",
                                "legal_threat",
                                "legal_inquiry",
                                "security_enterprise_inquiry",
                                "angry_customer",
                                "customer_requested_human",
                                "account_deletion_gdpr",
                                "rate_limit_increase_request",
                                "competitor_comparison",
                                "production_emergency",
                                "business_partnership",
                                "no_knowledge_base_match",
                                "complex_technical_issue",
                                "feature_request"
                            ]
                        },
                        "urgency": {
                            "type": "string",
                            "description": "Escalation urgency",
                            "enum": ["normal", "high", "urgent", "critical"],
                            "default": "normal"
                        },
                        "notes": {
                            "type": "string",
                            "description": "Additional context for human agent"
                        }
                    },
                    "required": ["ticket_id", "reason"]
                }
            },
            {
                "name": "send_response",
                "description": """Send response to customer via their preferred channel.

ALWAYS call this tool to deliver responses to customers.
The response will be automatically formatted for the channel:
- Email: Formal with greeting and signature
- WhatsApp: Concise and conversational
- Web Form: Semi-formal with ticket reference

Args:
    ticket_id: The ticket to respond to
    message: The response message content
    channel: Target channel (email, whatsapp, web_form)
    customer_name: Optional customer name for personalization

Returns:
    Delivery status confirmation.""",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "ticket_id": {
                            "type": "string",
                            "description": "Ticket ID to respond to"
                        },
                        "message": {
                            "type": "string",
                            "description": "Response message content"
                        },
                        "channel": {
                            "type": "string",
                            "description": "Target channel",
                            "enum": ["email", "whatsapp", "web_form"]
                        },
                        "customer_name": {
                            "type": "string",
                            "description": "Optional customer name"
                        }
                    },
                    "required": ["ticket_id", "message", "channel"]
                }
            }
        ]
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> ToolResult:
        """
        Call a tool by name with arguments.
        
        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments as dictionary
            
        Returns:
            ToolResult with success status and data
        """
        if tool_name not in self.tools:
            return ToolResult(
                success=False,
                message=f"Unknown tool: {tool_name}",
                error=f"Available tools: {list(self.tools.keys())}"
            )
        
        # Log tool call
        self.tool_call_history.append({
            "tool_name": tool_name,
            "arguments": arguments,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Call the tool
        try:
            tool_func = self.tools[tool_name]
            result = tool_func(**arguments)
            return result
        except TypeError as e:
            return ToolResult(
                success=False,
                message=f"Invalid arguments for {tool_name}",
                error=str(e)
            )
        except Exception as e:
            return ToolResult(
                success=False,
                message=f"Error executing {tool_name}",
                error=str(e)
            )
    
    # ==========================================================================
    # Tool Implementations
    # ==========================================================================
    
    def search_knowledge_base(self, query: str, max_results: int = 5,
                              category: Optional[str] = None) -> ToolResult:
        """
        Search product documentation for relevant information.
        
        Args:
            query: Search query string
            max_results: Maximum results to return
            category: Optional category filter
            
        Returns:
            ToolResult with formatted search results
        """
        try:
            # Perform search
            search_response = self.knowledge_base.search(query, max_results, category)
            
            if not search_response.found:
                return ToolResult(
                    success=True,
                    message="No relevant documentation found.",
                    data={
                        "query": query,
                        "found": False,
                        "results": []
                    }
                )
            
            # Format results
            formatted_results = []
            for result in search_response.results:
                formatted_results.append({
                    "title": result.title,
                    "category": result.category,
                    "relevance_score": round(result.relevance_score, 2),
                    "content": result.content[:500] + "..." if len(result.content) > 500 else result.content
                })
            
            return ToolResult(
                success=True,
                message=f"Found {len(formatted_results)} relevant result(s).",
                data={
                    "query": query,
                    "found": True,
                    "results": formatted_results
                }
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                message="Error searching knowledge base",
                error=str(e)
            )
    
    def create_ticket(self, customer_id: str, issue: str,
                      priority: str = "medium", channel: str = "web_form",
                      category: Optional[str] = None,
                      subject: Optional[str] = None) -> ToolResult:
        """
        Create a support ticket for tracking.
        
        Args:
            customer_id: Customer identifier
            issue: Issue description
            priority: Priority level
            channel: Source channel
            category: Issue category
            subject: Optional subject
            
        Returns:
            ToolResult with ticket ID
        """
        try:
            # Get or create customer
            customer = self.memory_manager.get_or_create_customer(
                email=customer_id if "@" in customer_id else None,
                phone=customer_id if "@" not in customer_id else None
            )
            
            # Create conversation
            conversation = self.memory_manager.create_conversation(
                customer_id=customer.id,
                channel=channel
            )
            
            # Create ticket
            ticket = self.memory_manager.create_ticket(
                customer_id=customer.id,
                conversation_id=conversation.id,
                channel=channel,
                category=category or "general",
                priority=priority,
                subject=subject,
                description=issue
            )
            
            return ToolResult(
                success=True,
                message=f"Ticket created successfully.",
                data={
                    "ticket_id": ticket.id,
                    "conversation_id": conversation.id,
                    "customer_id": customer.id,
                    "status": ticket.status.value,
                    "priority": ticket.priority,
                    "category": ticket.category,
                    "channel": ticket.source_channel
                }
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                message="Error creating ticket",
                error=str(e)
            )
    
    def get_customer_history(self, customer_id: str,
                             limit: int = 20) -> ToolResult:
        """
        Get customer's interaction history across all channels.
        
        Args:
            customer_id: Customer identifier
            limit: Maximum conversations to return
            
        Returns:
            ToolResult with conversation history
        """
        try:
            # Resolve customer
            customer = self.memory_manager.resolve_customer(
                email=customer_id if "@" in customer_id else None,
                phone=customer_id if "@" not in customer_id else None
            )
            
            if not customer:
                return ToolResult(
                    success=False,
                    message=f"Customer not found: {customer_id}",
                    error="Customer does not exist in the system"
                )
            
            # Get history
            history = self.memory_manager.get_customer_history(customer.id, limit)
            
            # Get customer info
            customer_info = {
                "customer_id": customer.id,
                "name": customer.name,
                "email": customer.primary_email,
                "phone": customer.primary_phone,
                "total_conversations": customer.total_conversations,
                "total_tickets": customer.total_tickets
            }
            
            return ToolResult(
                success=True,
                message=f"Found {len(history)} conversation(s) for customer.",
                data={
                    "customer": customer_info,
                    "conversations": history
                }
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                message="Error retrieving customer history",
                error=str(e)
            )
    
    def escalate_to_human(self, ticket_id: str, reason: str,
                          urgency: str = "normal",
                          notes: Optional[str] = None) -> ToolResult:
        """
        Escalate a ticket to human support.
        
        Args:
            ticket_id: Ticket to escalate
            reason: Escalation reason
            urgency: Escalation urgency
            notes: Additional notes
            
        Returns:
            ToolResult with escalation confirmation
        """
        try:
            # Get ticket
            ticket = self.memory_manager.get_ticket(ticket_id)
            
            if not ticket:
                return ToolResult(
                    success=False,
                    message=f"Ticket not found: {ticket_id}",
                    error="Ticket does not exist"
                )
            
            # Validate reason
            valid_reasons = [e.value for e in EscalationReason]
            if reason not in valid_reasons:
                return ToolResult(
                    success=False,
                    message=f"Invalid escalation reason: {reason}",
                    error=f"Valid reasons: {valid_reasons}"
                )
            
            # Escalate ticket
            ticket.escalate(reason=reason, assigned_to="pending")
            if notes:
                ticket.metadata["escalation_notes"] = notes
                ticket.metadata["escalation_urgency"] = urgency
            
            # Generate escalation reference
            escalation_ref = f"ESC-{uuid.uuid4().hex[:8].upper()}"
            
            return ToolResult(
                success=True,
                message=f"Ticket escalated to human support.",
                data={
                    "ticket_id": ticket_id,
                    "escalation_reference": escalation_ref,
                    "reason": reason,
                    "urgency": urgency,
                    "status": "pending_assignment",
                    "estimated_response": self._get_response_time(urgency)
                }
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                message="Error escalating ticket",
                error=str(e)
            )
    
    def send_response(self, ticket_id: str, message: str,
                      channel: str, customer_name: Optional[str] = None) -> ToolResult:
        """
        Send response to customer via their channel.
        
        Args:
            ticket_id: Ticket to respond to
            message: Response content
            channel: Target channel
            customer_name: Optional customer name
            
        Returns:
            ToolResult with delivery status
        """
        try:
            # Get ticket
            ticket = self.memory_manager.get_ticket(ticket_id)
            
            if not ticket:
                return ToolResult(
                    success=False,
                    message=f"Ticket not found: {ticket_id}",
                    error="Ticket does not exist"
                )
            
            # Format response based on channel
            formatted_message = self._format_response_for_channel(
                message=message,
                channel=channel,
                customer_name=customer_name,
                ticket_id=ticket_id
            )
            
            # In prototype, we just store the response
            # Production would actually send via Gmail/Twilio/etc.
            response_record = {
                "ticket_id": ticket_id,
                "channel": channel,
                "message": formatted_message,
                "sent_at": datetime.utcnow().isoformat(),
                "status": "sent"  # In prototype, always "sent"
            }
            
            # Update ticket status
            if ticket.status == TicketStatus.OPEN:
                ticket.status = TicketStatus.PROCESSING
            
            return ToolResult(
                success=True,
                message=f"Response sent via {channel}.",
                data=response_record
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                message="Error sending response",
                error=str(e)
            )
    
    # ==========================================================================
    # Helper Methods
    # ==========================================================================
    
    def _format_response_for_channel(self, message: str, channel: str,
                                      customer_name: Optional[str],
                                      ticket_id: str) -> str:
        """Format response based on channel."""
        name = customer_name or "there"
        
        if channel == "email":
            return f"""Dear {name},

Thank you for reaching out to TechCorp Support.

{message}

If you have any further questions, please don't hesitate to reply to this email.

Best regards,
TechCorp AI Support Team
---
Ticket Reference: {ticket_id}"""
        
        elif channel == "whatsapp":
            # Keep it short for WhatsApp
            if len(message) > 300:
                message = message[:297] + "..."
            return f"Hey {name}!\n\n{message}\n\nNeed more help? Just ask! 👋"
        
        else:  # web_form
            return f"""Hello {name},

{message}

---
Ticket ID: {ticket_id}
Need more help? Reply to this message."""
    
    def _get_response_time(self, urgency: str) -> str:
        """Get estimated response time based on urgency."""
        times = {
            "critical": "15 minutes",
            "urgent": "2 hours",
            "high": "4 hours",
            "normal": "24 hours"
        }
        return times.get(urgency, "24 hours")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get MCP server statistics."""
        return {
            "tools_available": list(self.tools.keys()),
            "total_tool_calls": len(self.tool_call_history),
            "memory_stats": self.memory_manager.get_stats()
        }


# =============================================================================
# Convenience Functions
# =============================================================================

# Global server instance
_mcp_server: Optional[MCPServer] = None


def get_mcp_server() -> MCPServer:
    """Get or create the MCP server singleton."""
    global _mcp_server
    if _mcp_server is None:
        _mcp_server = MCPServer()
    return _mcp_server


def call_mcp_tool(tool_name: str, **kwargs) -> ToolResult:
    """
    Convenience function to call an MCP tool.
    
    Args:
        tool_name: Name of the tool
        **kwargs: Tool arguments
        
    Returns:
        ToolResult
    """
    server = get_mcp_server()
    return server.call_tool(tool_name, kwargs)


# =============================================================================
# CLI Interface for Testing
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("MCP Server - Customer Success FTE")
    print("=" * 60)
    print()
    
    server = get_mcp_server()
    
    # Show tool definitions
    print("Available Tools:")
    print("-" * 40)
    for tool in server.get_tool_definitions():
        print(f"  • {tool['name']}")
    print()
    
    # Demo tool calls
    print("Running Demo Tool Calls:")
    print("=" * 60)
    
    # 1. Search knowledge base
    print("\n1. Testing search_knowledge_base...")
    result = server.call_tool("search_knowledge_base", {
        "query": "How do I get an API key?"
    })
    print(f"   Success: {result.success}")
    print(f"   Message: {result.message}")
    if result.data:
        print(f"   Results: {len(result.data.get('results', []))} found")
    
    # 2. Create ticket
    print("\n2. Testing create_ticket...")
    result = server.call_tool("create_ticket", {
        "customer_id": "demo@example.com",
        "issue": "Need help with API authentication",
        "priority": "medium",
        "channel": "email",
        "category": "technical"
    })
    print(f"   Success: {result.success}")
    if result.data:
        print(f"   Ticket ID: {result.data.get('ticket_id')}")
        ticket_id = result.data.get('ticket_id')
    
    # 3. Get customer history
    print("\n3. Testing get_customer_history...")
    result = server.call_tool("get_customer_history", {
        "customer_id": "demo@example.com",
        "limit": 10
    })
    print(f"   Success: {result.success}")
    if result.data:
        convs = len(result.data.get('conversations', []))
        print(f"   Conversations: {convs}")
    
    # 4. Escalate ticket (if we have one)
    if 'ticket_id' in dir():
        print(f"\n4. Testing escalate_to_human...")
        result = server.call_tool("escalate_to_human", {
            "ticket_id": ticket_id,
            "reason": "complex_technical_issue",
            "urgency": "normal",
            "notes": "Demo escalation"
        })
        print(f"   Success: {result.success}")
        if result.data:
            print(f"   Reference: {result.data.get('escalation_reference')}")
    
    # 5. Send response
    if 'ticket_id' in dir():
        print(f"\n5. Testing send_response...")
        result = server.call_tool("send_response", {
            "ticket_id": ticket_id,
            "message": "Thank you for contacting us. Here's how to get your API key...",
            "channel": "email",
            "customer_name": "Demo User"
        })
        print(f"   Success: {result.success}")
        print(f"   Message: {result.message}")
    
    # Show stats
    print("\n" + "=" * 60)
    print("Server Statistics:")
    print("-" * 40)
    stats = server.get_stats()
    print(f"   Tools: {', '.join(stats['tools_available'])}")
    print(f"   Total Tool Calls: {stats['total_tool_calls']}")
    
    print("\n" + "=" * 60)
    print("MCP Server demo complete!")
    print("=" * 60)
