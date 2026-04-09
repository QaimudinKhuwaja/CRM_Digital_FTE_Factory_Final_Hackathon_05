"""
Agent Skills Module

Defines reusable skills that the Customer Success FTE can invoke.
Each skill is a self-contained capability with clear inputs, outputs, and usage guidelines.

Skills:
1. Knowledge Retrieval - Answer product questions from documentation
2. Sentiment Analysis - Detect customer sentiment in messages
3. Escalation Decision - Determine when human intervention is needed
4. Channel Adaptation - Format responses appropriately per channel
5. Customer Identification - Unify customer identity across channels
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Callable
from enum import Enum
from datetime import datetime
import json

# Import agent modules
from .normalizer import Channel, Priority, MessageNormalizer, NormalizedMessage
from .sentiment import SentimentAnalyzer, SentimentResult
from .knowledge_base import KnowledgeBaseSearch, SearchResponse
from .escalation import EscalationAnalyzer, EscalationDecision, EscalationReason
from .response_generator import ResponseGenerator, GeneratedResponse
from .memory import MemoryManager, get_memory_manager, CustomerProfile


# =============================================================================
# Skill Metadata
# =============================================================================

class SkillCategory(Enum):
    """Categories of agent skills."""
    COGNITIVE = "cognitive"  # Thinking/analysis skills
    COMMUNICATION = "communication"  # Response/output skills
    OPERATIONAL = "operational"  # Action/execution skills


class SkillTrigger(Enum):
    """When a skill should be invoked."""
    ALWAYS = "always"  # Run on every message
    CONDITIONAL = "conditional"  # Run when conditions met
    MANUAL = "manual"  # Run when explicitly called


@dataclass
class SkillDefinition:
    """
    Definition of an agent skill.
    
    Attributes:
        name: Unique skill name
        description: Human-readable description
        category: Skill category
        trigger: When to invoke this skill
        inputs: Expected input parameters
        outputs: Expected output format
        usage_guidelines: When and how to use this skill
        version: Skill version
    """
    name: str
    description: str
    category: SkillCategory
    trigger: SkillTrigger
    inputs: Dict[str, Any]
    outputs: Dict[str, Any]
    usage_guidelines: str
    version: str = "1.0.0"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "name": self.name,
            "description": self.description,
            "category": self.category.value,
            "trigger": self.trigger.value,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "usage_guidelines": self.usage_guidelines,
            "version": self.version
        }


@dataclass
class SkillResult:
    """
    Result from executing a skill.
    
    Attributes:
        skill_name: Name of the skill executed
        success: Whether execution succeeded
        output: Skill output data
        confidence: Confidence score (0-1)
        execution_time_ms: Execution time in milliseconds
        metadata: Additional metadata
    """
    skill_name: str
    success: bool
    output: Any
    confidence: float = 1.0
    execution_time_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "skill_name": self.skill_name,
            "success": self.success,
            "output": self.output,
            "confidence": self.confidence,
            "execution_time_ms": self.execution_time_ms,
            "metadata": self.metadata
        }


# =============================================================================
# Skill Implementations
# =============================================================================

class KnowledgeRetrievalSkill:
    """
    Skill: Knowledge Retrieval
    
    Answers product questions by searching documentation.
    
    When to use:
    - Customer asks product questions
    - Customer needs how-to guidance
    - Customer has technical questions
    
    Inputs:
    - query: The question or topic to search for
    - max_results: Maximum results to return (default: 5)
    - category: Optional category filter
    
    Outputs:
    - results: List of relevant documentation snippets
    - found: Whether relevant information was found
    - summary: Brief summary of findings
    """
    
    DEFINITION = SkillDefinition(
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
        },
        usage_guidelines="""
Use this skill when:
- Customer asks about product features
- Customer needs help with how-to tasks
- Customer has technical questions about API, testing, monitoring, etc.

