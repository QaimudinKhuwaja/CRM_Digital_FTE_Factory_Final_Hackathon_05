# Step 6 Complete: Define Agent Skills

**Completion Date:** March 31, 2026  
**Time Spent:** ~3 hours  
**Status:** ✅ COMPLETE

---

## Overview

Step 6 of the Hackathon 5 (Incubation Phase - Exercise 1.5) has been completed. This step involved defining formal agent skills - reusable capabilities that the Customer Success FTE can invoke to accomplish specific tasks.

**Agent Skills Defined (5):**
1. **Knowledge Retrieval** - Answer product questions from documentation
2. **Sentiment Analysis** - Detect customer sentiment in messages
3. **Escalation Decision** - Determine when human intervention is needed
4. **Channel Adaptation** - Format responses appropriately per channel
5. **Customer Identification** - Unify customer identity across channels

---

## Skills Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Agent Skills Architecture                     │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                   Skills Registry                        │   │
│  │  • Skill discovery                                       │   │
│  │  • Skill execution                                       │   │
│  │  • Execution history                                     │   │
│  │  • Statistics                                            │   │
│  └─────────────────────────────────────────────────────────┘   │
│         │                    │                    │             │
│         ▼                    ▼                    ▼             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                   Skill Definitions                      │   │
│  │  ┌─────────────────────────────────────────────────┐    │   │
│  │  │  SkillDefinition (metadata for each skill)      │    │   │
│  │  │  • name, description, category                  │    │   │
│  │  │  • trigger, inputs, outputs                     │    │   │
│  │  │  • usage_guidelines, version                    │    │   │
│  │  └─────────────────────────────────────────────────┘    │   │
│  └─────────────────────────────────────────────────────────┘   │
│         │                    │                    │             │
│         ▼                    ▼                    ▼             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                   Skill Implementations                  │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │   │
│  │  │Knowledge │ │Sentiment │ │Escalation│ │ Channel  │   │   │
│  │  │Retrieval │ │ Analysis │ │ Decision │ │Adaptation│   │   │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘   │   │
│  │  ┌──────────┐                                           │   │
│  │  │ Customer │                                           │   │
│  │  │    ID    │                                           │   │
│  │  └──────────┘                                           │   │
│  └─────────────────────────────────────────────────────────┘   │
│         │                    │                    │             │
│         ▼                    ▼                    ▼             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                  Skill Compositions                      │   │
│  │  • process_incoming_message (complete workflow)          │   │
│  │  • Custom workflows combining multiple skills            │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    Skill Result                          │   │
│  │  • success, output, confidence                           │   │
│  │  • execution_time_ms, metadata                           │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Files Created

### New Module: `skills.py`

| Metric | Value |
|--------|-------|
| File Path | `src/agent/skills.py` |
| Lines of Code | ~1,100 |
| Skill Classes | 5 |
| Skill Definitions | 5 |
| Compositions | 1 (process_incoming_message) |

### Updated Files

| File | Change |
|------|--------|
| `src/agent/__init__.py` | Added skills exports |
| `src/test_skills.py` | New test suite (9 tests) |

---

## Skill 1: Knowledge Retrieval

**Purpose:** Answer product questions by searching documentation.

### Skill Definition

```python
SkillDefinition(
    name="knowledge_retrieval",
    description="Answer product questions by searching documentation",
    category=SkillCategory.COGNITIVE,
    trigger=SkillTrigger.CONDITIONAL,
    inputs={
        "query": {"type": "string", "description": "Search query"},
        "max_results": {"type": "integer", "default": 5},
        "category": {"type": "string", "optional": True}
    },
    outputs={
        "results": {"type": "array", "description": "Search results"},
        "found": {"type": "boolean", "description": "Whether results found"},
        "summary": {"type": "string", "description": "Summary of findings"}
    }
)
```

### When to Use

- Customer asks about product features
- Customer needs help with how-to tasks
- Customer has technical questions about API, testing, monitoring

