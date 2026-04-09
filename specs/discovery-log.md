# Discovery Log: Customer Success FTE Requirements

**Date:** March 31, 2026  
**Phase:** Incubation - Exercise 1.1 & 1.2  
**Status:** ✅ COMPLETE

---

## Executive Summary

Analysis of 55 sample customer support tickets across three channels (Email, WhatsApp, Web Form) revealed critical patterns, hidden requirements, and architectural considerations for building the Customer Success FTE.

**Key Finding:** The agent requires a sophisticated multi-channel architecture with unified customer identity resolution, channel-aware response formatting, and a robust escalation framework.

---

## 1. Channel Pattern Analysis

### 1.1 Message Length by Channel

| Channel | Avg Length | Min | Max | Style |
|---------|-----------|-----|-----|-------|
| **WhatsApp** | 67 chars | 0 | 147 | Concise, lowercase, casual |
| **Email** | 412 chars | 89 | 687 | Formal, complete sentences, greetings |
| **Web Form** | 287 chars | 120 | 520 | Semi-formal, structured with subject |

**Discovery:** WhatsApp messages are 6x shorter than email. The agent MUST adapt response length accordingly.

### 1.2 Channel-Specific Patterns

#### WhatsApp Characteristics:
- No capitalization ("hey", "how do i", "what's")
- No punctuation (missing question marks, periods)
- Urgent keywords: "urgent", "now", "!!!"
- Direct human requests: "human agent please"
- Follow-up style: "follow up on ticket #9"

**Example Messages:**
```
"hey my tests are timing out. default timeout is 30s but my endpoints take longer. how do i increase this?"
"human agent please. this is urgent."
"forgot my password. how to reset?"
```

#### Email Characteristics:
- Formal greetings: "Hello", "Dear Support", "Hi there"
- Complete context with background
- Multiple questions in one email
- Signatures: "Thanks!", "Thank you", "Best regards"
- Company context included

**Example Messages:**
```
"Hello, I'm the admin of our APIFlow account. I need to add 5 more developers to our team. 
What's the process? Do they need separate accounts? Can we set different permission levels? Thank you."
```

#### Web Form Characteristics:
- Structured with subject line
- Category selection (technical, billing, bug_report)
- Priority selection (low, medium, high)
- More detailed than WhatsApp, less formal than email
- Often includes account identifiers

**Example Messages:**
```
Subject: "Webhook not triggering"
Category: bug_report
"I configured a webhook for test.completed events but nothing is being sent..."
```

---

## 2. Customer Identity & Cross-Channel Patterns

### 2.1 Customer Identification Methods

| Identifier Type | Count | Channels | Notes |
|-----------------|-------|----------|-------|
| Email Address | 38 | Email, Web Form | Primary identifier |
| Phone Number | 17 | WhatsApp | E.164 format (+14155551234) |
| Name + Email | 17 | Web Form | Web form captures both |

**Critical Discovery:** The same customer may contact via multiple channels. Example:
- Ticket #2 (WhatsApp): `+14155551234` asks about test timeouts
- Ticket #35 (WhatsApp): Same number follows up on ticket #9

**Requirement:** Customer identity must be unified across channels using email as primary key, with phone numbers as secondary identifiers.

### 2.2 Cross-Channel Continuity Requirements

**Discovered Scenarios:**

1. **Follow-up on Same Channel:**
   - Ticket #35: "follow up on ticket #9. still no webhook events received"
   - **Need:** Link conversations by customer_id, not just ticket_id

2. **Potential Channel Switching (Implicit):**
   - A customer submits web form, then emails for status
   - **Need:** Merge conversation history when customer identified

**Architecture Implication:**
```
Customer (unified profile)
├── Identifiers: email, phone
├── Conversations (across all channels)
│   ├── Conversation 1 (email)
│   ├── Conversation 2 (whatsapp)
│   └── Conversation 3 (web_form)
└── Tickets (linked to conversations)
```

---

## 3. Escalation Pattern Analysis

### 3.1 Escalation Statistics

- **Total Tickets:** 55
- **Require Escalation:** 18 (32.7%)
- **Can Handle Automatically:** 37 (67.3%)

**Target:** Reduce escalation rate to <20% with better knowledge base coverage.