Do NOT use when:
- Customer is making a billing inquiry (escalate)
- Customer is asking about pricing (escalate)
- Customer is angry (handle sentiment first)
"""
    )
    
    def __init__(self, knowledge_base: KnowledgeBaseSearch = None):
        self.knowledge_base = knowledge_base or KnowledgeBaseSearch()
    
    def execute(self, query: str, max_results: int = 5,
                category: Optional[str] = None) -> SkillResult:
        """Execute the knowledge retrieval skill."""
        start_time = datetime.utcnow()
        
        try:
            # Search knowledge base
            search_response = self.knowledge_base.search(query, max_results, category)
            
            # Format output
            output = {
                "query": query,
                "found": search_response.found,
                "results": [],
                "summary": search_response.summary
            }
            
            if search_response.found:
                for result in search_response.results:
                    output["results"].append({
                        "title": result.title,
                        "category": result.category,
                        "relevance_score": round(result.relevance_score, 2),
                        "content": result.content[:500] + "..." if len(result.content) > 500 else result.content
                    })
            
            execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            return SkillResult(
                skill_name="knowledge_retrieval",
                success=True,
                output=output,
                confidence=0.9 if search_response.found else 0.5,
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            return SkillResult(
                skill_name="knowledge_retrieval",
                success=False,
                output={"error": str(e)},
                confidence=0.0,
                execution_time_ms=(datetime.utcnow() - start_time).total_seconds() * 1000
            )


class SentimentAnalysisSkill:
    """
    Skill: Sentiment Analysis
    
    Detects customer sentiment in messages.
    
    When to use:
    - Every incoming customer message
    - Before deciding on escalation
    - To track sentiment trends
    
    Inputs:
    - message: The customer's message text
    
    Outputs:
    - score: Sentiment score (-1.0 to +1.0)
    - label: Human-readable label
    - confidence: Confidence in the analysis
    - indicators: Detected sentiment indicators
    """
    
    DEFINITION = SkillDefinition(
        name="sentiment_analysis",
        description="Detect customer sentiment in messages",
        category=SkillCategory.COGNITIVE,
        trigger=SkillTrigger.ALWAYS,
        inputs={
            "message": {"type": "string", "description": "Customer message text"}
        },
        outputs={
            "score": {"type": "number", "description": "Sentiment score (-1.0 to +1.0)"},
            "label": {"type": "string", "description": "Sentiment label"},
            "confidence": {"type": "number", "description": "Confidence score"},
            "indicators": {"type": "array", "description": "Detected indicators"}
        },
        usage_guidelines="""
Use this skill:
- On EVERY incoming customer message
- Before making escalation decisions
- To track sentiment trends across conversations

Escalate when:
- score < -0.3 (negative sentiment)
- label is "very_negative"
- Customer uses aggressive language
"""
    )
    
    def __init__(self, analyzer: SentimentAnalyzer = None):
        self.analyzer = analyzer or SentimentAnalyzer()
    
    def execute(self, message: str) -> SkillResult:
        """Execute the sentiment analysis skill."""
        start_time = datetime.utcnow()
        
        try:
            # Analyze sentiment
            result = self.analyzer.analyze(message)
            
            # Format output
            output = {
                "score": result.score,
                "label": result.label,
                "confidence": result.confidence,
                "indicators": result.indicators[:5],  # Top 5 indicators
                "needs_escalation": self.analyzer.needs_escalation(result)
            }
            
            execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            return SkillResult(
                skill_name="sentiment_analysis",
                success=True,
                output=output,
                confidence=result.confidence,
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            return SkillResult(
                skill_name="sentiment_analysis",
                success=False,
                output={"error": str(e)},
                confidence=0.0,
                execution_time_ms=(datetime.utcnow() - start_time).total_seconds() * 1000
            )


class EscalationDecisionSkill:
    """
    Skill: Escalation Decision
    
    Determines when to escalate to human support.
    
    When to use:
    - After analyzing customer message
    - After knowledge base search fails
    - When sentiment is negative
    
    Inputs:
    - content: Customer message content
    - category: Message category
    - sentiment_score: Pre-computed sentiment score
    - search_attempts: Number of failed KB searches
    
    Outputs:
    - should_escalate: Boolean decision
    - reason: Escalation reason (if applicable)
    - priority: Escalation priority
    - explanation: Human-readable explanation
    """
    
    DEFINITION = SkillDefinition(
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
            "should_escalate": {"type": "boolean", "description": "Escalate?"},
            "reason": {"type": "string", "description": "Escalation reason"},
            "priority": {"type": "string", "description": "Priority level"},
            "explanation": {"type": "string", "description": "Explanation"}
        },
        usage_guidelines="""
Use this skill:
- After receiving customer message
- After knowledge base search fails (2+ attempts)
- When sentiment analysis indicates negative sentiment

