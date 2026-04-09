# Project Context: Digital FTE Hackathon 5

## Project Overview

This is **Hackathon 5** in a series focused on building **Digital FTEs (Full-Time Equivalents)** - AI employees that work 24/7 without breaks, sick days, or vacations. The project implements the **Agent Maturity Model** to transform a prototype into a production-grade Customer Success AI agent.

### Business Problem
Build a Customer Success FTE for a SaaS company that can:
- Handle customer questions 24/7 from product documentation
- Accept inquiries from **three channels**: Gmail (Email), WhatsApp, and Web Form
- Triage and escalate complex issues appropriately
- Track all interactions in a PostgreSQL-based ticket management system (your CRM)
- Generate daily reports on customer sentiment
- Learn from resolved tickets to improve responses

**Target Cost:** < $1,000/year (vs. $75,000/year for human FTE)

### Multi-Channel Architecture
```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│    Gmail     │    │   WhatsApp   │    │   Web Form   │
│   (Email)    │    │  (Messaging) │    │  (Website)   │
└──────┬───────┘    └──────┬───────┘    └──────┬───────┘
       │                   │                   │
       ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ Gmail API    │    │   Twilio     │    │   FastAPI    │
│   Webhook    │    │   Webhook    │    │   Endpoint   │
└──────┬───────┘    └──────┬───────┘    └──────┬───────┘
       │                   │                   │
       └───────────────────┼───────────────────┘
                           ▼
                 ┌─────────────────┐
                 │  Unified Ticket │
                 │    Ingestion    │
                 │     (Kafka)     │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │   Customer      │
                 │   Success FTE   │
                 │    (Agent)      │
                 └────────┬────────┘
```

## Hackathon Phases

### Phase 1: Incubation (Hours 1-16)
Use **Claude Code** as your "Agent Factory" to:
1. Explore the problem space and discover requirements
2. Build a working prototype with core interaction loop
3. Add memory and state management
4. Define MCP (Model Context Protocol) server with tools
5. Formalize agent skills

### Phase 2: Specialization (Hours 16-48+)
Transform the prototype into production using:
- **OpenAI Agents SDK** - Agent definition and tools
- **FastAPI** - REST API and channel handlers
- **PostgreSQL** - Persistent storage for tickets, customers, conversations
- **Kafka** - Event streaming for message processing
- **Kubernetes** - Container orchestration and scaling

## Key Technologies

| Category | Technology | Purpose |
|----------|------------|---------|
| Agent Framework | OpenAI Agents SDK | Production agent definition |
| API Layer | FastAPI | REST endpoints, webhooks |
| Database | PostgreSQL | CRM/ticket system storage |
| Message Queue | Kafka | Event streaming |
| Orchestration | Kubernetes | Deployment and scaling |
| Channels | Gmail API, Twilio WhatsApp API | Multi-channel intake |
| Browser Automation | Playwright MCP | Web form testing/automation |

## Project Structure

```
project-root/
├── context/                    # Company profile, product docs, sample tickets
├── specs/                      # Requirements and specifications
├── production/
│   ├── agent/                  # Agent definition and tools
│   ├── channels/               # Gmail, WhatsApp, Web handlers
│   ├── workers/                # Kafka consumers, metrics
│   ├── api/                    # FastAPI application
│   ├── database/               # Schema, migrations, queries
│   ├── tests/                  # Test suite
│   └── k8s/                    # Kubernetes manifests
├── .agents/skills/             # Installed agent skills
│   └── browsing-with-playwright/
└── .qwen/skills/               # Qwen-specific skills
```

## Installed Skills

### browsing-with-playwright
Browser automation using Playwright MCP for:
- Website navigation and form submission
- Web scraping and data extraction
- UI testing and screenshots

**Server Management:**
```bash
# Start server
bash .agents/skills/browsing-with-playwright/scripts/start-server.sh

# Stop server
bash .agents/skills/browsing-with-playwright/scripts/stop-server.sh

# Verify
python3 .agents/skills/browsing-with-playwright/scripts/verify.py
```

## Development Workflow

### Using Claude Code as Your Agent Factory
Claude Code remains your primary development tool throughout:
- Write OpenAI Agents SDK implementation code
- Generate FastAPI endpoints and channel handlers
- Create PostgreSQL schema and database queries
- Build Kubernetes manifests and Docker configurations
- Debug issues and iterate on production code

**Think of it as:** Claude Code is the factory that builds the Custom Agent.

### Key Deliverables

**Incubation Phase:**
- [ ] Working prototype handling queries from any channel
- [ ] Discovery log documenting requirements
- [ ] MCP server with 5+ tools exposed
- [ ] Agent skills defined and tested
- [ ] Edge cases documented
- [ ] Escalation rules crystallized
- [ ] Channel-specific response templates
- [ ] Performance baseline established

**Specialization Phase:**
- [ ] OpenAI Agents SDK implementation
- [ ] FastAPI with channel handlers
- [ ] PostgreSQL schema and migrations
- [ ] Kafka event streaming
- [ ] Kubernetes deployment manifests
- [ ] Docker configuration
- [ ] Comprehensive test suite

## Agent Tools (MCP Server)

The prototype exposes these tools via MCP:

| Tool | Purpose |
|------|---------|
| `search_knowledge_base(query)` | Find relevant product documentation |
| `create_ticket(customer_id, issue, priority, channel)` | Log interactions |
| `get_customer_history(customer_id)` | Retrieve past interactions |
| `escalate_to_human(ticket_id, reason)` | Hand off complex issues |
| `send_response(ticket_id, message, channel)` | Deliver responses |

## Agent Skills

1. **Knowledge Retrieval** - Answer product questions from documentation
2. **Sentiment Analysis** - Detect customer sentiment in messages
3. **Escalation Decision** - Determine when human intervention is needed
4. **Channel Adaptation** - Format responses appropriately per channel
5. **Customer Identification** - Unify customer identity across channels

## Performance Requirements

| Metric | Target |
|--------|--------|
| Response Time (processing) | < 3 seconds |
| Response Time (delivery) | < 30 seconds |
| Accuracy on Test Set | > 85% |
| Escalation Rate | < 20% |
| Cross-channel Identification | > 95% |

## Guardrails

- NEVER discuss competitor products
- NEVER promise features not in documentation
- ALWAYS create ticket before responding
- ALWAYS check sentiment before closing
- ALWAYS use channel-appropriate tone

## Reference Documents

- **Main Specification:** `The CRM Digital FTE Factory Final Hackathon 5.md` - Complete hackathon brief with detailed instructions
- **Agent Maturity Model:** https://agentfactory.panaversity.org/docs/General-Agents-Foundations/agent-factory-paradigm/the-2025-inflection-point#the-agent-maturity-model
