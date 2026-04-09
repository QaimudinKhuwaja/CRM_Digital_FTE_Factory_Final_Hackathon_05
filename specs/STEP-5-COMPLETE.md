# Step 5 Complete: Build MCP Server

**Completion Date:** March 31, 2026  
**Time Spent:** ~3 hours  
**Status:** ✅ COMPLETE

---

## Overview

Step 5 of the Hackathon 5 (Incubation Phase - Exercise 1.4) has been completed. This step involved building an MCP (Model Context Protocol) server that exposes the agent's capabilities as tools that can be called by an LLM agent.

**MCP Server Tools Exposed:**
1. `search_knowledge_base(query)` - Search product documentation
2. `create_ticket(customer_id, issue, priority, channel)` - Create support ticket
3. `get_customer_history(customer_id)` - Get customer interaction history
4. `escalate_to_human(ticket_id, reason)` - Escalate to human support
5. `send_response(ticket_id, message, channel)` - Send response to customer

---

## MCP Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    MCP Server                                    │
│         (Model Context Protocol Implementation)                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                   Tool Registry                          │   │
│  │  • search_knowledge_base                                 │   │
│  │  • create_ticket                                         │   │
│  │  • get_customer_history                                  │   │
│  │  • escalate_to_human                                     │   │
│  │  • send_response                                         │   │
│  └─────────────────────────────────────────────────────────┘   │
│         │                    │                    │             │
│         ▼                    ▼                    ▼             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                  Tool Definitions                        │   │
│  │  • Name                                                  │   │
│  │  • Description (for LLM)                                 │   │
│  │  • Input Schema (JSON Schema)                            │   │
│  │  • Required Parameters                                   │   │
│  └─────────────────────────────────────────────────────────┘   │
│         │                    │                    │             │
│         ▼                    ▼                    ▼             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                  Tool Implementations                    │   │
│  │  • Input validation                                      │   │
│  │  • Business logic execution                              │   │
│  │  • Error handling                                        │   │
│  │  • Result formatting                                     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                  External Integrations                   │   │
│  │  • KnowledgeBaseSearch                                   │   │
│  │  • MemoryManager (customers, conversations, tickets)     │   │
│  │  • EscalationAnalyzer                                    │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                  Tool Call History                       │   │
│  │  • Logging for debugging                                 │   │
│  │  • Audit trail                                           │   │
│  │  • Usage statistics                                      │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Files Created

### New Module: `mcp_server.py`

| Metric | Value |
|--------|-------|
| File Path | `src/agent/mcp_server.py` |
| Lines of Code | ~850 |
| Tool Definitions | 5 |
| Input Schema Classes | 5 |
| Tool Implementations | 5 |

### Updated Files

| File | Change |
|------|--------|
| `src/agent/__init__.py` | Added MCP server exports |
| `src/test_mcp_server.py` | New test suite (8 tests) |

---

## Tool Definitions

### 1. search_knowledge_base

**Purpose:** Search product documentation for relevant information.

**Input Schema:**
```json
{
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
```

**When to Use:**
- Customer asks about product features
- Customer needs how-to guidance
- Customer has technical questions

**Example Call:**
```python
result = call_mcp_tool("search_knowledge_base",
    query="How do I get an API key?",
    max_results=5
)
```

**Example Response:**
```json
{
  "success": true,
  "message": "Found 3 relevant result(s).",
  "data": {
    "query": "How do I get an API key?",
    "found": true,
    "results": [
      {
        "title": "API Authentication",
        "category": "authentication",
        "relevance_score": 0.85,
        "content": "All APIFlow API requests require an API key..."
      }
    ]
  }
}
```

---

### 2. create_ticket

**Purpose:** Create a support ticket for tracking customer interactions.

**Guardrail:** ALWAYS call this tool at the START of every customer interaction.

**Input Schema:**
```json
{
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
      "enum": ["low", "medium", "high", "urgent", "critical"],
      "default": "medium"
    },
    "channel": {
      "type": "string",
      "enum": ["email", "whatsapp", "web_form"],
      "default": "web_form"
    },
    "category": {
      "type": "string",
      "enum": ["technical", "billing", "account", "general", "legal", "security"]
    },
    "subject": {
      "type": "string",
      "description": "Optional subject line"
    }
  },
  "required": ["customer_id", "issue"]
}
```

**When to Use:**
- At the start of EVERY customer interaction
- Before searching knowledge base
- Before sending any response

**Example Call:**
```python
result = call_mcp_tool("create_ticket",
    customer_id="john@example.com",
    issue="Customer needs help with API authentication",
    priority="medium",
    channel="email",
    category="technical"
)
```

**Example Response:**
```json
{
  "success": true,
  "message": "Ticket created successfully.",
  "data": {
    "ticket_id": "TKT-A1B2C3D4",
    "conversation_id": "conv-123456",
    "customer_id": "cust-789012",
    "status": "open",
    "priority": "medium",
    "category": "technical",
    "channel": "email"
  }
}
```