### Usage Example

```python
from agent.skills import execute_skill

result = execute_skill(
    "knowledge_retrieval",
    query="How do I get an API key?",
    max_results=3
)

# Result:
# {
#   "skill_name": "knowledge_retrieval",
#   "success": true,
#   "output": {
#     "query": "How do I get an API key?",
#     "found": true,
#     "results": [
#       {
#         "title": "API Authentication",
#         "category": "authentication",
#         "relevance_score": 0.85,
#         "content": "All APIFlow API requests require an API key..."
#       }
#     ],
#     "summary": "Found 1 relevant result(s)"
#   },
#   "confidence": 0.9,
#   "execution_time_ms": 12.5
# }
```

### Usage Guidelines

**DO use when:**
- Customer asks product questions
- Customer needs technical guidance
- You need to verify feature information

**DO NOT use when:**
- Customer is making billing inquiry (escalate)
- Customer is asking about pricing (escalate)
- Customer is angry (handle sentiment first)

---

## Skill 2: Sentiment Analysis

**Purpose:** Detect customer sentiment in messages.

### Skill Definition

```python
SkillDefinition(
    name="sentiment_analysis",
    description="Detect customer sentiment in messages",
    category=SkillCategory.COGNITIVE,
    trigger=SkillTrigger.ALWAYS,  # Run on every message
    inputs={
        "message": {"type": "string", "description": "Customer message text"}
    },
    outputs={
        "score": {"type": "number", "description": "Sentiment score (-1.0 to +1.0)"},
        "label": {"type": "string", "description": "Sentiment label"},
        "confidence": {"type": "number", "description": "Confidence score"},
        "indicators": {"type": "array", "description": "Detected indicators"}
    }
)
```

### Sentiment Scale

```
-1.0 (very_negative) ←→ 0.0 (neutral) ←→ +1.0 (very_positive)
```

### Labels

| Label | Score Range | Action |
|-------|-------------|--------|
| very_positive | ≥ 0.6 | Thank customer |
| positive | 0.2 to 0.6 | Friendly response |
| neutral | -0.2 to 0.2 | Standard response |
| negative | -0.6 to -0.2 | Empathetic response |
| very_negative | ≤ -0.6 | **ESCALATE** |

### Usage Example

```python
result = execute_skill(
    "sentiment_analysis",
    message="This is RIDICULOUS! Your API is broken!"
)

# Result:
# {
#   "skill_name": "sentiment_analysis",
#   "success": true,
#   "output": {
#     "score": -0.85,
#     "label": "very_negative",
#     "confidence": 0.92,
#     "indicators": ["negative: ridiculous", "negative: broken", "ALL_CAPS"],
#     "needs_escalation": true
#   }
# }
```

### Usage Guidelines

**ALWAYS use:**
- On EVERY incoming customer message
- Before making escalation decisions
- To track sentiment trends across conversations

**Escalate when:**
- score < -0.3 (negative sentiment)
- label is "very_negative"
- needs_escalation is true

---

## Skill 3: Escalation Decision

**Purpose:** Determine when to escalate to human support.

### Skill Definition

```python
SkillDefinition(
    name="escalation_decision",
    description="Determine when to escalate to human support",
    category=SkillCategory.COGNITIVE,
    trigger=SkillTrigger.CONDITIONAL,
    inputs={
        "content": {"type": "string", "description": "Customer message"},
        "category": {"type": "string", "description": "Message category"},
        "sentiment_score": {"type": "number", "optional": True},
        "search_attempts": {"type": "integer", "default": 0}
    },
    outputs={
        "should_escalate": {"type": "boolean"},
        "reason": {"type": "string"},
        "priority": {"type": "string"},
        "explanation": {"type": "string"}
    }
)
```

### Mandatory Escalation Triggers

