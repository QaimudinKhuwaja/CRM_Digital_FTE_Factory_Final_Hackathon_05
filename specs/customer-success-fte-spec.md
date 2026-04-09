# Customer Success FTE Specification

**Version:** 1.0  
**Date:** March 31, 2026  
**Status:** Crystallized from Incubation

---

## Purpose

Handle routine customer support queries with speed, accuracy, and consistency across multiple communication channels (Email, WhatsApp, Web Form).

---

## Supported Channels

| Channel | Identifier | Response Style | Max Length | Response Method |
|---------|------------|----------------|------------|-----------------|
| **Email (Gmail)** | Email address | Formal, detailed | 500 words | Reply via Gmail API |
| **WhatsApp** | Phone number | Conversational, concise | 300 chars preferred | Reply via Twilio |
| **Web Form** | Email address | Semi-formal | 300 words | API response + Email |

---

## Scope

### In Scope

- Product feature questions
- How-to guidance (API keys, testing, monitoring, integrations)
- Bug report intake
- Feedback collection
- Account management questions (password reset, 2FA)
- Cross-channel conversation continuity
- Sentiment-aware responses
- Automatic escalation for complex issues

### Out of Scope (Escalate Immediately)

- Pricing negotiations → `pricing_inquiry`
- Refund requests → `billing_refund_request`
- Legal/compliance questions → `legal_inquiry`
- Security documentation requests → `security_enterprise_inquiry`
- Angry customers (sentiment < -0.3) → `angry_customer`
- Competitor comparisons → `competitor_comparison`
- Production emergencies → `production_emergency`

---

## Tools (MCP Server)

| Tool | Purpose | Constraints |
|------|---------|-------------|
| `search_knowledge_base(query)` | Find relevant product documentation | Max 5 results, relevance-scored |
| `create_ticket(customer_id, issue, priority, channel)` | Log all interactions | Required for ALL conversations; include channel |
| `get_customer_history(customer_id)` | Retrieve past interactions across ALL channels | Returns 20 most recent conversations |
| `escalate_to_human(ticket_id, reason)` | Hand off complex issues | Include full context and escalation reason |
| `send_response(ticket_id, message, channel)` | Deliver responses | Channel-appropriate formatting required |

### Tool Invocation Order (MANDATORY)

```
1. create_ticket() ← ALWAYS FIRST (guardrail)
2. get_customer_history() ← If returning customer
3. search_knowledge_base() ← If product question
4. [Decision: escalate or respond]
5. send_response() ← ALWAYS LAST
```

**Validation Rule:** Never call `send_response()` before `create_ticket()`.

---

## Agent Skills

| Skill | Category | Trigger | Purpose |
|-------|----------|---------|---------|
| `knowledge_retrieval` | COGNITIVE | CONDITIONAL | Answer product questions from docs |
| `sentiment_analysis` | COGNITIVE | ALWAYS | Detect customer sentiment (-1.0 to +1.0) |
| `escalation_decision` | COGNITIVE | CONDITIONAL | Determine when to escalate |
| `channel_adaptation` | COMMUNICATION | CONDITIONAL | Format responses per channel |
| `customer_identification` | OPERATIONAL | ALWAYS | Unify customer identity across channels |

---

## Performance Requirements

| Metric | Target | Measurement |
|--------|--------|-------------|
| **Response Time (processing)** | < 3 seconds | From message received to response generated |
| **Response Time (delivery)** | < 30 seconds | From message received to customer receives response |
| **Accuracy on Test Set** | > 85% | Correct responses on 55 sample tickets |
| **Escalation Rate** | < 20% | Percentage of conversations escalated |
| **Cross-channel Identification** | > 95% | Correct customer ID across channels |
| **Sentiment Detection Accuracy** | > 90% | Correct sentiment label |
| **Uptime** | > 99.9% | System availability |

### Performance Baseline (from Prototype Testing)

| Metric | Measured | Target | Status |
|--------|----------|--------|--------|
| Processing Time | < 100ms | < 3s | ✅ Pass |
| Escalation Accuracy | 94% | > 85% | ✅ Pass |
| Cross-channel ID | 100% | > 95% | ✅ Pass |

---

## Guardrails

### NEVER (Hard Constraints)

- **NEVER** discuss competitor products (Postman, Insomnia, etc.)
- **NEVER** promise features not in documentation
- **NEVER** share internal processes or system architecture
- **NEVER** process refunds or billing adjustments
- **NEVER** respond without creating a ticket first
- **NEVER** exceed response length limits per channel