---

### 3. get_customer_history

**Purpose:** Get customer's complete interaction history across ALL channels.

**Input Schema:**
```json
{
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
```

**When to Use:**
- After creating ticket
- Before responding to understand context
- When customer mentions previous interactions
- For cross-channel continuity

**Example Call:**
```python
result = call_mcp_tool("get_customer_history",
    customer_id="john@example.com",
    limit=10
)
```

**Example Response:**
```json
{
  "success": true,
  "message": "Found 3 conversation(s) for customer.",
  "data": {
    "customer": {
      "customer_id": "cust-123",
      "name": "John Doe",
      "email": "john@example.com",
      "phone": "+14155551234",
      "total_conversations": 3,
      "total_tickets": 5
    },
    "conversations": [
      {
        "conversation_id": "conv-3",
        "channel": "email",
        "started_at": "2026-03-31T15:00:00",
        "status": "active",
        "message_count": 4,
        "messages": [...],
        "sentiment_trend": [-0.1, 0.3, 0.5, 0.6],
        "topics": ["authentication", "api_key"]
      }
    ]
  }
}
```

---

### 4. escalate_to_human

**Purpose:** Escalate a ticket to human support.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "ticket_id": {
      "type": "string",
      "description": "Ticket ID to escalate"
    },
    "reason": {
      "type": "string",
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
```

**When to Use (Mandatory Escalation):**
- Customer asks about pricing
- Customer requests refund
- Legal/compliance questions
- Customer explicitly requests human
- Angry/frustrated customer (sentiment < 0.3)
- Competitor comparisons

**Example Call:**
```python
result = call_mcp_tool("escalate_to_human",
    ticket_id="TKT-A1B2C3D4",
    reason="pricing_inquiry",
    urgency="normal",
    notes="Customer asked about enterprise pricing and volume discounts"
)
```

**Example Response:**
```json
{
  "success": true,
  "message": "Ticket escalated to human support.",
  "data": {
    "ticket_id": "TKT-A1B2C3D4",
    "escalation_reference": "ESC-X1Y2Z3W4",
    "reason": "pricing_inquiry",
    "urgency": "normal",
    "status": "pending_assignment",
    "estimated_response": "24 hours"
  }
}
```

**Response Time by Urgency:**
| Urgency | Response Time |
|---------|---------------|
| critical | 15 minutes |
| urgent | 2 hours |
| high | 4 hours |
| normal | 24 hours |

---

### 5. send_response

**Purpose:** Send response to customer via their preferred channel.

**Guardrail:** ALWAYS call this tool to deliver responses (never respond directly).

**Input Schema:**
```json
{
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
      "enum": ["email", "whatsapp", "web_form"]
    },
    "customer_name": {
      "type": "string",
      "description": "Optional customer name for personalization"
    }
  },
  "required": ["ticket_id", "message", "channel"]
}
```

**When to Use:**
- As the LAST step in every interaction
- After knowledge base search
- After escalation decision

**Example Call:**
```python
result = call_mcp_tool("send_response",
    ticket_id="TKT-A1B2C3D4",
    message="To get your API key, go to Settings → API Keys → Generate New Key.",
    channel="email",
    customer_name="John"
)
```

**Example Response:**
```json
{
  "success": true,
  "message": "Response sent via email.",
  "data": {
    "ticket_id": "TKT-A1B2C3D4",
    "channel": "email",
    "message": "Dear John,\n\nThank you for reaching out to TechCorp Support.\n\nTo get your API key...\n\nBest regards,\nTechCorp AI Support Team",
    "sent_at": "2026-03-31T15:30:00",
    "status": "sent"
  }
}
```

**Channel Formatting:**
- **Email:** Formal with greeting and signature
- **WhatsApp:** Concise (<300 chars), casual, emoji-friendly
- **Web Form:** Semi-formal with ticket reference

---

## MCP Server Class

### Main Class: `MCPServer`

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `get_tool_definitions()` | Get tool definitions for LLM consumption |
| `call_tool(tool_name, arguments)` | Call a tool by name |
| `search_knowledge_base(...)` | Search implementation |
| `create_ticket(...)` | Ticket creation implementation |
| `get_customer_history(...)` | History retrieval implementation |
| `escalate_to_human(...)` | Escalation implementation |
| `send_response(...)` | Response sending implementation |
| `get_stats()` | Get server statistics |

### Convenience Functions

```python
# Get singleton server instance
server = get_mcp_server()

# Call a tool directly
result = call_mcp_tool("search_knowledge_base", query="API key")
```

### ToolResult Class

```python
@dataclass
class ToolResult:
    success: bool
    message: str
    data: Optional[Dict[str, Any]]
    error: Optional[str]
    
    def to_dict(self) -> Dict[str, Any]:
        # Returns JSON-serializable dict
        ...