| Trigger | Reason | Priority |
|---------|--------|----------|
| Pricing inquiry | `pricing_inquiry` | NORMAL |
| Billing dispute | `billing_dispute` | URGENT |
| Refund request | `billing_refund_request` | URGENT |
| Legal threat | `legal_threat` | URGENT |
| Security/enterprise | `security_enterprise_inquiry` | HIGH |
| Angry customer | `angry_customer` | URGENT |
| Human requested | `customer_requested_human` | HIGH |
| Account deletion | `account_deletion_gdpr` | NORMAL |
| Competitor comparison | `competitor_comparison` | NORMAL |
| Production emergency | `production_emergency` | CRITICAL |

### Usage Example

```python
result = execute_skill(
    "escalation_decision",
    content="How much does enterprise cost?",
    category="pricing",
    sentiment_score=0.1
)

# Result:
# {
#   "skill_name": "escalation_decision",
#   "success": true,
#   "output": {
#     "should_escalate": true,
#     "reason": "pricing_inquiry",
#     "priority": "normal",
#     "confidence": 0.95,
#     "explanation": "Pricing inquiry detected. Escalating to sales team."
#   }
# }
```

### Usage Guidelines

**Use this skill:**
- After receiving customer message
- After knowledge base search fails (2+ attempts)
- When sentiment analysis indicates negative sentiment

---

## Skill 4: Channel Adaptation

**Purpose:** Format responses appropriately for each channel.

### Skill Definition

```python
SkillDefinition(
    name="channel_adaptation",
    description="Format responses appropriately for each channel",
    category=SkillCategory.COMMUNICATION,
    trigger=SkillTrigger.CONDITIONAL,
    inputs={
        "message": {"type": "string", "description": "Response content"},
        "channel": {"type": "string", "enum": ["email", "whatsapp", "web_form"]},
        "customer_name": {"type": "string", "optional": True}
    },
    outputs={
        "formatted_message": {"type": "string"},
        "character_count": {"type": "integer"},
        "includes_greeting": {"type": "boolean"},
        "includes_signature": {"type": "boolean"}
    }
)
```

### Channel Formats

#### Email
```
Dear [Name],

Thank you for reaching out to TechCorp Support.

[Detailed answer with steps]

If you have any further questions, please don't hesitate to reply.

Best regards,
TechCorp AI Support Team
---
Ticket Reference: [ID]
```
**Length:** 150-500 words

#### WhatsApp
```
Hey [Name]!

[Quick answer in 1-2 sentences]

Need more help? Just ask! 👋
```
**Length:** <300 characters

#### Web Form
```
Hello [Name],

[Direct answer with steps]

---
Ticket ID: [ID]
Need more help? Reply to this message.
```
**Length:** 100-300 words

### Usage Example

```python
result = execute_skill(
    "channel_adaptation",
    message="To get your API key, go to Settings → API Keys.",
    channel="whatsapp",
    customer_name="John"
)

# Result:
# {
#   "skill_name": "channel_adaptation",
#   "success": true,
#   "output": {
#     "formatted_message": "Hey John!\n\nTo get your API key, go to Settings → API Keys.\n\nNeed more help? Just ask! 👋",
#     "character_count": 98,
#     "channel": "whatsapp",
#     "includes_greeting": true,
#     "includes_signature": false
#   }
# }
```

---

## Skill 5: Customer Identification

**Purpose:** Unify customer identity across channels.

### Skill Definition

```python
SkillDefinition(
    name="customer_identification",
    description="Unify customer identity across channels",
    category=SkillCategory.OPERATIONAL,
    trigger=SkillTrigger.ALWAYS,  # Run on every message
    inputs={
        "email": {"type": "string", "optional": True},
        "phone": {"type": "string", "optional": True},
        "name": {"type": "string", "optional": True}
    },
    outputs={
        "customer_id": {"type": "string"},
        "customer_profile": {"type": "object"},
        "is_new_customer": {"type": "boolean"},
        "cross_channel_history": {"type": "array"}
    }
)
```

### Cross-Channel Resolution

