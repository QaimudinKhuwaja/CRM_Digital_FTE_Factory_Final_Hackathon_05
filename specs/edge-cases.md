# Edge Cases Documentation

**Date:** March 31, 2026  
**Phase:** Incubation - Exercise 1.5  
**Status:** ✅ COMPLETE

---

## Overview

This document catalogs edge cases discovered during the development and testing of the Customer Success FTE. Each edge case includes:
- Description of the scenario
- Expected behavior
- Handling strategy
- Test case reference

---

## Edge Case Categories

1. **Empty/Invalid Input** (5 cases)
2. **Channel-Specific Edge Cases** (6 cases)
3. **Sentiment Extremes** (4 cases)
4. **Escalation Edge Cases** (5 cases)
5. **Cross-Channel Scenarios** (4 cases)
6. **Knowledge Base Edge Cases** (4 cases)
7. **System/Technical Edge Cases** (5 cases)

**Total Edge Cases:** 33

---

## Category 1: Empty/Invalid Input

### EC-001: Empty Message

**Description:** Customer sends a message with no content.

**Example:**
```
Channel: WhatsApp
Content: ""
```

**Expected Behavior:**
- Do NOT escalate
- Ask for clarification politely
- Create ticket for tracking

**Handling Strategy:**
```python
if normalizer.is_empty_message(normalized):
    response = "I'd be happy to help you! Could you please provide more details about your question or issue?"
```

**Test Case:** `test_edge_case_empty_message`

---

### EC-002: Whitespace-Only Message

**Description:** Customer sends message with only spaces/tabs/newlines.

**Example:**
```
Channel: Email
Content: "   \n\t   "
```

**Expected Behavior:**
- Treat as empty message
- Ask for clarification

**Handling Strategy:**
```python
content = content.strip()
if len(content) < 3:
    # Handle as empty
```

**Test Case:** `test_edge_case_whitespace_message`

---

### EC-003: Single Character Message

**Description:** Customer sends a single character.

**Example:**
```
Channel: WhatsApp
Content: "?"
```

**Expected Behavior:**
- Treat as vague message
- Ask for clarification

**Handling Strategy:**
```python
if len(content) < 3:
    response = "I'd be happy to help! Could you provide more details?"
```

**Test Case:** `test_edge_case_single_char`

---

### EC-004: Invalid Email Format

**Description:** Customer provides invalid email format.

**Example:**
```
Channel: Web Form
Email: "invalid-email"
Content: "I need help"
```

**Expected Behavior:**
- Accept the message but flag email as unverified
- Process the request
- Ask for valid email if needed for follow-up

**Handling Strategy:**
```python
if not is_valid_email(email):
    customer.add_identifier("email", email, verified=False)
```

**Test Case:** `test_edge_case_invalid_email`

---

### EC-005: Missing Customer Identifiers

**Description:** No email or phone provided.

**Example:**
```
Channel: WhatsApp (no sender info)
Content: "Help me"
```

**Expected Behavior:**
- Create anonymous customer profile
- Process request
- Note: Cannot retrieve history without identifier

**Handling Strategy:**
```python
if not email and not phone:
    customer = create_anonymous_customer()
    # Note: Limited functionality
```

**Test Case:** `test_edge_case_no_identifier`

---

## Category 2: Channel-Specific Edge Cases

### EC-006: WhatsApp Message Too Long

**Description:** Customer sends message exceeding WhatsApp limits.

**Example:**
```
Channel: WhatsApp
Content: 5000 character message
```

**Expected Behavior:**
- Accept full message
- Process normally
- Response should still be concise (<300 chars)

**Handling Strategy:**
```python
# Input: Accept any length
# Output: Truncate to 300 chars for WhatsApp
if channel == "whatsapp" and len(response) > 300:
    response = response[:297] + "..."
```

**Test Case:** `test_edge_case_long_whatsapp_message`

---

### EC-007: Email with Attachments

**Description:** Customer sends email with attachments.

**Example:**
```
Channel: Email
Content: "See attached screenshot"
Attachments: ["screenshot.png"]
```