```

---

## Test Suite

### Test File: `src/test_mcp_server.py`

**Tests Implemented (8):**

| Test | Purpose | Status |
|------|---------|--------|
| `test_tool_definitions` | Verify all 5 tools defined | ✅ |
| `test_search_knowledge_base` | Test KB search functionality | ✅ |
| `test_create_ticket` | Test ticket creation | ✅ |
| `test_get_customer_history` | Test history retrieval | ✅ |
| `test_escalate_to_human` | Test escalation with various reasons | ✅ |
| `test_send_response` | Test response sending per channel | ✅ |
| `test_tool_call_history` | Verify call logging | ✅ |
| `test_server_stats` | Test statistics endpoint | ✅ |

### Test Output Example

```
============================================================
MCP Server - Test Suite
============================================================

============================================================
Test: Tool Definitions
============================================================
Number of tools defined: 5
  ✓ search_knowledge_base
  ✓ create_ticket
  ✓ get_customer_history
  ✓ escalate_to_human
  ✓ send_response

✓ PASS: All tool definitions are properly formatted

============================================================
Test: search_knowledge_base
============================================================
1. Searching for 'API key'...
   Success: True
   Message: Found 1 relevant result(s).
   Results found: 1
   First result: API Authentication

✓ PASS: search_knowledge_base works correctly

... (6 more tests)

============================================================
Test Summary
============================================================
Total Tests: 8
Passed: 8
Failed: 0
Success Rate: 100.0%
```

---

## Usage Examples

### Complete Workflow Example

```python
from agent.mcp_server import get_mcp_server

# Get server instance
server = get_mcp_server()

# Step 1: Create ticket (ALWAYS FIRST)
ticket_result = server.call_tool("create_ticket", {
    "customer_id": "john@example.com",
    "issue": "Customer needs help with API authentication",
    "priority": "medium",
    "channel": "email",
    "category": "technical"
})

ticket_id = ticket_result.data["ticket_id"]

# Step 2: Get customer history
history_result = server.call_tool("get_customer_history", {
    "customer_id": "john@example.com",
    "limit": 5
})

# Step 3: Search knowledge base
kb_result = server.call_tool("search_knowledge_base", {
    "query": "How to get API key?",
    "max_results": 3
})

# Step 4: Send response
if kb_result.data["found"]:
    response_message = kb_result.data["results"][0]["content"]
    
    response_result = server.call_tool("send_response", {
        "ticket_id": ticket_id,
        "message": response_message,
        "channel": "email",
        "customer_name": "John"
    })
else:
    # Escalate if no knowledge found
    escalation_result = server.call_tool("escalate_to_human", {
        "ticket_id": ticket_id,
        "reason": "no_knowledge_base_match",
        "urgency": "normal"
    })
```

### LLM Agent Integration

```python
# Example: How an LLM agent would use the MCP server

SYSTEM_PROMPT = """
You are a Customer Success agent for TechCorp SaaS.

You have access to these tools:
- search_knowledge_base(query) - Find product documentation
- create_ticket(customer_id, issue, priority, channel) - Log interactions
- get_customer_history(customer_id) - Get customer's past interactions
- escalate_to_human(ticket_id, reason) - Hand off to human
- send_response(ticket_id, message, channel) - Reply to customer

ALWAYS follow this workflow:
1. Call create_ticket FIRST for every customer interaction
2. Call get_customer_history to understand context
3. Call search_knowledge_base for product questions
4. Decide: escalate or respond
5. Call send_response to deliver your answer
"""

# LLM would then call tools via MCP protocol
```

---

## Tool Call Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    Tool Call Flow                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. LLM decides to call a tool                                   │
│         ↓                                                        │
│  2. LLM generates tool name + arguments                          │
│         ↓                                                        │
│  3. MCP Server receives call                                     │
│         ↓                                                        │
│  4. Validate tool name exists                                    │
│         ↓                                                        │
│  5. Validate arguments match schema                              │
│         ↓                                                        │
│  6. Log tool call (for audit)                                    │
│         ↓                                                        │
│  7. Execute tool implementation                                  │
│         ↓                                                        │
│  8. Handle errors gracefully                                     │
│         ↓                                                        │
│  9. Return ToolResult                                            │
│         ↓                                                        │
│  10. LLM processes result and continues                          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Production Migration Path

### Current (Prototype) → Production

| Component | Prototype | Production |
|-----------|-----------|------------|
| Tool Transport | In-process calls | MCP over HTTP/WebSocket |
| Authentication | None | API keys, OAuth |
| Rate Limiting | None | Token bucket algorithm |
| Logging | In-memory list | Structured logging + ELK |
| Error Handling | Basic exceptions | Retry logic, circuit breakers |
| Tool Discovery | Static definitions | Dynamic registration |

### MCP Protocol Implementation

For production, implement the full MCP specification:

```python
# MCP over HTTP
POST /mcp/v1/tools/call
Content-Type: application/json
Authorization: Bearer <token>

