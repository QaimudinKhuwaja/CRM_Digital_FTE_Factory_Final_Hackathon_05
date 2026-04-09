# Transition Checklist: General Agent → Custom Agent

**Date:** April 2, 2026
**Status:** In Progress

---

## 1. Discovered Requirements

From the incubation phase, we discovered these requirements:

### Functional Requirements
- [x] **R-001:** Support 3 channels: Email (Gmail), WhatsApp, Web Form
- [x] **R-002:** Unified customer identity across all channels
- [x] **R-003:** Cross-channel conversation continuity
- [x] **R-004:** Sentiment analysis on every message
- [x] **R-005:** Automatic escalation based on triggers
- [x] **R-006:** Channel-specific response formatting
- [x] **R-007:** Knowledge base search for product questions
- [x] **R-008:** Ticket lifecycle management
- [x] **R-009:** Performance < 3 seconds processing time
- [x] **R-010:** Escalation rate < 20%

### Technical Requirements
- [x] **R-101:** PostgreSQL database with pgvector
- [x] **R-102:** Kafka event streaming
- [x] **R-103:** FastAPI REST API
- [x] **R-104:** Kubernetes deployment
- [x] **R-105:** Docker containerization
- [x] **R-106:** Async processing
- [x] **R-107:** Structured logging
- [x] **R-108:** Metrics collection

---

## 2. Working Prompts from Incubation

### System Prompt That Worked

```
You are a Customer Success agent for TechCorp SaaS.

Your Purpose:
Handle routine customer support queries with speed, accuracy, and empathy across multiple channels.

Channel Awareness:
- Email: Formal, detailed responses. Include proper greeting and signature.
- WhatsApp: Concise, conversational. Keep responses under 300 characters when possible.
- Web Form: Semi-formal, helpful. Balance detail with readability.

Required Workflow (ALWAYS follow this order):
1. Acknowledge the customer's question
2. Provide helpful, accurate information from your knowledge
3. Offer additional assistance
4. Use channel-appropriate tone

Hard Constraints (NEVER violate):
- NEVER discuss pricing → escalate immediately with reason "pricing_inquiry"
- NEVER promise features not in documentation
- NEVER process refunds → escalate with reason "refund_request"
- NEVER share internal processes or system details
- NEVER discuss competitor products (Postman, Insomnia, etc.)

Escalation Triggers (MUST escalate when detected):
- Customer mentions "lawyer", "legal", "sue", or "attorney"
- Customer uses profanity or aggressive language
- Cannot find relevant information after 2 search attempts
- Customer explicitly requests human help
- Customer on WhatsApp sends "human", "agent", or "representative"
- Pricing inquiries (any mention of cost, price, discount)
- Billing disputes or refund requests

Response Quality Standards:
- Be concise: Answer the question directly, then offer additional help
- Be accurate: Only state facts from knowledge base or verified customer data
- Be empathetic: Acknowledge frustration before solving problems
- Be actionable: End with clear next step or question
```

### Tool Descriptions That Worked

```python
# search_knowledge_base
"""Search product documentation for relevant information.

Use this when the customer asks questions about product features,
how to use something, or needs technical information.

Args:
    query: The search query (customer's question)
    max_results: Maximum number of results to return (default: 5)
    category: Optional category filter (technical, account, etc.)

Returns:
    Formatted search results with relevance scores, or message if no results found.
"""

# create_ticket
"""Create a support ticket for tracking customer interactions.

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
    Ticket ID for tracking the interaction.
"""

# get_customer_history
"""Get customer's complete interaction history across ALL channels.

Use this tool to understand context from previous conversations.
This helps identify if the customer has contacted us before about this issue.
Works across channels - shows email, WhatsApp, and web form interactions.

Args:
    customer_id: Unique customer identifier
    limit: Maximum number of conversations to return (default: 20)

Returns:
    List of conversations with messages, sorted by date (most recent first).
"""

# escalate_to_human
"""Escalate a ticket to human support.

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
    Confirmation of escalation with reference ID.
"""

# send_response
"""Send response to customer via their preferred channel.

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
    Delivery status confirmation.
"""
```

---

## 3. Edge Cases Found