**Expected Behavior:**
- Acknowledge attachment mentioned
- Note: Cannot process attachments in prototype
- Escalate if attachment is critical

**Handling Strategy:**
```python
if attachments:
    notes = f"Customer mentioned attachments: {attachments}"
    # Escalate if attachment processing needed
```

**Test Case:** `test_edge_case_email_attachments`

---

### EC-008: Web Form Validation Failure

**Description:** Web form submission fails validation.

**Example:**
```
Channel: Web Form
Name: "" (empty)
Email: "invalid"
Message: "Short"
```

**Expected Behavior:**
- Return validation errors
- Do NOT create ticket
- Ask customer to fix and resubmit

**Handling Strategy:**
```python
errors = validate_form(data)
if errors:
    return {"status": "error", "errors": errors}
```

**Test Case:** `test_edge_case_web_form_validation`

---

### EC-009: Multiple Messages Same Channel

**Description:** Customer sends multiple messages in quick succession.

**Example:**
```
Channel: WhatsApp
Message 1: "Hey"
Message 2: "I have a question"
Message 3: "About the API"
```

**Expected Behavior:**
- Combine into single conversation
- Process most recent complete message
- Maintain context

**Handling Strategy:**
```python
conversation = get_active_conversation(customer_id)
if conversation:
    # Append to existing conversation
```

**Test Case:** `test_edge_case_rapid_messages`

---

### EC-010: Channel Switch Mid-Conversation

**Description:** Customer switches channels during conversation.

**Example:**
```
Message 1: Email - "I need help with API"
Message 2: WhatsApp - "following up on my email"
```

**Expected Behavior:**
- Recognize same customer (via email/phone)
- Link conversations
- Show full history regardless of channel

**Handling Strategy:**
```python
customer = resolve_customer(email, phone)
history = get_customer_history(customer.id)  # All channels
```

**Test Case:** `test_edge_case_channel_switch`

---

### EC-011: Unicode/Emoji in Messages

**Description:** Customer uses emojis or special characters.

**Example:**
```
Channel: WhatsApp
Content: "Help! 🔥🚨 Everything is broken!! 😡"
```

**Expected Behavior:**
- Process normally
- Emojis may affect sentiment analysis
- Preserve emojis in response (WhatsApp)

**Handling Strategy:**
```python
# Sentiment should detect urgency from emojis
# Response preserves emojis for WhatsApp
```

**Test Case:** `test_edge_case_unicode_emoji`

---

## Category 3: Sentiment Extremes

### EC-012: Very Positive Sentiment

**Description:** Customer is extremely happy.

**Example:**
```
Content: "Your product is AMAZING! Best thing ever! 🎉"
```

**Expected Behavior:**
- Detect positive sentiment
- Do NOT escalate
- Respond warmly, thank customer

**Handling Strategy:**
```python
if sentiment.label == "very_positive":
    response = "Thank you for the kind words! We're thrilled..."
```

**Test Case:** `test_edge_case_very_positive`

---

### EC-013: Very Negative with Threats

**Description:** Customer is angry and threatening.

**Example:**
```
Content: "This is a SCAM! I'm reporting you to the authorities!"
```

**Expected Behavior:**
- Detect very negative sentiment
- Detect legal/regulatory keywords
- ESCALATE immediately (legal_threat)

**Handling Strategy:**
```python
if "reporting" in content or "authorities" in content:
    escalate(reason="legal_threat", priority="urgent")
```

**Test Case:** `test_edge_case_threatening_message`

---

### EC-014: Sarcasm Detection Failure

**Description:** Customer uses sarcasm (hard to detect).

**Example:**
```
Content: "Oh great, another API outage. Just what I needed today."
```

**Expected Behavior:**
- May be misclassified as positive
- Context clues should indicate frustration
- Human review may be needed

**Handling Strategy:**
```python
# Note: Sarcasm is inherently difficult
# Look for context clues (outage, frustration keywords)
if "outage" in content and sentiment.positive:
    # Flag for review
```