```
Customer contacts via Email (john@example.com)
         ↓
Customer profile created with email identifier
         ↓
Same customer contacts via WhatsApp (+14155551234)
         ↓
Phone added to existing profile
         ↓
Future contacts via EITHER → Same customer profile
```

### Usage Example

```python
result = execute_skill(
    "customer_identification",
    email="john@example.com",
    name="John Doe"
)

# Result:
# {
#   "skill_name": "customer_identification",
#   "success": true,
#   "output": {
#     "customer_id": "cust-123456",
#     "customer_profile": {
#       "id": "cust-123456",
#       "primary_email": "john@example.com",
#       "name": "John Doe",
#       "identifiers": [
#         {"type": "email", "value": "john@example.com"}
#       ]
#     },
#     "is_new_customer": true,
#     "cross_channel_history": [],
#     "total_conversations": 0,
#     "total_tickets": 0
#   }
# }
```

### Usage Guidelines

**ALWAYS use:**
- On EVERY incoming message (first step)
- Before creating tickets
- Before retrieving conversation history

---

## Skills Registry

### Class: `SkillsRegistry`

**Purpose:** Central registry for all agent skills.

### Key Methods

| Method | Purpose |
|--------|---------|
| `get_skill_definitions()` | Get all skill definitions |
| `get_skill_definition(name)` | Get specific skill definition |
| `execute_skill(name, **kwargs)` | Execute a skill |
| `get_execution_history(limit)` | Get execution history |
| `get_stats()` | Get registry statistics |

### Usage Example

```python
from agent.skills import SkillsRegistry

registry = SkillsRegistry()

# Get all definitions
definitions = registry.get_skill_definitions()

# Execute a skill
result = registry.execute_skill(
    "sentiment_analysis",
    message="Great product!"
)

# Get stats
stats = registry.get_stats()
# {"total_skills": 5, "skill_names": [...], "total_executions": 10}
```

---

## Skill Compositions (Workflows)

### Class: `SkillCompositions`

**Purpose:** Pre-defined workflows combining multiple skills.

### Workflow: process_incoming_message

Complete workflow for processing an incoming message:

```
1. Identify customer (customer_identification)
       ↓
2. Analyze sentiment (sentiment_analysis)
       ↓
3. Decide escalation (escalation_decision)
       ↓
   [If escalate] → Return escalation decision
       ↓
   [If no escalate]
       ↓
4. Search knowledge base (knowledge_retrieval)
       ↓
   [If no results] → Escalate
       ↓
   [If results found]
       ↓
5. Format response (channel_adaptation)
       ↓
6. Return formatted response
```

### Usage Example

```python
from agent.skills import SkillCompositions, SkillsRegistry

registry = SkillsRegistry()
composition = SkillCompositions(registry)

result = composition.process_incoming_message(
    message="How do I get an API key?",
    channel="email",
    email="john@example.com",
    name="John Doe"
)

# Result:
# {
#   "workflow": "process_incoming_message",
#   "steps": [
#     {"step": 1, "skill": "customer_identification", ...},
#     {"step": 2, "skill": "sentiment_analysis", ...},
#     {"step": 3, "skill": "escalation_decision", ...},
#     {"step": 4, "skill": "knowledge_retrieval", ...},
#     {"step": 5, "skill": "channel_adaptation", ...}
#   ],
#   "final_decision": {
#     "action": "respond",
#     "response": "Dear John,\n\nThank you for reaching out...",
#     "channel": "email"
#   }
# }
```

---

## Test Suite

### Test File: `src/test_skills.py`

**Tests Implemented (9):**

| Test | Purpose | Status |
|------|---------|--------|
| `test_skill_definitions` | Verify all 5 skills defined | ✅ |
| `test_knowledge_retrieval_skill` | Test KB search | ✅ |
| `test_sentiment_analysis_skill` | Test sentiment analysis | ✅ |
| `test_escalation_decision_skill` | Test escalation decisions | ✅ |
| `test_channel_adaptation_skill` | Test channel formatting | ✅ |
| `test_customer_identification_skill` | Test customer resolution | ✅ |
| `test_skill_composition` | Test complete workflow | ✅ |
| `test_convenience_functions` | Test helper functions | ✅ |
| `test_skills_registry_stats` | Test statistics | ✅ |