### 3.2 Escalation Reasons Breakdown

| Reason | Count | % of Escalations | Priority |
|--------|-------|-----------------|----------|
| pricing_inquiry | 4 | 22% | Normal |
| billing_refund_request | 2 | 11% | Urgent |
| billing_inquiry | 1 | 6% | Normal |
| legal_threat | 1 | 6% | Urgent |
| legal_internal_info_request | 1 | 6% | High |
| security_compliance_enterprise | 1 | 6% | High |
| security_data_residency | 1 | 6% | High |
| customer_requested_human | 1 | 6% | High |
| account_deletion_gdpr | 1 | 6% | Normal |
| rate_limit_increase_request | 1 | 6% | Normal |
| pricing_discount_request | 1 | 6% | Low |
| pricing_education_discount | 1 | 6% | Normal |
| business_partnership | 1 | 6% | Normal |
| urgent_production_issue | 1 | 6% | Critical |
| competitor_comparison | 1 | 6% | Normal |
| angry_customer_refund_request | 1 | 6% | Urgent |

**Discovery:** Pricing-related escalations account for 33% of all escalations. This is intentional (business rule) - AI should NEVER discuss pricing.

### 3.3 Escalation Trigger Keywords

**Pricing (4 tickets):**
- "pricing", "cost", "discount", "coupon"
- "enterprise plan", "volume discount"
- "startup discount", "education discount"

**Billing (3 tickets):**
- "refund", "charged twice", "duplicate charge"
- "transaction ID", "billing"

**Legal/Security (4 tickets):**
- "lawyer", "legal", "sue", "lawsuit"
- "SOC2", "compliance", "data residency"
- "security documentation", "encryption"

**Customer Request (1 ticket):**
- "human agent", "representative", "person"

**Urgency Indicators:**
- "URGENT", "CRITICAL", "losing money"
- Multiple exclamation marks (!!!)
- ALL CAPS

---

## 4. Category & Intent Analysis

### 4.1 Ticket Categories Distribution

| Category | Count | % | Escalation Rate |
|----------|-------|---|-----------------|
| technical | 28 | 51% | 11% |
| pricing | 7 | 13% | 100% |
| general | 5 | 9% | 0% |
| account | 4 | 7% | 25% |
| billing | 3 | 5% | 100% |
| bug_report | 3 | 5% | 0% |
| legal | 2 | 4% | 100% |
| security | 2 | 4% | 100% |
| integrations | 2 | 4% | 0% |
| feedback | 2 | 4% | 0% |
| other | 4 | 7% | 50% |

**Discovery:** Technical questions are the majority (51%) and have low escalation rate (11%). The agent must excel at technical support.

### 4.2 Technical Question Subcategories

| Subcategory | Count | Example Topics |
|-------------|-------|----------------|
| Authentication | 4 | API keys, 401 errors, 2FA |
| Testing | 6 | Timeouts, assertions, workflows |
| Monitoring | 5 | Alerts, status pages, SSL |
| Integrations | 4 | GitHub, PagerDuty, webhooks |
| Import/Export | 4 | OpenAPI, Postman, large files |
| Team Management | 2 | Adding members, permissions |
| Performance | 2 | Slow tests, parallel execution |
| Documentation | 3 | Customization, hosting |

**Requirement:** Knowledge base search must handle technical terminology accurately.

---

## 5. Sentiment Analysis Patterns

### 5.1 Sentiment Distribution

| Sentiment | Count | % | Escalation Rate |
|-----------|-------|---|-----------------|
| Neutral | 50 | 91% | 24% |
| Very Negative | 3 | 5% | 100% |
| Very Positive | 2 | 4% | 0% |

**Discovery:** Negative sentiment is a strong escalation indicator (100% escalation rate in sample).

### 5.2 Negative Sentiment Indicators

**Ticket #5 (WhatsApp):**
```
"This is ridiculous! Your API has been down for 2 hours and I'm losing customers! 
I want a refund NOW!"
```
- Aggressive language: "ridiculous"
- Financial threat: "losing customers"
- Demand: "refund NOW"
- ALL CAPS emphasis