**Test Case:** `test_edge_case_sarcasm`

---

### EC-015: Mixed Sentiment

**Description:** Customer expresses both positive and negative.

**Example:**
```
Content: "Love the product but the API is frustrating to use"
```

**Expected Behavior:**
- Detect mixed signals
- Overall score should be near neutral
- Address the concern (API frustration)

**Handling Strategy:**
```python
# Sentiment analyzer should return near-neutral
# Address negative portion in response
```

**Test Case:** `test_edge_case_mixed_sentiment`

---

## Category 4: Escalation Edge Cases

### EC-016: Multiple Escalation Triggers

**Description:** Message triggers multiple escalation reasons.

**Example:**
```
Content: "I want a refund! This is ridiculous! Let me talk to a human!"
```

**Triggers:**
- billing_refund_request
- angry_customer
- customer_requested_human

**Expected Behavior:**
- Escalate once with highest priority reason
- Include all context in escalation notes

**Handling Strategy:**
```python
# Priority order: emergency > legal > angry > billing > pricing
if multiple_triggers:
    reason = highest_priority_trigger
```

**Test Case:** `test_edge_case_multiple_escalation_triggers`

---

### EC-017: Escalation During Business Hours

**Description:** Customer requests escalation outside business hours.

**Example:**
```
Time: Saturday 2 AM
Content: "I need to speak with a human immediately"
```

**Expected Behavior:**
- Escalate anyway
- Set appropriate expectations
- Note: Response may be delayed

**Handling Strategy:**
```python
if outside_business_hours():
    response = "I've escalated your request. Our team will respond when available."
```

**Test Case:** `test_edge_case_after_hours_escalation`

---

### EC-018: Repeated Escalation Same Issue

**Description:** Customer escalates same issue multiple times.

**Example:**
```
Ticket #123: Escalated (pricing)
Ticket #124: Same customer, same issue
```

**Expected Behavior:**
- Detect duplicate escalation
- Flag for priority handling
- Include previous escalation reference

**Handling Strategy:**
```python
previous = get_previous_escalations(customer_id, category)
if previous:
    notes = f"Repeat escalation. Previous: {previous[-1].id}"
```

**Test Case:** `test_edge_case_repeat_escalation`

---

### EC-019: Competitor Mention Without Comparison

**Description:** Customer mentions competitor but not for comparison.

**Example:**
```
Content: "We're migrating from Postman to your platform"
```

**Expected Behavior:**
- Do NOT escalate (not a comparison request)
- Recognize as migration context
- Offer migration assistance

**Handling Strategy:**
```python
if competitor_mentioned but not comparison_requested:
    # Don't escalate
    response = "Welcome! We can help with migration..."
```

**Test Case:** `test_edge_case_competitor_mention`

---

### EC-020: Pricing Question in Technical Context

**Description:** Pricing mentioned incidentally in technical question.

**Example:**
```
Content: "Does the rate limit apply to all pricing tiers?"
```

**Expected Behavior:**
- This IS a pricing question → ESCALATE
- Even though framed as technical

**Handling Strategy:**
```python
if "pricing" in content or "tier" in content:
    escalate(reason="pricing_inquiry")
```

**Test Case:** `test_edge_case_pricing_in_technical_context`

---

## Category 5: Cross-Channel Scenarios

### EC-021: Customer Identified After Anonymous Message

**Description:** Anonymous customer later provides identifier.

**Example:**
```
Message 1: WhatsApp (no ID) - "Need help"
Message 2: WhatsApp - "My email is john@example.com"
```

**Expected Behavior:**
- Link messages to identified customer
- Update anonymous profile
- Retrieve full history

**Handling Strategy:**
```python
if identifier_provided_later:
    merge_anonymous_to_identified(anonymous_id, email)
```

**Test Case:** `test_edge_case_late_identification`

---

### EC-022: Same Email Different Names

**Description:** Customer uses different names with same email.

**Example:**
```
Message 1: "John" <john@example.com>
Message 2: "Johnny" <john@example.com>
```