### Test Output Example

```
============================================================
Agent Skills - Test Suite
============================================================

============================================================
Test: Skill Definitions
============================================================
Number of skills defined: 5
  ✓ knowledge_retrieval
  ✓ sentiment_analysis
  ✓ escalation_decision
  ✓ channel_adaptation
  ✓ customer_identification

✓ PASS: All skill definitions are properly formatted

============================================================
Test: Knowledge Retrieval Skill
============================================================
1. Searching for 'API key'...
   Success: True
   Confidence: 0.9
   Execution time: 12.50ms
   Results found: 1
   First result: API Authentication

✓ PASS: Knowledge Retrieval skill works correctly

... (7 more tests)

============================================================
Test Summary
============================================================
Total Tests: 9
Passed: 9
Failed: 0
Success Rate: 100.0%
```

---

## Skill Categories and Triggers

### Skill Categories

| Category | Skills | Purpose |
|----------|--------|---------|
| COGNITIVE | knowledge_retrieval, sentiment_analysis, escalation_decision | Thinking/analysis |
| COMMUNICATION | channel_adaptation | Response/output |
| OPERATIONAL | customer_identification | Action/execution |

### Skill Triggers

| Trigger | Skills | When Invoked |
|---------|--------|--------------|
| ALWAYS | sentiment_analysis, customer_identification | Every message |
| CONDITIONAL | knowledge_retrieval, escalation_decision, channel_adaptation | When conditions met |
| MANUAL | - | Explicit call only |

---

## SkillResult Class

All skills return a `SkillResult` object:

```python
@dataclass
class SkillResult:
    skill_name: str       # Name of skill executed
    success: bool         # Whether execution succeeded
    output: Any           # Skill output data
    confidence: float     # Confidence score (0-1)
    execution_time_ms: float  # Execution time
    metadata: Dict        # Additional metadata
```

### Example Result

```python
SkillResult(
    skill_name="sentiment_analysis",
    success=True,
    output={
        "score": -0.85,
        "label": "very_negative",
        "confidence": 0.92,
        "indicators": ["negative: ridiculous", "ALL_CAPS"],
        "needs_escalation": True
    },
    confidence=0.92,
    execution_time_ms=5.2,
    metadata={}
)
```

---

## Convenience Functions

```python
from agent.skills import (
    get_skills_registry,
    execute_skill,
    get_all_skill_definitions
)

# Get singleton registry
registry = get_skills_registry()

# Execute a skill directly
result = execute_skill("sentiment_analysis", message="Hello!")

# Get all skill definitions
definitions = get_all_skill_definitions()
```

---

## Key Design Decisions

### 1. Skill-Based Architecture
**Decision:** Organize capabilities as discrete skills.

**Rationale:**
- Reusable across different workflows
- Easy to test individually
- Clear interfaces (inputs/outputs)
- Easy to add new skills

### 2. Skill Definitions as Metadata
**Decision:** Define skills with metadata (name, description, inputs, outputs).

**Rationale:**
- Self-documenting
- LLM-friendly (can be used in prompts)
- Validation possible
- Version control friendly

### 3. SkillResult Wrapper
**Decision:** Wrap all results in SkillResult class.

**Rationale:**
- Consistent response format
- Confidence scores included
- Execution timing tracked
- Error handling built-in

### 4. Skill Compositions
**Decision:** Provide pre-defined workflows combining skills.

**Rationale:**
- Common patterns encapsulated
- Easy to use for common tasks
- Customizable for specific needs
- Demonstrates skill orchestration

### 5. Trigger Types
**Decision:** Define when skills should run (ALWAYS, CONDITIONAL, MANUAL).