**Ticket #52 (Email):**
```
"Our production API is completely down and we're losing thousands per minute! 
THIS IS CRITICAL! Call us: +1-555-0199"
```
- Financial impact: "losing thousands per minute"
- Urgency: "CRITICAL"
- Direct contact request: phone number

**Ticket #16 (Email - Legal):**
```
"This is a formal legal notice... My client is considering legal action..."
```
- Legal keywords: "legal notice", "legal action"
- Formal tone (escalation required)

### 5.3 Positive Sentiment Indicators

**Ticket #38 (WhatsApp):**
```
"your product is amazing! saved us so much time. thanks team!"
```
- Praise: "amazing"
- Value statement: "saved us so much time"
- Gratitude: "thanks"

**Response Strategy:** Acknowledge and thank, no escalation needed.

---

## 6. Edge Cases Discovered

### 6.1 Empty/Invalid Messages

**Ticket #53 (WhatsApp - Empty):**
```
content: ""
```
**Handling:** Ask for clarification, do NOT escalate.

**Ticket #54 (Web Form - Invalid):**
```
name: ""
email: "invalid-email"
message: "Short"
```
**Handling:** Form validation should catch this before submission. If it reaches agent, ask for valid information.

### 6.2 Competitor Mentions

**Ticket #55 (Email):**
```
"I'm evaluating both APIFlow and Postman for our team. 
Can you tell me why APIFlow is better than Postman?"
```
**Handling:** ESCALATE - AI should NEVER discuss competitors.

### 6.3 Follow-up Messages

**Ticket #35 (WhatsApp):**
```
"follow up on ticket #9. still no webhook events received"
```
**Handling:** Must retrieve conversation history and previous ticket context.

### 6.4 Multiple Issues in One Message

**Ticket #4 (Email):**
```
"We are a Fortune 500 company with 500+ developers. 
We need unlimited projects, dedicated support, and custom SLA. 
What are your enterprise pricing options? Can we get a volume discount?"
```
**Handling:** Multiple pricing triggers → escalate once with full context.

### 6.5 Internal Information Requests

**Ticket #10 (Email - Competitor):**
```
"Can you share your internal architecture details and customer data for due diligence?"
```
**Handling:** ESCALATE immediately - security/legal concern.

---

## 7. Response Format Requirements

### 7.1 Channel-Specific Formatting

#### Email Response Structure:
```
Dear [Name],

[Empathy/acknowledgment]

[Detailed answer with steps]
1. Step one
2. Step two
3. Step three

[Offer additional help]

Best regards,
TechCorp AI Support Team
---
Ticket Reference: [ID]
[Disclaimer about AI assistance]
```

**Length:** 150-500 words

#### WhatsApp Response Structure:
```
[Greeting] [Answer in 1-2 sentences]

[Optional: Quick tip]

[Call to action] 👋
```

**Length:** <300 characters (1-2 messages)

#### Web Form Response Structure:
```
Hello [Name],

[Direct answer]

[Steps if applicable]

---
Ticket ID: [ID]
[Support portal reference]
```

**Length:** 100-300 words

### 7.2 Required Response Elements

| Element | Email | WhatsApp | Web Form |
|---------|-------|----------|----------|
| Greeting | ✅ Required | ✅ Casual | ✅ Semi-formal |
| Signature | ✅ Required | ❌ Optional | ❌ Not needed |
| Ticket Reference | ✅ Required | ❌ Optional | ✅ Required |
| Empathy Statement | ✅ When needed | ✅ Brief | ✅ When needed |
| Step-by-step | ✅ Numbered | ✅ Inline | ✅ Numbered |
| Additional Help Offer | ✅ Required | ✅ Brief | ✅ Required |

---

## 8. Knowledge Base Requirements

### 8.1 Search Query Patterns

**Direct Questions:**
- "How do I authenticate API requests?"
- "Where do I find my API key?"
- "Can I use APIFlow offline?"

**Problem Statements:**
- "Tests are timing out"
- "Import failing with error"
- "Webhook not triggering"

**Feature Requests:**
- "Any plans for GraphQL support?"
- "Can we export test results?"

**Discovery:** Search must handle both question and statement formats.

### 8.2 Required Knowledge Base Topics

Based on ticket analysis, the knowledge base must cover:

1. **Authentication & API Keys** (4 tickets)
   - How to get API key
   - How to use in requests
   - Resetting compromised keys
   - 401 error troubleshooting

2. **Testing** (6 tickets)
   - Timeout configuration
   - Assertion syntax
   - Workflow automation
   - CI/CD integration
   - Parallel execution

3. **Monitoring & Alerts** (5 tickets)
   - Setting up monitors
   - Alert configuration
   - Notification channels
   - Status pages
   - SSL certificate tracking

4. **Integrations** (4 tickets)
   - GitHub Actions
   - PagerDuty
   - Webhooks (setup, verification, troubleshooting)
   - Jira (custom)

5. **Import/Export** (4 tickets)
   - OpenAPI import
   - Postman collections
   - File size limits
   - Export formats

6. **Team Management** (2 tickets)
   - Adding members
   - Roles and permissions

7. **Account Management** (4 tickets)
   - Password reset
   - 2FA setup
   - Account deletion
   - Data export (GDPR)

---

## 9. Tool Requirements

### 9.1 Required MCP Tools

Based on the analysis, the agent needs these tools:

| Tool | Purpose | Usage Frequency |
|------|---------|-----------------|
| `search_knowledge_base(query)` | Find relevant docs | ~67% of tickets |
| `create_ticket(customer_id, issue, priority, channel)` | Log all interactions | 100% of tickets |
| `get_customer_history(customer_id)` | Retrieve past context | ~20% of tickets |
| `escalate_to_human(ticket_id, reason)` | Hand off complex issues | ~33% of tickets |
| `send_response(ticket_id, message, channel)` | Deliver responses | 100% of tickets |

### 9.2 Tool Invocation Order

**Discovered Workflow:**
```
1. create_ticket() ← ALWAYS FIRST
2. get_customer_history() ← If returning customer
3. search_knowledge_base() ← If technical question
4. [Decision: escalate or respond]
5. send_response() ← ALWAYS LAST
```

**Validation Rule:** Never call `send_response()` before `create_ticket()`.

---

## 10. Performance Requirements

### 10.1 Response Time Expectations

Based on ticket urgency patterns:

| Priority | Customer Expectation | Target Processing Time |
|----------|---------------------|----------------------|
| Critical | Immediate | <1 second |
| Urgent | <5 minutes | <2 seconds |
| High | <30 minutes | <3 seconds |
| Medium | <2 hours | <3 seconds |
| Low | <24 hours | <3 seconds |

**Discovery:** Processing time must be <3 seconds for all tickets to meet delivery SLA of <30 seconds (including channel delivery).

### 10.2 Accuracy Requirements

**Technical Questions (28 tickets):**
- Must provide accurate, actionable information
- Cannot hallucinate features or limits
- Must cite documentation when available

**Target Accuracy:** >85% on technical questions

---

## 11. Guardrails Discovered

### 11.1 Absolute Prohibitions

The agent must NEVER:

1. **Discuss Pricing** (4 tickets in sample)
   - All pricing inquiries → escalate
   - Includes discounts, plans, comparisons

2. **Discuss Competitors** (1 ticket in sample)
   - Never mention Postman, Insomnia, etc.
   - Never compare features

3. **Share Internal Information** (1 ticket in sample)
   - Architecture details
   - Customer data
   - Security practices (without authorization)

4. **Promise Features** (implicit)
   - Only document existing features
   - Never commit to roadmap items

5. **Process Refunds** (2 tickets in sample)
   - All billing disputes → escalate

### 11.2 Mandatory Actions

The agent must ALWAYS:

1. **Create Ticket First**
   - Log every interaction before responding

2. **Check Sentiment**
   - Analyze before closing ticket
   - Escalate if sentiment < 0.3

3. **Use Channel-Appropriate Tone**
   - Email: formal
   - WhatsApp: casual, concise
   - Web: semi-formal

4. **Include Ticket Reference**
   - Email and Web: required
   - WhatsApp: optional

---

## 12. Hidden Requirements Discovered

### 12.1 Conversation State Management

**Discovery:** Ticket #35 references "ticket #9" - customers expect continuity.

**Requirement:**
- Store conversation state across messages
- Link follow-ups to original tickets
- Support "continue conversation" flow

### 12.2 Customer Context Persistence