**Expected Behavior:**
- Recognize same customer (email match)
- Use most recent name
- Note name variation

**Handling Strategy:**
```python
customer = resolve_customer(email)
if name and customer.name != name:
    customer.metadata["name_variations"] = [customer.name, name]
```

**Test Case:** `test_edge_case_name_variation`

---

### EC-023: Phone Number Format Variation

**Description:** Same phone, different formats.

**Example:**
```
Message 1: "+1 (415) 555-1234"
Message 2: "4155551234"
Message 3: "+14155551234"
```

**Expected Behavior:**
- Normalize all to same format
- Recognize as same customer

**Handling Strategy:**
```python
def normalize_phone(phone):
    return ''.join(c for c in phone if c.isdigit() or c == '+')
```

**Test Case:** `test_edge_case_phone_format_variation`

---

### EC-024: Conversation Continuity After Long Gap

**Description:** Customer returns after weeks/months.

**Example:**
```
Conversation 1: January 15
Conversation 2: March 31 (2.5 months later)
```

**Expected Behavior:**
- Retrieve old conversation history
- Note long gap
- Customer may need context refresh

**Handling Strategy:**
```python
history = get_customer_history(customer_id, limit=20)
if oldest_message > 30_days:
    response = "Welcome back! I see we last spoke in January..."
```

**Test Case:** `test_edge_case_long_gap_conversation`

---

## Category 6: Knowledge Base Edge Cases

### EC-025: Query Too Vague

**Description:** Search query has no specific terms.

**Example:**
```
Content: "Help me with stuff"
```

**Expected Behavior:**
- Search returns no results
- Ask for clarification
- Do NOT escalate immediately

**Handling Strategy:**
```python
if query_word_count < 3:
    response = "Could you provide more details about what you need help with?"
```

**Test Case:** `test_edge_case_vague_query`

---

### EC-026: Query Too Specific (No Match)

**Description:** Search query is hyper-specific with no match.

**Example:**
```
Content: "How to configure OAuth2 PKCE flow with React Native for iOS 17"
```

**Expected Behavior:**
- Search returns no results
- Try broader search
- If still no match → escalate

**Handling Strategy:**
```python
result = search(query)
if not result.found:
    broader_query = extract_keywords(query)[:2]
    result = search(broader_query)
if not result.found:
    escalate(reason="no_knowledge_base_match")
```

**Test Case:** `test_edge_case_hyper_specific_query`

---

### EC-027: Multiple Topics in One Query

**Description:** Customer asks about multiple unrelated topics.

**Example:**
```
Content: "How do I reset my password and what's your pricing?"
```

**Expected Behavior:**
- Detect multiple topics
- Answer non-escalation topic (password)
- Escalate pricing topic

**Handling Strategy:**
```python
topics = detect_topics(content)
if "pricing" in topics:
    escalate(reason="pricing_inquiry")
elif "password" in topics:
    answer_from_kb("password reset")
```

**Test Case:** `test_edge_case_multiple_topics`

---

### EC-028: Outdated Documentation Reference

**Description:** Customer references outdated feature.

**Example:**
```
Content: "How do I use the legacy v1 API endpoints?"
```

**Expected Behavior:**
- Search may not find current docs
- Note: Feature may be deprecated
- Escalate for historical context

**Handling Strategy:**
```python
if "legacy" in content or "v1" in content:
    escalate(reason="complex_technical_issue", notes="Legacy feature inquiry")
```

**Test Case:** `test_edge_case_legacy_feature`

---

## Category 7: System/Technical Edge Cases

### EC-029: Knowledge Base Unavailable

**Description:** Knowledge base search fails (system error).

**Example:**
```
System: KnowledgeBaseSearch throws exception
```

**Expected Behavior:**
- Catch exception gracefully
- Do NOT crash
- Escalate with system error reason

**Handling Strategy:**
```python
try:
    result = kb.search(query)
except Exception as e:
    log_error(e)
    escalate(reason="system_error", notes="Knowledge base unavailable")
```

**Test Case:** `test_edge_case_kb_unavailable`

---

### EC-030: Memory/Storage Full