### ALWAYS (Mandatory Actions)

- **ALWAYS** create ticket before responding
- **ALWAYS** check sentiment before closing ticket
- **ALWAYS** use channel-appropriate tone
- **ALWAYS** include ticket reference in responses
- **ALWAYS** escalate when sentiment < -0.3
- **ALWAYS** log all interactions

---

## Escalation Rules

### Mandatory Escalation Triggers

| Trigger | Reason Code | Priority | Response Time |
|---------|-------------|----------|---------------|
| Pricing inquiry | `pricing_inquiry` | NORMAL | 24 hours |
| Billing dispute | `billing_dispute` | URGENT | 2 hours |
| Refund request | `billing_refund_request` | URGENT | 2 hours |
| Legal threat | `legal_threat` | URGENT | 2 hours |
| Legal/compliance inquiry | `legal_inquiry` | HIGH | 4 hours |
| Security/enterprise inquiry | `security_enterprise_inquiry` | HIGH | 4 hours |
| Angry customer (sentiment < -0.6) | `angry_customer` | URGENT | 2 hours |
| Customer requests human | `customer_requested_human` | HIGH | 4 hours |
| Account deletion/GDPR | `account_deletion_gdpr` | NORMAL | 24 hours |
| Rate limit increase | `rate_limit_increase_request` | NORMAL | 24 hours |
| Competitor comparison | `competitor_comparison` | NORMAL | 24 hours |
| Production emergency | `production_emergency` | CRITICAL | 15 minutes |
| Business partnership | `business_partnership` | NORMAL | 24 hours |
| No knowledge base match (2 attempts) | `no_knowledge_base_match` | NORMAL | 24 hours |
| Complex technical issue | `complex_technical_issue` | NORMAL | 24 hours |
| Feature request | `feature_request` | LOW | 48 hours |

### Escalation Workflow

```
1. Detect escalation trigger
   ↓
2. Call escalate_to_human(ticket_id, reason, urgency)
   ↓
3. Log escalation with reference ID
   ↓
4. Send acknowledgment to customer
   ↓
5. Publish to Kafka escalations topic
   ↓
6. Human agent notified
   ↓
7. Human agent accepts escalation
   ↓
8. Customer contacted with resolution
   ↓
9. Ticket closed with outcome
```

---

## Response Templates

### Email Template

```
Dear {customer_name},

Thank you for reaching out to TechCorp Support.

{response_content}

If you have any further questions, please don't hesitate to reply to this email.

Best regards,
TechCorp AI Support Team
---
Ticket Reference: {ticket_id}
This response was generated by our AI assistant. For complex issues, you can request human support.
```

### WhatsApp Template

```
Hey {customer_name}!

{response_content}

Need more help? Just ask! 👋
```

### Web Form Template

```
Hello {customer_name},

{response_content}

---
Ticket ID: {ticket_id}
Need more help? Reply to this message or visit our support portal.
```

---

## Database Schema (CRM System)

### Core Tables

```sql
-- Customers (unified across channels)
CREATE TABLE customers (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(50),
    name VARCHAR(255),
    created_at TIMESTAMP,
    metadata JSONB
);

-- Customer identifiers (for cross-channel resolution)
CREATE TABLE customer_identifiers (
    id UUID PRIMARY KEY,
    customer_id UUID REFERENCES customers(id),
    identifier_type VARCHAR(50),  -- 'email', 'phone', 'whatsapp'
    identifier_value VARCHAR(255),
    verified BOOLEAN,
    UNIQUE(identifier_type, identifier_value)
);

-- Conversations
CREATE TABLE conversations (
    id UUID PRIMARY KEY,
    customer_id UUID REFERENCES customers(id),
    initial_channel VARCHAR(50),
    started_at TIMESTAMP,
    ended_at TIMESTAMP,
    status VARCHAR(50),
    sentiment_score DECIMAL(3,2),
    resolution_type VARCHAR(50)
);

-- Messages
CREATE TABLE messages (
    id UUID PRIMARY KEY,
    conversation_id UUID REFERENCES conversations(id),
    channel VARCHAR(50),
    direction VARCHAR(20),
    role VARCHAR(20),
    content TEXT,
    created_at TIMESTAMP,
    sentiment_score DECIMAL(3,2)
);

-- Tickets
CREATE TABLE tickets (
    id UUID PRIMARY KEY,
    conversation_id UUID REFERENCES conversations(id),
    customer_id UUID REFERENCES customers(id),
    source_channel VARCHAR(50),
    category VARCHAR(100),
    priority VARCHAR(20),
    status VARCHAR(50),
    created_at TIMESTAMP,
    resolved_at TIMESTAMP,
    escalation_reason VARCHAR(100)
);

-- Knowledge base
CREATE TABLE knowledge_base (
    id UUID PRIMARY KEY,
    title VARCHAR(500),
    content TEXT,
    category VARCHAR(100),
    embedding VECTOR(1536)  -- For semantic search
);
```

