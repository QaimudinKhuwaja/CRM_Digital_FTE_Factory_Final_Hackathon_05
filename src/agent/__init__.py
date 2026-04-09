"""
Customer Success FTE Agent Modules

This package contains the core components of the Customer Success FTE prototype:
- normalizer: Message normalization from multiple channels
- sentiment: Sentiment analysis
- knowledge_base: Knowledge base search
- escalation: Escalation decision logic
- response_generator: Channel-aware response formatting
- memory: Memory and state management
- mcp_server: MCP server with tool definitions
- skills: Agent skills definitions and execution
- core_agent: Main interaction loop
"""

from .normalizer import MessageNormalizer, NormalizedMessage, Channel, Priority
from .sentiment import SentimentAnalyzer, SentimentResult, analyze_sentiment
from .knowledge_base import KnowledgeBaseSearch, SearchResult, SearchResponse
from .escalation import EscalationAnalyzer, EscalationDecision, EscalationReason, EscalationPriority
from .response_generator import ResponseGenerator, GeneratedResponse, ResponseRequest
from .memory import (
    MemoryManager, get_memory_manager, reset_memory_manager,
    CustomerProfile, Conversation, Message, Ticket,
    ConversationStatus, TicketStatus
)
from .mcp_server import (
    MCPServer, get_mcp_server, call_mcp_tool,
    ToolResult,
    SearchKnowledgeBaseInput, CreateTicketInput, GetCustomerHistoryInput,
    EscalateToHumanInput, SendResponseInput
)
from .skills import (
    SkillsRegistry, SkillCompositions,
    KnowledgeRetrievalSkill, SentimentAnalysisSkill,
    EscalationDecisionSkill, ChannelAdaptationSkill,
    CustomerIdentificationSkill,
    SkillDefinition, SkillResult, SkillCategory, SkillTrigger,
    get_skills_registry, execute_skill, get_all_skill_definitions
)
from .core_agent import CustomerSuccessAgent, AgentContext, AgentResponse

__all__ = [
    # Normalizer
    "MessageNormalizer",
    "NormalizedMessage",
    "Channel",
    "Priority",
    
    # Sentiment
    "SentimentAnalyzer",
    "SentimentResult",
    "analyze_sentiment",
    
    # Knowledge Base
    "KnowledgeBaseSearch",
    "SearchResult",
    "SearchResponse",
    
    # Escalation
    "EscalationAnalyzer",
    "EscalationDecision",
    "EscalationReason",
    "EscalationPriority",
    
    # Response Generator
    "ResponseGenerator",
    "GeneratedResponse",
    "ResponseRequest",
    
    # Memory
    "MemoryManager",
    "get_memory_manager",
    "reset_memory_manager",
    "CustomerProfile",
    "Conversation",
    "Message",
    "Ticket",
    "ConversationStatus",
    "TicketStatus",
    
    # MCP Server
    "MCPServer",
    "get_mcp_server",
    "call_mcp_tool",
    "ToolResult",
    "SearchKnowledgeBaseInput",
    "CreateTicketInput",
    "GetCustomerHistoryInput",
    "EscalateToHumanInput",
    "SendResponseInput",
    
    # Skills
    "SkillsRegistry",
    "SkillCompositions",
    "KnowledgeRetrievalSkill",
    "SentimentAnalysisSkill",
    "EscalationDecisionSkill",
    "ChannelAdaptationSkill",
    "CustomerIdentificationSkill",
    "SkillDefinition",
    "SkillResult",
    "SkillCategory",
    "SkillTrigger",
    "get_skills_registry",
    "execute_skill",
    "get_all_skill_definitions",
    
    # Core Agent
    "CustomerSuccessAgent",
    "AgentContext",
    "AgentResponse",
]