Mandatory escalation triggers:
- Pricing inquiries
- Billing disputes/refunds
- Legal/compliance questions
- Customer requests human
- Angry/frustrated customer
- Competitor comparisons
"""
    )
    
    def __init__(self, analyzer: EscalationAnalyzer = None):
        self.analyzer = analyzer or EscalationAnalyzer()
    
    def execute(self, content: str, category: str = None,
                sentiment_score: float = None,
                search_attempts: int = 0) -> SkillResult:
        """Execute the escalation decision skill."""
        start_time = datetime.utcnow()
        
        try:
            # Analyze escalation
            decision = self.analyzer.analyze(
                content=content,
                category=category,
                sentiment_score=sentiment_score,
                search_attempts=search_attempts
            )
            
            # Format output
            output = {
                "should_escalate": decision.should_escalate,
                "reason": decision.reason.value if decision.reason else None,
                "priority": decision.priority.value,
                "confidence": decision.confidence,
                "explanation": decision.explanation
            }
            
            execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            return SkillResult(
                skill_name="escalation_decision",
                success=True,
                output=output,
                confidence=decision.confidence,
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            return SkillResult(
                skill_name="escalation_decision",
                success=False,
                output={"error": str(e)},
                confidence=0.0,
                execution_time_ms=(datetime.utcnow() - start_time).total_seconds() * 1000
            )


class ChannelAdaptationSkill:
    """
    Skill: Channel Adaptation
    
    Formats responses appropriately for each channel.
    
    When to use:
    - Before sending any response
    - When customer switches channels
    
    Inputs:
    - message: Response content
    - channel: Target channel (email, whatsapp, web_form)
    - customer_name: Optional customer name
    
    Outputs:
    - formatted_message: Channel-appropriate response
    - character_count: Response length
    - includes_greeting: Whether greeting included
    - includes_signature: Whether signature included
    """
    
    DEFINITION = SkillDefinition(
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
            "formatted_message": {"type": "string", "description": "Formatted response"},
            "character_count": {"type": "integer", "description": "Response length"},
            "includes_greeting": {"type": "boolean", "description": "Greeting included?"},
            "includes_signature": {"type": "boolean", "description": "Signature included?"}
        },
        usage_guidelines="""
Use this skill:
- Before sending ANY response to customer
- When formatting knowledge base results
- When creating escalation messages

Channel guidelines:
- Email: Formal, 150-500 words, with greeting/signature
- WhatsApp: Casual, <300 chars, emoji-friendly
- Web Form: Semi-formal, 100-300 words, with ticket reference
"""
    )
    
    def __init__(self):
        self.generator = ResponseGenerator()
    
    def execute(self, message: str, channel: str,
                customer_name: Optional[str] = None) -> SkillResult:
        """Execute the channel adaptation skill."""
        start_time = datetime.utcnow()
        
        try:
            # Format for channel
            formatted = self._format_for_channel(message, channel, customer_name)
            
            # Format output
            output = {
                "formatted_message": formatted["content"],
                "character_count": len(formatted["content"]),
                "channel": channel,
                "includes_greeting": formatted["includes_greeting"],
                "includes_signature": formatted["includes_signature"]
            }
            
            execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            return SkillResult(
                skill_name="channel_adaptation",
                success=True,
                output=output,
                confidence=1.0,
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            return SkillResult(
                skill_name="channel_adaptation",
                success=False,
                output={"error": str(e)},
                confidence=0.0,
                execution_time_ms=(datetime.utcnow() - start_time).total_seconds() * 1000
            )
    
    def _format_for_channel(self, message: str, channel: str,
                            customer_name: Optional[str]) -> Dict[str, Any]:
        """Format message for specific channel."""
        name = customer_name or "there"
        
        if channel == "email":
            content = f"""Dear {name},

Thank you for reaching out to TechCorp Support.

{message}

If you have any further questions, please don't hesitate to reply to this email.

Best regards,
TechCorp AI Support Team
---
This response was generated by our AI assistant."""
            return {
                "content": content,
                "includes_greeting": True,
                "includes_signature": True
            }
        
        elif channel == "whatsapp":
            # Truncate for WhatsApp
            if len(message) > 250:
                message = message[:247] + "..."
            content = f"Hey {name}!\n\n{message}\n\nNeed more help? Just ask! 👋"
            return {
                "content": content,
                "includes_greeting": True,
                "includes_signature": False
            }
        
        else:  # web_form
            content = f"""Hello {name},

{message}