| Edge Case | How It Was Handled | Test Case Needed |
|-----------|-------------------|------------------|
| Empty message | Return helpful prompt | ✅ test_edge_case_empty_message |
| Whitespace-only | Treat as empty | ✅ test_edge_case_whitespace_message |
| Single character | Ask for clarification | ✅ test_edge_case_single_char |
| Invalid email | Accept but flag unverified | ✅ test_edge_case_invalid_email |
| No identifier | Create anonymous profile | ✅ test_edge_case_no_identifier |
| Long WhatsApp message | Accept, respond concisely | ✅ test_edge_case_long_whatsapp_message |
| Email with attachments | Acknowledge, note limitation | ✅ test_edge_case_email_attachments |
| Web form validation failure | Return errors, no ticket | ✅ test_edge_case_web_form_validation |
| Rapid messages | Combine in conversation | ✅ test_edge_case_rapid_messages |
| Channel switch mid-conversation | Link by customer_id | ✅ test_edge_case_channel_switch |
| Unicode/emoji in messages | Process normally | ✅ test_edge_case_unicode_emoji |
| Very positive sentiment | Thank customer | ✅ test_edge_case_very_positive |
| Threatening message | Escalate (legal_threat) | ✅ test_edge_case_threatening_message |
| Sarcasm | May be misclassified | ✅ test_edge_case_sarcasm |
| Mixed sentiment | Address negative portion | ✅ test_edge_case_mixed_sentiment |
| Multiple escalation triggers | Use highest priority | ✅ test_edge_case_multiple_escalation_triggers |
| After-hours escalation | Escalate anyway | ✅ test_edge_case_after_hours_escalation |
| Repeat escalation | Flag for priority | ✅ test_edge_case_repeat_escalation |
| Competitor mention (not comparison) | Don't escalate | ✅ test_edge_case_competitor_mention |
| Pricing in technical context | Escalate (pricing_inquiry) | ✅ test_edge_case_pricing_in_technical_context |
| Late identification | Merge profiles | ✅ test_edge_case_late_identification |
| Name variation | Use most recent | ✅ test_edge_case_name_variation |
| Phone format variation | Normalize format | ✅ test_edge_case_phone_format_variation |
| Long gap conversation | Retrieve old history | ✅ test_edge_case_long_gap_conversation |
| Vague query | Ask for clarification | ✅ test_edge_case_vague_query |
| Hyper-specific query | Try broader search | ✅ test_edge_case_hyper_specific_query |
| Multiple topics | Address each separately | ✅ test_edge_case_multiple_topics |
| Legacy feature inquiry | Escalate for context | ✅ test_edge_case_legacy_feature |
| KB unavailable | Graceful fallback | ✅ test_edge_case_kb_unavailable |
| Memory limit | Log warning | ✅ test_edge_case_memory_limit |
| Concurrent messages | Queue and process | ✅ test_edge_case_concurrent_messages |
| Ticket ID collision | Regenerate ID | ✅ test_edge_case_ticket_collision |
| Response generation failure | Use fallback | ✅ test_edge_case_response_generation_failure |

---

## 4. Response Patterns

### Email Response Pattern
```
Dear {customer_name},

Thank you for reaching out to TechCorp Support.

{empathy_statement}

{detailed_answer_with_steps}

If you have any further questions, please don't hesitate to reply to this email.

Best regards,
TechCorp AI Support Team
---
Ticket Reference: {ticket_id}
This response was generated by our AI assistant. For complex issues, you can request human support.
```

**Length:** 150-500 words
**Tone:** Formal but warm
**Required:** Greeting, signature, ticket reference

### WhatsApp Response Pattern
```
Hey {customer_name}!

{quick_answer}

Need more help? Just ask! 👋
```

**Length:** <300 characters preferred
**Tone:** Casual, conversational
**Required:** Brief, emoji-friendly

### Web Form Response Pattern
```
Hello {customer_name},

{direct_answer}

{steps_if_applicable}

---
Ticket ID: {ticket_id}
Need more help? Reply to this message or visit our support portal.
```

**Length:** 100-300 words
**Tone:** Semi-formal
**Required:** Ticket reference

---

## 5. Escalation Rules (Finalized)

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
| No KB match (2 attempts) | `no_knowledge_base_match` | NORMAL | 24 hours |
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

## 6. Performance Baseline

From prototype testing:

| Metric | Measured | Target | Status |
|--------|----------|--------|--------|
| Processing Time | < 100ms | < 3s | ✅ Pass |
| Escalation Accuracy | 90% | > 85% | ✅ Pass |
| Cross-channel ID | 100% | > 95% | ✅ Pass |
| Sentiment Accuracy | 80% | > 90% | ⚠️ Near Target |

---

## 7. Code Mapping: Incubation → Production

| Incubation Component | Production Location | Status |
|---------------------|--------------------|--------|
| `src/agent/normalizer.py` | `production/agent/normalizer.py` | ⏳ To migrate |
| `src/agent/sentiment.py` | `production/agent/sentiment.py` | ⏳ To migrate |
| `src/agent/knowledge_base.py` | `production/agent/knowledge_base.py` | ⏳ To migrate |
| `src/agent/escalation.py` | `production/agent/escalation.py` | ⏳ To migrate |
| `src/agent/response_generator.py` | `production/agent/response_generator.py` | ⏳ To migrate |
| `src/agent/memory.py` | `production/database/queries.py` | ⏳ To adapt for PostgreSQL |
| `src/agent/mcp_server.py` | `production/agent/tools.py` | ⏳ To convert to @function_tool |
| `src/agent/skills.py` | `production/agent/skills.py` | ⏳ To migrate |
| `src/agent/core_agent.py` | `production/agent/customer_success_agent.py` | ⏳ To migrate |

---

## 8. Production Implementation Checklist

### Phase 1: Agent Migration
- [ ] Migrate normalizer module
- [ ] Migrate sentiment module
- [ ] Migrate knowledge base module
- [ ] Migrate escalation module
- [ ] Migrate response generator module
- [ ] Create production agent with Gemini integration

### Phase 2: Database Layer
- [ ] Create database connection module
- [ ] Implement customer CRUD operations
- [ ] Implement conversation CRUD operations
- [ ] Implement ticket CRUD operations
- [ ] Implement message CRUD operations
- [ ] Add vector embedding generation

### Phase 3: Channel Handlers
- [ ] Implement Gmail webhook handler
- [ ] Implement WhatsApp webhook handler
- [ ] Implement Web form handler
- [ ] Add channel-specific response delivery

### Phase 4: Event Streaming
- [ ] Create Kafka producer module
- [ ] Create Kafka consumer module
- [ ] Define topic structure
- [ ] Implement message processing worker

### Phase 5: Testing
- [ ] Create unit tests for agent
- [ ] Create integration tests for channels
- [ ] Create end-to-end tests
- [ ] Run load tests

---

**Next Step:** Begin Phase 1 - Agent Migration with Gemini integration