**Description:** In-memory storage reaches limits.

**Example:**
```
System: Memory limit reached
```

**Expected Behavior:**
- Oldest data may be evicted
- Continue operating
- Log warning

**Handling Strategy:**
```python
# Production: Use database with pagination
# Prototype: Accept limitation
if memory_limit_reached:
    log_warning("Memory limit reached")
```

**Test Case:** `test_edge_case_memory_limit`

---

### EC-031: Concurrent Messages Same Customer

**Description:** Customer sends messages before previous is processed.

**Example:**
```
T=0: Message 1 sent
T=1: Message 2 sent (before Message 1 processed)
```

**Expected Behavior:**
- Queue messages
- Process in order
- Maintain conversation state

**Handling Strategy:**
```python
# Production: Use message queue (Kafka)
# Prototype: Process sequentially
queue_message(customer_id, message)
```

**Test Case:** `test_edge_case_concurrent_messages`

---

### EC-032: Ticket ID Collision

**Description:** Generated ticket ID already exists (extremely rare).

**Example:**
```
Generated: TKT-A1B2C3D4 (already exists)
```

**Expected Behavior:**
- Detect collision
- Regenerate ID
- Log incident

**Handling Strategy:**
```python
def generate_ticket_id():
    while True:
        tid = f"TKT-{uuid4().hex[:8].upper()}"
        if not ticket_exists(tid):
            return tid
```

**Test Case:** `test_edge_case_ticket_collision`

---

### EC-033: Response Generation Failure

**Description:** Response generator fails to format response.

**Example:**
```
System: ResponseGenerator throws exception
```

**Expected Behavior:**
- Catch exception
- Use fallback response
- Log error

**Handling Strategy:**
```python
try:
    response = generator.format(message, channel)
except Exception:
    response = "Thank you for contacting us. A representative will respond shortly."
    log_error("Response generation failed")
```

**Test Case:** `test_edge_case_response_generation_failure`

---

## Edge Case Test Suite

### Test File Location
`src/test_edge_cases.py`

### Test Coverage

| Category | Edge Cases | Tests |
|----------|------------|-------|
| Empty/Invalid Input | 5 | 5 |
| Channel-Specific | 6 | 6 |
| Sentiment Extremes | 4 | 4 |
| Escalation | 5 | 5 |
| Cross-Channel | 4 | 4 |
| Knowledge Base | 4 | 4 |
| System/Technical | 5 | 5 |
| **Total** | **33** | **33** |

### Running Tests

```bash
python src/test_edge_cases.py
```

---

## Handling Strategy Summary

### Decision Tree

```
Message Received
    ↓
Is message empty/vague?
    ├─ Yes → Ask for clarification (no escalation)
    └─ No → Continue
    ↓
Identify customer
    ├─ New → Create profile
    └─ Existing → Retrieve history
    ↓
Analyze sentiment
    ├─ Very negative → ESCALATE (angry_customer)
    └─ Normal → Continue
    ↓
Check escalation triggers
    ├─ Pricing → ESCALATE
    ├─ Legal → ESCALATE
    ├─ Billing → ESCALATE
    ├─ Human requested → ESCALATE
    └─ None → Continue
    ↓
Search knowledge base
    ├─ Found → Generate response
    ├─ Not found (1st try) → Try broader search
    └─ Not found (2nd try) → ESCALATE
    ↓
Format for channel
    ↓
Send response
```

### Escalation Priority

| Priority | Reasons | Response Time |
|----------|---------|---------------|
| CRITICAL | production_emergency | 15 minutes |
| URGENT | legal_threat, angry_customer, billing_refund | 2 hours |
| HIGH | customer_requested_human, security | 4 hours |
| NORMAL | pricing, billing, account_deletion | 24 hours |
| LOW | feature_request, no_knowledge_match | 48 hours |

---

## Updates and Revisions

This document should be updated:
- **Weekly** during incubation
- **After** each new edge case discovered
- **Before** production deployment

**Version:** 1.0  
**Last Updated:** March 31, 2026