---
Need more help? Reply to this message."""
            return {
                "content": content,
                "includes_greeting": True,
                "includes_signature": False
            }


class CustomerIdentificationSkill:
    """
    Skill: Customer Identification
    
    Unifies customer identity across channels.
    
    When to use:
    - On every incoming message
    - When customer contacts via new channel
    - When looking up customer history
    
    Inputs:
    - email: Customer email address (optional)
    - phone: Customer phone number (optional)
    - name: Customer name (optional)
    
    Outputs:
    - customer_id: Unified customer identifier
    - customer_profile: Complete customer data
    - is_new_customer: Whether this is a new customer
    - cross_channel_history: History across all channels
    """
    
    DEFINITION = SkillDefinition(
        name="customer_identification",
        description="Unify customer identity across channels",
        category=SkillCategory.OPERATIONAL,
        trigger=SkillTrigger.ALWAYS,
        inputs={
            "email": {"type": "string", "optional": True},
            "phone": {"type": "string", "optional": True},
            "name": {"type": "string", "optional": True}
        },
        outputs={
            "customer_id": {"type": "string", "description": "Unified customer ID"},
            "customer_profile": {"type": "object", "description": "Customer data"},
            "is_new_customer": {"type": "boolean", "description": "New customer?"},
            "cross_channel_history": {"type": "array", "description": "History"}
        },
        usage_guidelines="""
Use this skill:
- On EVERY incoming message (first step)
- Before creating tickets
- Before retrieving conversation history