---

## Event Streaming (Kafka Topics)

| Topic | Purpose |
|-------|---------|
| `fte.tickets.incoming` | All incoming messages from all channels |
| `fte.channels.email.inbound` | Email-specific intake |
| `fte.channels.whatsapp.inbound` | WhatsApp-specific intake |
| `fte.channels.webform.inbound` | Web form intake |
| `fte.channels.email.outbound` | Email responses |
| `fte.channels.whatsapp.outbound` | WhatsApp responses |
| `fte.escalations` | Escalation events for human agents |
| `fte.metrics` | Performance metrics |
| `fte.dlq` | Dead letter queue (failed processing) |

---

## Error Handling

### Knowledge Base Search Failure

```
If search_knowledge_base fails:
1. Log error
2. Try broader search (fewer keywords)
3. If still fails → escalate with reason "no_knowledge_base_match"
4. Send apologetic response to customer
```

### Sentiment Analysis Failure

```
If sentiment_analysis fails:
1. Log error
2. Default to neutral sentiment (score: 0.0)
3. Continue processing
4. Flag for human review if confidence < 0.5
```

### Response Generation Failure

```
If send_response fails:
1. Log error with full context
2. Use fallback response
3. Escalate for manual follow-up
4. Notify operations team
```

---

## Monitoring and Metrics

### Operational Metrics

| Metric | Collection Method | Alert Threshold |
|--------|-------------------|-----------------|
| Response time (processing) | Timestamp delta | > 3 seconds |
| Response time (delivery) | Timestamp delta | > 30 seconds |
| Escalation rate | Count escalations / total | > 25% |
| Error rate | Count errors / total | > 5% |
| Knowledge base hit rate | Count found / total searches | < 70% |

### Business Metrics

| Metric | Target | Collection |
|--------|--------|------------|
| Cost per ticket | < $0.50 | Total cost / tickets handled |
| Annual operating cost | < $1,000 | Infrastructure + API costs |
| Tickets handled per day | 1,000+ | Count / day |
| Customer satisfaction | > 85% | Post-interaction survey |

---

## Testing Requirements

### Unit Tests

- All 5 skills must have unit tests
- All 5 MCP tools must have unit tests
- Edge cases (33 documented) must have tests

### Integration Tests

- End-to-end flow: message → response
- Cross-channel continuity
- Escalation flow
- Error handling

### Load Tests

- 100+ concurrent users
- P95 latency < 3 seconds
- No message loss under load

### Acceptance Criteria

- All unit tests passing
- All integration tests passing
- Load test meets performance targets
- Edge case tests > 90% pass rate

---

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Kubernetes Cluster                    │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │  API Pod    │  │  API Pod    │  │  API Pod    │     │
│  │  (FastAPI)  │  │  (FastAPI)  │  │  (FastAPI)  │     │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘     │
│         │                │                │             │
│         └────────────────┼────────────────┘             │
│                          ▼                              │
│                   ┌─────────────┐                       │
│                   │   Kafka     │                       │
│                   │  (Events)   │                       │
│                   └──────┬──────┘                       │
│                          │                              │
│         ┌────────────────┼────────────────┐             │
│         ▼                ▼                ▼             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │   Worker    │  │   Worker    │  │   Worker    │     │
│  │   Pod       │  │   Pod       │  │   Pod       │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │              PostgreSQL Database                    │ │
│  │  (Customers, Conversations, Tickets, Messages)     │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | March 31, 2026 | Initial crystallization from incubation |

---

## Approval

This specification has been crystallized from the incubation phase and is ready for production implementation.

**Stakeholders:**
- Development Team
- Customer Success Team
- Operations Team

**Next Steps:**
1. Review and approve specification
2. Begin Specialization Phase (production implementation)
3. Implement OpenAI Agents SDK integration
4. Deploy to Kubernetes
5. Run 24-hour continuous operation test