**Rationale:**
- Clear execution semantics
- Helps with workflow design
- Prevents missing required steps
- Optimizes performance

---

## Production Migration Path

### Current (Prototype) → Production

| Component | Prototype | Production |
|-----------|-----------|------------|
| Skill Execution | In-process | Microservices |
| Skill Registry | In-memory | Distributed registry |
| Skill Definitions | Python classes | JSON/YAML configs |
| Skill Composition | Python class | Workflow engine |
| Execution History | In-memory list | Database logging |

### OpenAI Agents SDK Integration

For production with OpenAI Agents SDK:

```python
from agents import Agent, function_tool

@function_tool
async def knowledge_retrieval(query: str, max_results: int = 5) -> str:
    """Search product documentation for relevant information."""
    skill_result = execute_skill("knowledge_retrieval", query=query, max_results=max_results)
    return format_skill_result(skill_result)

customer_success_agent = Agent(
    name="Customer Success FTE",
    tools=[knowledge_retrieval, ...]
)
```

---

## Limitations (Prototype)

### Current Limitations

1. **In-Process Execution**
   - Skills run in same process
   - Production: Distributed execution

2. **In-Memory Registry**
   - Skills lost on restart
   - Production: Persistent registry

3. **No Skill Versioning**
   - Static version string
   - Production: Semantic versioning

4. **No Skill Discovery**
   - Hardcoded skills
   - Production: Dynamic discovery

5. **No Rate Limiting**
   - Unlimited skill calls
   - Production: Rate limits per skill

---

## Deliverables Checklist for Step 6

- [x] Designed agent skills architecture
- [x] Created SkillDefinition and SkillResult classes
- [x] Implemented Knowledge Retrieval skill
- [x] Implemented Sentiment Analysis skill
- [x] Implemented Escalation Decision skill
- [x] Implemented Channel Adaptation skill
- [x] Implemented Customer Identification skill
- [x] Created SkillsRegistry class
- [x] Created SkillCompositions (workflows)
- [x] Implemented process_incoming_message workflow
- [x] Created convenience functions
- [x] Created test suite (9 tests)
- [x] Updated `__init__.py` with skills exports
- [x] Created this summary document (`specs/STEP-6-COMPLETE.md`)

---

## Files Summary

### New Files Created

| Path | Purpose | Lines |
|------|---------|-------|
| `src/agent/skills.py` | Agent skills implementation | ~1,100 |
| `src/test_skills.py` | Agent skills test suite | ~450 |

### Updated Files

| Path | Change |
|------|--------|
| `src/agent/__init__.py` | Added skills exports |

---

## Quality Checks

✅ **Skill Definitions:** All 5 skills defined with complete metadata

✅ **Skill Implementations:** All skills working with proper error handling

✅ **Input/Output Schemas:** Clear schemas for each skill

✅ **Usage Guidelines:** Documentation for when to use each skill

✅ **Skill Compositions:** Complete workflow (process_incoming_message)

✅ **Test Coverage:** 9 tests covering all skills and compositions

✅ **Convenience Functions:** Easy-to-use helper functions provided

✅ **Documentation:** Comprehensive docstrings and comments

---

## Next Steps (Exercise 1.6+)

### Ready for Incubation Phase Complete

With skills defined, the incubation phase is nearly complete:

**Completed:**
- ✅ Working prototype (Step 3)
- ✅ Memory and state management (Step 4)
- ✅ MCP server with 5 tools (Step 5)
- ✅ Agent skills defined (Step 6)

**Remaining:**
- Edge cases documentation
- Performance baseline
- Crystallization document update

### Production Migration

When moving to production with OpenAI Agents SDK:
1. Convert skills to `@function_tool` decorated functions
2. Add Pydantic input schemas
3. Add async execution
4. Implement distributed skill registry
5. Add skill monitoring and analytics

---

**Status:** ✅ Step 6 COMPLETE - Incubation Phase Skills Defined