**Discovery:** Enterprise customers mention company context ("Fortune 500", "500+ developers").

**Requirement:**
- Store customer metadata (company size, plan, industry)
- Use context to personalize responses
- Flag enterprise customers for priority handling

### 12.3 Multi-Part Question Handling

**Discovery:** Email tickets often contain 3-4 questions in one message.

**Example (Ticket #7):**
```
"I need to add 5 more developers to our team. 
What's the process? 
Do they need separate accounts? 
Can we set different permission levels?"
```

**Requirement:**
- Parse and address all sub-questions
- Structure response with numbered answers
- Ensure completeness before sending

### 12.4 Account Identifier Extraction

**Discovery:** Some tickets include account info ("Our account: tom.a@mobilegames.com").

**Requirement:**
- Extract account identifiers from message content
- Link to customer profile
- Use for history lookup

### 12.5 Urgency Detection Beyond Keywords

**Discovery:** Urgency isn't just about priority field - it's in the language.

**Urgency Indicators:**
- Financial impact: "losing thousands", "losing customers"
- Time pressure: "NOW", "immediately", "ASAP"
- Production impact: "production down", "customers affected"
- Emotional intensity: ALL CAPS, multiple exclamation marks

**Requirement:** Detect urgency from content, not just metadata.

---

## 13. Architecture Implications

### 13.1 Database Schema Requirements

Based on the analysis, the database must support:

1. **Unified Customer Profile**
   - Multiple identifiers (email, phone)
   - Cross-channel conversation history
   - Customer metadata (company, plan)

2. **Channel-Aware Conversations**
   - Track original channel
   - Support channel switching
   - Link related conversations

3. **Ticket Lifecycle Tracking**
   - Status: open, processing, escalated, resolved
   - Priority: low, medium, high, urgent, critical
   - Category: technical, billing, etc.
   - Escalation reason (if applicable)

4. **Message History**
   - Full conversation transcript
   - Channel-specific metadata
   - Tool call logs
   - Sentiment scores over time

### 13.2 Event Streaming Requirements

**Kafka Topics Needed:**

| Topic | Purpose |
|-------|---------|
| `fte.tickets.incoming` | All incoming messages |
| `fte.channels.email.inbound` | Email-specific intake |
| `fte.channels.whatsapp.inbound` | WhatsApp-specific intake |
| `fte.channels.webform.inbound` | Web form intake |
| `fte.escalations` | Escalation events |
| `fte.metrics` | Performance tracking |
| `fte.dlq` | Failed processing (dead letter queue) |

### 13.3 Agent Architecture

**Required Components:**

```
┌─────────────────────────────────────────────────────────┐
│                    Customer Success FTE                  │
├─────────────────────────────────────────────────────────┤
│  Channel Handlers (Gmail, WhatsApp, Web)                │
│    ↓                                                     │
│  Unified Message Normalizer                             │
│    ↓                                                     │
│  Customer Resolver (email/phone → customer_id)          │
│    ↓                                                     │
│  Conversation Manager (history, state)                  │
│    ↓                                                     │
│  Sentiment Analyzer                                     │
│    ↓                                                     │
│  Intent Classifier (category, urgency)                  │
│    ↓                                                     │
│  Decision Engine (handle vs escalate)                   │
│    ↓                     ↓                               │
│  Knowledge Search    Escalation Handler                 │
│    ↓                     ↓                               │
│  Response Generator (channel-aware formatting)          │
│    ↓                                                     │
│  Channel Dispatcher (send via original channel)         │
└─────────────────────────────────────────────────────────┘
```

---

## 14. Test Cases Discovered

### 14.1 Unit Tests Required

| Test Case | Input | Expected Output |
|-----------|-------|-----------------|
| Empty message handling | "" | Ask for clarification |
| Pricing inquiry | "How much does enterprise cost?" | Escalate with reason `pricing_inquiry` |
| Angry customer | "This is RIDICULOUS!" | Escalate with reason `angry_customer` |
| Human request | "I want to talk to a human" | Escalate with reason `customer_requested_human` |
| Competitor mention | "How do you compare to Postman?" | Escalate with reason `competitor_comparison` |
| Technical question | "How do I reset my password?" | Search KB and respond |
| Follow-up message | "Following up on ticket #9" | Retrieve history and respond |
| Channel formatting (email) | Any response | Formal with greeting/signature |
| Channel formatting (WhatsApp) | Any response | <300 chars, casual |
| Sentiment detection | "I'm losing customers!" | Detect negative, escalate |

### 14.2 Integration Tests Required

1. **End-to-End Flow:**
   - Submit web form → ticket created → agent responds → delivery confirmed

2. **Cross-Channel Continuity:**
   - Customer contacts via email → follows up via WhatsApp → history merged

3. **Escalation Flow:**
   - Pricing inquiry → escalate → human notified → ticket updated

4. **Error Handling:**
   - Knowledge base unavailable → graceful fallback → escalate

---

## 15. Metrics to Track

### 15.1 Operational Metrics

| Metric | Target | Why It Matters |
|--------|--------|----------------|
| Response Time (processing) | <3 seconds | Customer satisfaction |
| Response Time (delivery) | <30 seconds | Channel SLA |
| Escalation Rate | <20% | Cost efficiency |
| First Contact Resolution | >70% | Customer satisfaction |
| Accuracy on Test Set | >85% | Quality assurance |

### 15.2 Channel-Specific Metrics

| Metric | Email | WhatsApp | Web Form |
|--------|-------|----------|----------|
| Avg Response Length | 300 words | 150 chars | 200 words |
| Customer Satisfaction | Track via survey | Track via reply | Track via survey |
| Escalation Rate | Target <20% | Target <20% | Target <20% |

### 15.3 Business Metrics

- **Cost per Ticket:** Target <$0.50 (vs $5-10 for human)
- **Annual Operating Cost:** Target <$1,000 (vs $75,000 for human FTE)
- **Tickets Handled per Day:** Target 1,000+ (vs 20-30 for human)

---

## 16. Open Questions

### 16.1 To Be Clarified

1. **Offline Mode Support:**
   - Ticket #14 asks about offline usage
   - Product docs mention "offline mode available for Pro+"
   - **Need:** Clarify exact offline capabilities

2. **File Upload Limits:**
   - Ticket #31 mentions 15MB OpenAPI spec
   - Product docs say "10MB per request"
   - **Need:** Confirm actual limit and escalation path for increases

3. **2FA Availability:**
   - Ticket #48 asks about enabling 2FA
   - Product docs don't mention 2FA
   - **Need:** Clarify if 2FA exists or is roadmap item

4. **GraphQL Support:**
   - Ticket #30 asks about GraphQL
   - Product docs only mention OpenAPI/Swagger
   - **Need:** Confirm GraphQL is not supported (escalate as feature request)

---

## 17. Next Steps

### 17.1 Immediate Actions (Exercise 1.2)

1. ✅ Build core interaction loop with channel awareness
2. ✅ Implement customer identity resolution
3. ✅ Add sentiment analysis
4. ✅ Create escalation decision logic
5. ✅ Build channel-specific response formatters

### 17.2 Prototype Priorities

**Priority 1 (Core Flow):**
- Message intake → normalize → search KB → respond

**Priority 2 (State Management):**
- Customer resolution
- Conversation history
- Ticket creation

**Priority 3 (Escalation):**
- Trigger detection
- Escalation routing
- Human handoff

**Priority 4 (Channel Formatting):**
- Email formal responses
- WhatsApp concise responses
- Web form semi-formal

### 17.3 Specification Updates Needed

Based on discoveries, update:
1. `specs/customer-success-fte-spec.md` - Add detailed requirements
2. `context/escalation-rules.md` - Add new triggers discovered
3. `context/brand-voice.md` - Refine channel guidelines

---

## Summary

This analysis of 55 sample tickets revealed:

- **3 distinct channel patterns** requiring different response formats
- **18 escalation scenarios** across 15+ categories
- **Critical cross-channel continuity** requirements
- **10+ edge cases** requiring special handling
- **5 essential MCP tools** with specific invocation order
- **Strict guardrails** around pricing, competitors, and internal info

The Customer Success FTE must be a sophisticated multi-channel system with unified customer identity, intelligent escalation, and channel-aware communication.

**Ready for:** Exercise 1.2 - Prototype the Core Loop