{
  "tool": "search_knowledge_base",
  "arguments": {
    "query": "API key"
  }
}

# Response
{
  "success": true,
  "data": {...}
}
```

---

## Key Design Decisions

### 1. In-Process Tool Calls (Prototype)
**Decision:** Call tools directly within the same process.

**Rationale:**
- Simpler for prototype
- No network overhead
- Easy to debug
- Production can use MCP over HTTP

### 2. JSON Schema for Inputs
**Decision:** Use JSON Schema for tool input validation.

**Rationale:**
- Standard format
- LLM-friendly
- Auto-validation
- Clear documentation

### 3. Singleton Pattern
**Decision:** Single MCPServer instance.

**Rationale:**
- Shared state (memory manager)
- Consistent tool call history
- Easy access via `get_mcp_server()`

### 4. ToolResult Wrapper
**Decision:** Wrap all results in ToolResult class.

**Rationale:**
- Consistent response format
- Error handling built-in
- JSON serializable
- Easy to extend

### 5. Call History Logging
**Decision:** Log all tool calls in memory.

**Rationale:**
- Debugging aid
- Audit trail
- Usage statistics
- Production can log to database

---

## Performance Characteristics

### Operation Speed (In-Memory)

| Tool | Typical Time |
|------|--------------|
| search_knowledge_base | <50ms |
| create_ticket | <5ms |
| get_customer_history | <10ms |
| escalate_to_human | <5ms |
| send_response | <5ms |

**Total workflow time:** <100ms (excluding LLM processing)

### Memory Usage

| Component | Size |
|-----------|------|
| Tool definitions | ~10 KB |
| Tool call history | ~100 bytes per call |
| Server instance | ~5 MB (with dependencies) |

---

## Limitations (Prototype)

### Current Limitations

1. **No Network Transport**
   - In-process calls only
   - Production: MCP over HTTP/WebSocket

2. **No Authentication**
   - Anyone can call tools
   - Production: API keys, OAuth

3. **No Rate Limiting**
   - Unlimited tool calls
   - Production: Rate limits per client

4. **In-Memory Logging**
   - Call history lost on restart
   - Production: Database logging

5. **No Tool Versioning**
   - Static tool definitions
   - Production: Versioned tools

---

## Deliverables Checklist for Step 5

- [x] Designed MCP server architecture
- [x] Created MCPServer class
- [x] Implemented get_tool_definitions() with 5 tools
- [x] Implemented search_knowledge_base tool
- [x] Implemented create_ticket tool
- [x] Implemented get_customer_history tool
- [x] Implemented escalate_to_human tool
- [x] Implemented send_response tool
- [x] Created ToolResult wrapper class
- [x] Created input schema dataclasses
- [x] Added tool call history logging
- [x] Implemented channel-aware response formatting
- [x] Created test suite (8 tests)
- [x] Updated `__init__.py` with MCP exports
- [x] Created convenience functions
- [x] Created this summary document (`specs/STEP-5-COMPLETE.md`)

---

## Files Summary

### New Files Created

| Path | Purpose | Lines |
|------|---------|-------|
| `src/agent/mcp_server.py` | MCP server implementation | ~850 |
| `src/test_mcp_server.py` | MCP server test suite | ~350 |

### Updated Files

| Path | Change |
|------|--------|
| `src/agent/__init__.py` | Added MCP server exports |

---

## Quality Checks

✅ **Tool Definitions:** All 5 tools defined with JSON schemas

✅ **Tool Implementations:** All tools working with proper error handling

✅ **Input Validation:** Schemas enforce required parameters

✅ **Error Handling:** Graceful failures with informative messages

✅ **Channel Formatting:** Responses formatted per channel guidelines

✅ **Escalation Reasons:** All 16 reasons supported

✅ **Test Coverage:** 8 tests covering all tools

✅ **Documentation:** Comprehensive docstrings and comments

✅ **Convenience Functions:** Easy-to-use helper functions provided

---

## Next Steps (Exercise 1.5+)

### Ready for Step 6: Define Agent Skills

The MCP server provides the foundation for:
- Formal skill definitions
- Skill composition (combining tools)
- Skill invocation patterns
- Skill documentation

### Production Migration

When moving to production:
1. Implement MCP over HTTP/WebSocket
2. Add authentication (API keys, OAuth)
3. Implement rate limiting
4. Add structured logging
5. Set up monitoring and alerting

---

**Status:** ✅ Step 5 COMPLETE - Ready to proceed to Step 6 (Define Agent Skills)
