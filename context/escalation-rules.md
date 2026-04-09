# Escalation Rules for Customer Success FTE

## Overview

This document defines when the AI agent should escalate customer issues to human support. The goal is to balance automation efficiency with customer satisfaction.

**Target Escalation Rate:** < 20% of all interactions

---

## Mandatory Escalation Triggers

These situations **MUST** result in immediate escalation. The AI should not attempt to handle these.

### 1. Pricing and Sales Inquiries

**Trigger Keywords/Phrases:**
- "pricing", "cost", "price", "how much"
- "enterprise plan", "custom pricing"
- "discount", "coupon", "promo code"
- "volume discount", "bulk pricing"
- "startup discount", "education discount"
- "compare plans", "plan differences"
- "refund", "money back", "chargeback"

**Escalation Reason:** `pricing_inquiry`

**Example Messages:**
- "How much does the enterprise plan cost?"
- "Do you offer startup discounts?"
- "What's the difference between Pro and Enterprise?"
- "I was charged twice, I want a refund!"

**AI Response Template:**
> "I understand you have questions about pricing/plans. Let me connect you with our sales team who can provide detailed information tailored to your needs. A representative will contact you shortly."

---

### 2. Legal and Compliance Requests

**Trigger Keywords/Phrases:**
- "lawyer", "attorney", "legal"
- "sue", "lawsuit", "legal action"
- "compliance", "SOC2", "GDPR"
- "data residency", "data sovereignty"
- "terms of service", "contract"
- "subpoena", "court order"

**Escalation Reason:** `legal_inquiry`

**Example Messages:**
- "I'm going to sue your company!"
- "Contact your legal department"
- "We need SOC2 compliance documentation"
- "Where is our data stored? Which country?"

**AI Response Template:**
> "I understand this is a serious matter. I'm escalating this to our legal/compliance team who can properly address your concerns. They will respond within 24 hours."

---

### 3. Security and Enterprise Requirements

**Trigger Keywords/Phrases:**
- "security documentation", "security practices"
- "encryption", "data encryption"
- "enterprise purchase", "enterprise sale"
- "dedicated support", "SLA"
- "custom integration", "custom development"

**Escalation Reason:** `security_enterprise_inquiry`

**Example Messages:**
- "Can you provide your security documentation?"
- "We need dedicated support for our account"
- "Do you offer custom SLAs?"
- "Can you build a custom integration for us?"

**AI Response Template:**
> "Thank you for your interest in our enterprise offerings. I'm connecting you with our enterprise team who can discuss security details and custom arrangements. They'll reach out within 1 business day."

---

### 4. Angry/Upset Customers

**Sentiment Threshold:** Sentiment score < 0.3

**Trigger Indicators:**
- ALL CAPS with exclamation marks
- Profanity or aggressive language
- Threats to leave/cancel
- Multiple exclamation marks (!!!)
- Words: "ridiculous", "unacceptable", "terrible", "worst"

**Escalation Reason:** `angry_customer`

**Example Messages:**
- "This is RIDICULOUS! Your product is BROKEN!"
- "I'm canceling my subscription RIGHT NOW!"
- "Worst service ever! You're all incompetent!"

**AI Response Template:**
> "I sincerely apologize for the frustration you're experiencing. This is not the level of service we strive for. I'm escalating this to our customer success team who will personally assist you. You'll hear from us within 2 hours."

---

### 5. Explicit Human Agent Requests

**Trigger Keywords/Phrases:**
- "human", "person", "representative"
- "real agent", "live support"
- "talk to someone", "speak with"
- "this bot is useless", "AI is not helping"

**Channel-Specific (WhatsApp):**
- "human"
- "agent"
- "representative"
- "person"

**Escalation Reason:** `customer_requested_human`

**Example Messages:**
- "I want to talk to a human"
- "Get me a real person"
- "This AI is not helpful, give me an agent"

**AI Response Template:**
> "I understand you'd like to speak with a human agent. I'm transferring you to our support team. Expected wait time is under 30 minutes during business hours."

---

### 6. Billing Disputes and Refunds

**Trigger Keywords/Phrases:**
- "duplicate charge", "charged twice"
- "wrong charge", "unauthorized charge"
- "refund", "money back"
- "cancel subscription", "stop billing"
- "transaction ID", "chargeback"

**Escalation Reason:** `billing_dispute`

**Example Messages:**
- "I see two charges on my card!"
- "Refund my last payment"
- "Cancel my subscription and refund"

**AI Response Template:**
> "I understand your billing concern. Our billing team will review your account and respond within 24 hours. For urgent matters, please call our billing hotline at [number]."

---

### 7. Account Deletion and GDPR Requests

**Trigger Keywords/Phrases:**
- "delete account", "close account"
- "remove my data", "erase data"
- "GDPR", "right to be forgotten"
- "data export", "download my data"

**Escalation Reason:** `account_deletion_gdpr`

**Example Messages:**
- "Delete my account and all my data"
- "I want to exercise my right to be forgotten"
- "Export all my data before I leave"

**AI Response Template:**
> "I can help initiate the account deletion/data export process. Our data protection team will contact you within 48 hours to confirm and complete your request."

---

### 8. Rate Limit and Quota Increases

**Trigger Keywords/Phrases:**
- "rate limit", "quota exceeded"
- "increase limit", "higher limit"
- "API calls limit", "request limit"

**Escalation Reason:** `rate_limit_increase`