This skill:
- Resolves customer by email OR phone
- Creates new profile if not found
- Merges identifiers for same customer
- Enables cross-channel continuity
"""
    )
    
    def __init__(self, memory_manager: MemoryManager = None):
        self.memory = memory_manager or get_memory_manager()
    
    def execute(self, email: Optional[str] = None,
                phone: Optional[str] = None,
                name: Optional[str] = None) -> SkillResult:
        """Execute the customer identification skill."""
        start_time = datetime.utcnow()
        
        try:
            # Check if we have any identifier
            if not email and not phone:
                return SkillResult(
                    skill_name="customer_identification",
                    success=False,
                    output={"error": "No identifier provided (email or phone required)"},
                    confidence=0.0,
                    execution_time_ms=(datetime.utcnow() - start_time).total_seconds() * 1000
                )
            
            # Try to resolve existing customer
            customer = self.memory.resolve_customer(email=email, phone=phone)
            is_new = False
            
            if not customer:
                # Create new customer
                customer = self.memory.create_customer(
                    email=email,
                    phone=phone,
                    name=name
                )
                is_new = True
            elif name and not customer.name:
                # Update name if provided
                customer.name = name
            
            # Get customer history
            history = self.memory.get_customer_history(customer.id, limit=5)
            
            # Format output
            output = {
                "customer_id": customer.id,
                "customer_profile": customer.to_dict(),
                "is_new_customer": is_new,
                "identifiers": customer.identifiers,
                "cross_channel_history": history,
                "total_conversations": customer.total_conversations,
                "total_tickets": customer.total_tickets
            }
            
            execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            return SkillResult(
                skill_name="customer_identification",
                success=True,
                output=output,
                confidence=0.95 if not is_new else 0.8,
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            return SkillResult(
                skill_name="customer_identification",
                success=False,
                output={"error": str(e)},
                confidence=0.0,
                execution_time_ms=(datetime.utcnow() - start_time).total_seconds() * 1000
            )


# =============================================================================
# Skills Registry
# =============================================================================

class SkillsRegistry:
    """
    Registry of all agent skills.
    
    Provides:
    - Skill discovery
    - Skill execution
    - Skill composition
    """
    
    def __init__(self):
        """Initialize the skills registry."""
        self._skills: Dict[str, Any] = {
            "knowledge_retrieval": KnowledgeRetrievalSkill(),
            "sentiment_analysis": SentimentAnalysisSkill(),
            "escalation_decision": EscalationDecisionSkill(),
            "channel_adaptation": ChannelAdaptationSkill(),
            "customer_identification": CustomerIdentificationSkill()
        }
        
        # Execution history
        self._execution_history: List[Dict[str, Any]] = []
    
    def get_skill_definitions(self) -> List[Dict[str, Any]]:
        """Get all skill definitions."""
        return [skill.DEFINITION.to_dict() for skill in self._skills.values()]
    
    def get_skill_definition(self, skill_name: str) -> Optional[Dict[str, Any]]:
        """Get definition for a specific skill."""
        if skill_name in self._skills:
            return self._skills[skill_name].DEFINITION.to_dict()
        return None
    
    def execute_skill(self, skill_name: str, **kwargs) -> SkillResult:
        """
        Execute a skill by name.
        
        Args:
            skill_name: Name of skill to execute
            **kwargs: Skill arguments
            
        Returns:
            SkillResult from execution
        """
        if skill_name not in self._skills:
            return SkillResult(
                skill_name=skill_name,
                success=False,
                output={"error": f"Unknown skill: {skill_name}"},
                confidence=0.0
            )
        
        skill = self._skills[skill_name]
        
        # Execute skill
        result = skill.execute(**kwargs)
        
        # Log execution
        self._execution_history.append({
            "skill_name": skill_name,
            "arguments": kwargs,
            "success": result.success,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return result
    
    def get_execution_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get skill execution history."""
        return self._execution_history[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get skills registry statistics."""
        return {
            "total_skills": len(self._skills),
            "skill_names": list(self._skills.keys()),
            "total_executions": len(self._execution_history)
        }


# =============================================================================
# Skill Compositions (Workflows)
# =============================================================================

class SkillCompositions:
    """
    Pre-defined skill compositions (workflows).
    
    Compositions combine multiple skills to accomplish complex tasks.
    """
    
    def __init__(self, registry: SkillsRegistry = None):
        self.registry = registry or SkillsRegistry()
    
    def process_incoming_message(self, message: str, channel: str,
                                  email: str = None, phone: str = None,
                                  name: str = None) -> Dict[str, Any]:
        """
        Complete workflow for processing an incoming message.
        
        This composition:
        1. Identifies customer
        2. Analyzes sentiment
        3. Decides on escalation
        4. If no escalation, searches knowledge base
        5. Formats response for channel
        
        Returns:
            Complete processing result with all intermediate outputs
        """
        result = {
            "workflow": "process_incoming_message",
            "steps": [],
            "final_decision": None
        }
        
        # Step 1: Identify customer
        customer_result = self.registry.execute_skill(
            "customer_identification",
            email=email,
            phone=phone,
            name=name
        )
        result["steps"].append({
            "step": 1,
            "skill": "customer_identification",
            "result": customer_result.to_dict()
        })
        
        if not customer_result.success:
            result["final_decision"] = {"action": "error", "reason": "Customer identification failed"}
            return result
        
        customer_id = customer_result.output["customer_id"]
        
        # Step 2: Analyze sentiment
        sentiment_result = self.registry.execute_skill(
            "sentiment_analysis",
            message=message
        )
        result["steps"].append({
            "step": 2,
            "skill": "sentiment_analysis",
            "result": sentiment_result.to_dict()
        })
        
        sentiment_score = sentiment_result.output.get("score", 0) if sentiment_result.success else 0
        
        # Step 3: Decide escalation
        escalation_result = self.registry.execute_skill(
            "escalation_decision",
            content=message,
            sentiment_score=sentiment_score
        )
        result["steps"].append({
            "step": 3,
            "skill": "escalation_decision",
            "result": escalation_result.to_dict()
        })
        
        should_escalate = escalation_result.output.get("should_escalate", False) if escalation_result.success else False
        
        if should_escalate:
            result["final_decision"] = {
                "action": "escalate",
                "reason": escalation_result.output.get("reason"),
                "priority": escalation_result.output.get("priority")
            }
            return result
        
        # Step 4: Search knowledge base
        kb_result = self.registry.execute_skill(
            "knowledge_retrieval",
            query=message,
            max_results=3
        )
        result["steps"].append({
            "step": 4,
            "skill": "knowledge_retrieval",
            "result": kb_result.to_dict()
        })
        
        if not kb_result.success or not kb_result.output.get("found", False):
            result["final_decision"] = {
                "action": "escalate",
                "reason": "no_knowledge_base_match"
            }
            return result
        
        # Step 5: Format response for channel
        kb_content = kb_result.output["results"][0]["content"] if kb_result.output.get("results") else ""
        
        response_result = self.registry.execute_skill(
            "channel_adaptation",
            message=kb_content,
            channel=channel,
            customer_name=name
        )
        result["steps"].append({
            "step": 5,
            "skill": "channel_adaptation",
            "result": response_result.to_dict()
        })
        
        result["final_decision"] = {
            "action": "respond",
            "response": response_result.output.get("formatted_message"),
            "channel": channel
        }
        
        return result


# =============================================================================
# Convenience Functions
# =============================================================================

# Global registry instance
_skills_registry: Optional[SkillsRegistry] = None


def get_skills_registry() -> SkillsRegistry:
    """Get or create the skills registry singleton."""
    global _skills_registry
    if _skills_registry is None:
        _skills_registry = SkillsRegistry()
    return _skills_registry


def execute_skill(skill_name: str, **kwargs) -> SkillResult:
    """Convenience function to execute a skill."""
    registry = get_skills_registry()
    return registry.execute_skill(skill_name, **kwargs)


def get_all_skill_definitions() -> List[Dict[str, Any]]:
    """Get all skill definitions."""
    registry = get_skills_registry()
    return registry.get_skill_definitions()