**Example Messages:**
- "We're hitting rate limits, can you increase?"
- "Need higher API call quota"

**AI Response Template:**
> "I understand you need a higher rate limit. Our infrastructure team can review your account and discuss options. They'll respond within 1 business day."

---

### 9. Competitor Comparisons

**Trigger Keywords/Phrases:**
- Competitor names: "Postman", "Insomnia", "SwaggerHub"
- "vs", "versus", "compared to"
- "better than", "why choose"

**Escalation Reason:** `competitor_comparison`

**Example Messages:**
- "Why is APIFlow better than Postman?"
- "How do you compare to Insomnia?"

**AI Response Template:**
> "I'd love to have our product specialist discuss how APIFlow can meet your specific needs. They can provide a personalized comparison and demo. Shall I arrange that?"

---

### 10. Production Emergencies

**Trigger Indicators:**
- "production down", "production issue"
- "urgent", "critical", "emergency"
- "losing money", "customers affected"
- Multiple messages in quick succession

**Escalation Reason:** `production_emergency`

**Example Messages:**
- "URGENT: Production API down!"
- "We're losing thousands per minute!"
- "CRITICAL: All tests failing!"

**AI Response Template:**
> "I understand this is a critical production issue. I'm immediately escalating to our on-call engineering team. You'll receive a call within 15 minutes. For future emergencies, please use our priority support line: [number]."

---

## Conditional Escalation Triggers

These situations may require escalation based on context.

### 11. Knowledge Base Search Failures

**Condition:** After 2 unsuccessful search attempts

**Process:**
1. First search returns no results → Try rephrased search
2. Second search returns no results → ESCALATE

**Escalation Reason:** `no_knowledge_base_match`

**AI Response Template:**
> "I'm unable to find specific information about your question in our documentation. Let me connect you with a technical specialist who can provide accurate guidance."

---

### 12. Complex Technical Issues

**Condition:** Issue requires debugging or code review

**Indicators:**
- Customer shares code snippets
- Issue involves multiple systems
- Requires access to internal logs
- Bug investigation needed

**Escalation Reason:** `complex_technical_issue`

**AI Response Template:**
> "This appears to be a complex technical issue that requires deeper investigation. I'm escalating to our technical support team who can review your specific setup."

---

### 13. Feature Requests

**Condition:** Customer requests features not in documentation

**Process:**
1. Check if feature exists in docs → If yes, explain
2. If not in docs → ESCALATE to product team

**Escalation Reason:** `feature_request`

**AI Response Template:**
> "Thank you for the feature suggestion! I'm forwarding this to our product team. They'd love to hear more about your use case. Would you like to schedule a brief call?"

---

## Non-Escalation Scenarios

The AI should **NOT** escalate for these common issues:

### ✅ Password Reset
- **Action:** Direct to password reset page
- **Response:** "You can reset your password at https://techcorp-api.com/reset-password"

### ✅ API Key Generation
- **Action:** Provide instructions from docs
- **Response:** "Go to Settings → API Keys → Generate New Key"

### ✅ Basic How-To Questions
- **Action:** Search knowledge base and answer
- **Examples:** "How to import OpenAPI?", "How to add team members?"

### ✅ Documentation Requests
- **Action:** Provide relevant doc links
- **Examples:** "Where's the docs?", "Getting started guide?"

### ✅ Status Checks
- **Action:** Direct to status page
- **Response:** "Check our status at https://status.techcorp-api.com"

### ✅ Positive Feedback
- **Action:** Thank the customer
- **Response:** "Thank you for the kind words! We're thrilled APIFlow is helping your team."

---

## Escalation Workflow

When escalation is triggered:

```
1. Create ticket with escalation flag
   ↓
2. Log escalation reason
   ↓
3. Send acknowledgment to customer
   ↓
4. Publish to Kafka escalations topic
   ↓
5. Human agent receives notification
   ↓
6. Agent accepts escalation
   ↓
7. Customer contacted with resolution
   ↓
8. Ticket closed with outcome
```

---

## Escalation Priority Levels

| Priority | Response Time | Examples |
|----------|---------------|----------|
| **Critical** | 15 minutes | Production down, major outage |
| **Urgent** | 2 hours | Angry customer, billing dispute |
| **High** | 4 hours | Legal inquiry, security request |
| **Normal** | 24 hours | Pricing, feature requests |
| **Low** | 48 hours | General inquiries, feedback |

---

## Escalation Metrics to Track

- **Escalation Rate:** Target < 20%
- **Escalation by Reason:** Identify training gaps
- **Time to Escalation:** Should be < 1 minute
- **Escalation Resolution Time:** Target < 24 hours
- **Customer Satisfaction Post-Escalation:** Target > 85%

---

## Edge Cases

### Empty Messages
- **Action:** Ask for clarification (do NOT escalate)
- **Response:** "I'd be happy to help! Could you please provide more details about your question?"

### Follow-up Messages
- **Action:** Check conversation history first
- **If previous escalation exists:** Reference existing ticket
- **If unresolved:** Escalate with context

### Multiple Escalation Triggers
- **Action:** Use highest priority trigger
- **Example:** Angry customer + pricing → Use `angry_customer` (urgent) not `pricing` (normal)

---

## Review and Updates

This document should be reviewed:
- **Weekly** for the first month
- **Monthly** thereafter
- **After** any major escalation failure

Updates should be based on:
- Escalation outcome analysis
- Customer feedback
- Agent performance metrics
- New product features
