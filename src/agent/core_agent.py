"""
Customer Success FTE - Core Agent (with Memory)

Main interaction loop that orchestrates all components:
- Message normalization
- Sentiment analysis
- Knowledge base search
- Escalation decision
- Response generation
- Memory and state management

This is the prototype implementation for Hackathon 5.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from enum import Enum
import uuid
import json
from datetime import datetime

# Import agent modules
from .normalizer import MessageNormalizer, NormalizedMessage, Channel, Priority
from .sentiment import SentimentAnalyzer, SentimentResult
from .knowledge_base import KnowledgeBaseSearch, SearchResponse
from .escalation import EscalationAnalyzer, EscalationDecision, EscalationReason
from .response_generator import ResponseGenerator, GeneratedResponse
from .memory import (
    MemoryManager, get_memory_manager,
    CustomerProfile, Conversation, Message, Ticket,
    ConversationStatus, TicketStatus
)


@dataclass
class AgentContext:
    """
    Context for agent processing.
    
    Attributes:
        customer_id: Customer identifier
        conversation_id: Conversation thread ID
        ticket_id: Ticket reference ID
        channel: Communication channel
        customer_name: Customer name
        conversation_history: Previous messages in conversation
        search_attempts: Number of knowledge base search attempts
    """
    customer_id: str
    conversation_id: str = None
    ticket_id: str = None
    channel: str = "web_form"
    customer_name: str = None
    conversation_history: List[Dict] = None
    search_attempts: int = 0
    
    def __post_init__(self):
        if self.conversation_history is None:
            self.conversation_history = []
        if self.conversation_id is None:
            self.conversation_id = str(uuid.uuid4())


@dataclass
class AgentResponse:
    """
    Response from the agent.
    
    Attributes:
        response: Generated response content
        channel: Target channel
        should_escalate: Whether escalation is needed
        escalation_reason: Reason for escalation (if any)
        sentiment: Sentiment analysis result
        ticket_id: Ticket reference
        conversation_id: Conversation ID
        metadata: Additional metadata
    """
    response: str
    channel: str
    should_escalate: bool
    escalation_reason: Optional[str] = None
    sentiment: Optional[SentimentResult] = None
    ticket_id: Optional[str] = None
    conversation_id: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "response": self.response,
            "channel": self.channel,
            "should_escalate": self.should_escalate,
            "escalation_reason": self.escalation_reason,
            "sentiment": {
                "score": self.sentiment.score if self.sentiment else None,
                "label": self.sentiment.label if self.sentiment else None,
            } if self.sentiment else None,
            "ticket_id": self.ticket_id,
            "conversation_id": self.conversation_id,
        }


class CustomerSuccessAgent:
    """
    Customer Success FTE Agent.
    
    Handles customer inquiries across multiple channels:
    - Email (Gmail)
    - WhatsApp
    - Web Form
    
    Workflow:
    1. Normalize incoming message
    2. Analyze sentiment
    3. Search knowledge base
    4. Decide on escalation
    5. Generate channel-appropriate response
    """
    
    def __init__(self):
        """Initialize the agent with all components."""
        self.normalizer = MessageNormalizer()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.knowledge_base = KnowledgeBaseSearch()
        self.escalation_analyzer = EscalationAnalyzer()
        self.response_generator = ResponseGenerator()
        
        # Simple in-memory ticket store (prototype only)
        self.tickets: Dict[str, Dict] = {}
        self.conversations: Dict[str, List[Dict]] = {}
    
    def process_message(self, raw_message: Dict[str, Any], 
                        context: Optional[AgentContext] = None) -> AgentResponse:
        """
        Process an incoming customer message.
        
        Args:
            raw_message: Raw message from channel handler
            context: Optional agent context
            
        Returns:
            AgentResponse: Agent's response
        """
        # Step 1: Normalize the message
        normalized = self.normalizer.normalize(raw_message)
        
        # Step 2: Create or update context
        if context is None:
            context = AgentContext(
                customer_id=normalized.customer_id,
                channel=normalized.channel.value,
                customer_name=normalized.customer_name
            )
        
        # Step 3: Create ticket (always first)
        if not context.ticket_id:
            context.ticket_id = self._create_ticket(normalized, context)
        
        # Step 4: Check for empty/vague messages
        if self.normalizer.is_empty_message(normalized):
            return self._handle_empty_message(context, normalized)
        
        # Step 5: Analyze sentiment
        sentiment = self.sentiment_analyzer.analyze(normalized.content)
        
        # Step 6: Check conversation history
        if context.customer_id in self.conversations:
            context.conversation_history = self.conversations[context.customer_id]
        
        # Step 7: Search knowledge base
        search_result = self.knowledge_base.search(normalized.content)
        context.search_attempts += 1
        
        # Step 8: Decide on escalation
        escalation = self.escalation_analyzer.analyze(
            content=normalized.content,
            category=normalized.category,
            sentiment_score=sentiment.score,
            search_attempts=context.search_attempts
        )
        
        # Step 9: Generate response
        if escalation.should_escalate:
            response = self._generate_escalation_response(
                context=context,
                escalation=escalation,
                sentiment=sentiment
            )
        elif search_result.found:
            response = self._generate_knowledge_response(
                context=context,
                search_result=search_result,
                sentiment=sentiment,
                normalized=normalized
            )
        else:
            response = self._generate_fallback_response(
                context=context,
                sentiment=sentiment
            )
        
        # Step 10: Store conversation
        self._store_conversation(context, normalized.content, response.response)
        
        return response
    
    def _create_ticket(self, normalized: NormalizedMessage, 
                       context: AgentContext) -> str:
        """Create a new ticket for tracking."""
        ticket_id = f"TKT-{uuid.uuid4().hex[:8].upper()}"
        
        self.tickets[ticket_id] = {
            "id": ticket_id,
            "customer_id": context.customer_id,
            "conversation_id": context.conversation_id,
            "channel": normalized.channel.value,
            "category": normalized.category,
            "priority": normalized.priority.value,
            "subject": normalized.subject,
            "status": "open",
            "created_at": str(uuid.uuid4())  # Simplified timestamp
        }
        
        return ticket_id
    
    def _handle_empty_message(self, context: AgentContext, 
                               normalized: NormalizedMessage) -> AgentResponse:
        """Handle empty or too-short messages."""
        response_text = "I'd be happy to help you! Could you please provide more details about your question or issue?"
        
        generated = self.response_generator.generate(
            self.response_generator._create_request(
                channel=normalized.channel,
                customer_name=context.customer_name,
                content=response_text,
                ticket_id=context.ticket_id
            )
        )
        
        return AgentResponse(
            response=generated.content,
            channel=normalized.channel.value,
            should_escalate=False,
            ticket_id=context.ticket_id,
            conversation_id=context.conversation_id
        )
    
    def _generate_escalation_response(self, context: AgentContext,
                                       escalation: EscalationDecision,
                                       sentiment: SentimentResult) -> AgentResponse:
        """Generate an escalation response."""
        template = self.escalation_analyzer.get_escalation_template(escalation.reason)
        
        request = self.response_generator._create_request(
            channel=Channel(context.channel),
            customer_name=context.customer_name,
            content=template,
            ticket_id=context.ticket_id,
            is_escalation=True,
            escalation_reason=escalation.reason.value
        )
        
        generated = self.response_generator.generate(request)
        
        # Update ticket status
        if context.ticket_id in self.tickets:
            self.tickets[context.ticket_id]["status"] = "escalated"
            self.tickets[context.ticket_id]["escalation_reason"] = escalation.reason.value
        
        return AgentResponse(
            response=generated.content,
            channel=context.channel,
            should_escalate=True,
            escalation_reason=escalation.reason.value,
            sentiment=sentiment,
            ticket_id=context.ticket_id,
            conversation_id=context.conversation_id
        )
    
    def _generate_knowledge_response(self, context: AgentContext,
                                      search_result: SearchResponse,
                                      sentiment: SentimentResult,
                                      normalized: NormalizedMessage) -> AgentResponse:
        """Generate a response from knowledge base results."""
        # Format knowledge results
        knowledge_content = self.knowledge_base.format_results(search_result)
        
        # Create helpful response
        response_content = self._create_helpful_answer(
            query=normalized.content,
            knowledge=knowledge_content,
            sentiment=sentiment
        )
        
        request = self.response_generator._create_request(
            channel=Channel(context.channel),
            customer_name=context.customer_name,
            content=response_content,
            ticket_id=context.ticket_id
        )
        
        generated = self.response_generator.generate(request)
        
        # Update ticket status
        if context.ticket_id in self.tickets:
            self.tickets[context.ticket_id]["status"] = "resolved"
        
        return AgentResponse(
            response=generated.content,
            channel=context.channel,
            should_escalate=False,
            sentiment=sentiment,
            ticket_id=context.ticket_id,
            conversation_id=context.conversation_id,
            metadata={"knowledge_found": True, "search_query": search_result.query}
        )
    
    def _generate_fallback_response(self, context: AgentContext,
                                     sentiment: SentimentResult) -> AgentResponse:
        """Generate a fallback response when no knowledge is found."""
        response_text = """I'm unable to find specific information about your question in our documentation. Let me connect you with a technical specialist who can provide accurate guidance."""
        
        request = self.response_generator._create_request(
            channel=Channel(context.channel),
            customer_name=context.customer_name,
            content=response_text,
            ticket_id=context.ticket_id,
            is_escalation=True,
            escalation_reason="no_knowledge_base_match"
        )
        
        generated = self.response_generator.generate(request)
        
        return AgentResponse(
            response=generated.content,
            channel=context.channel,
            should_escalate=True,
            escalation_reason="no_knowledge_base_match",
            sentiment=sentiment,
            ticket_id=context.ticket_id,
            conversation_id=context.conversation_id
        )
    
    def _create_helpful_answer(self, query: str, knowledge: str, 
                                sentiment: SentimentResult) -> str:
        """Create a helpful answer from knowledge results."""
        # Add empathetic opening based on sentiment
        if sentiment.label == "very_negative":
            opening = "I understand this is frustrating, and I apologize for the inconvenience. Let me help you with that.\n\n"
        elif sentiment.label == "negative":
            opening = "I understand your concern. Let me help you with that.\n\n"
        else:
            opening = "I'd be happy to help you with that.\n\n"
        
        return opening + knowledge
    
    def _store_conversation(self, context: AgentContext, 
                            customer_message: str, agent_response: str):
        """Store conversation for history."""
        if context.customer_id not in self.conversations:
            self.conversations[context.customer_id] = []
        
        self.conversations[context.customer_id].append({
            "customer": customer_message,
            "agent": agent_response,
            "ticket_id": context.ticket_id
        })
    
    def get_ticket(self, ticket_id: str) -> Optional[Dict]:
        """Get ticket by ID."""
        return self.tickets.get(ticket_id)
    
    def get_customer_history(self, customer_id: str) -> List[Dict]:
        """Get conversation history for a customer."""
        return self.conversations.get(customer_id, [])


# Add helper method to ResponseGenerator for creating requests
def _create_request(self, channel: Channel, customer_name: str = None,
                    content: str = "", ticket_id: str = None,
                    is_escalation: bool = False, escalation_reason: str = None):
    """Create a ResponseRequest."""
    from .response_generator import ResponseRequest
    return ResponseRequest(
        channel=channel,
        customer_name=customer_name,
        content=content,
        ticket_id=ticket_id,
        is_escalation=is_escalation,
        escalation_reason=escalation_reason
    )


# Monkey-patch the helper method
ResponseGenerator._create_request = _create_request


# Convenience function
def process_customer_message(raw_message: Dict[str, Any]) -> AgentResponse:
    """
    Convenience function to process a customer message.
    
    Args:
        raw_message: Raw message dictionary
        
    Returns:
        AgentResponse: Agent's response
    """
    agent = CustomerSuccessAgent()
    return agent.process_message(raw_message)


# CLI interface for testing
if __name__ == "__main__":
    print("=" * 60)
    print("Customer Success FTE - Prototype")
    print("=" * 60)
    print()
    
    agent = CustomerSuccessAgent()
    
    # Test with sample messages
    test_messages = [
        {
            "channel": "email",
            "customer_email": "test@example.com",
            "customer_name": "Test User",
            "subject": "How to get API key?",
            "content": "Hi, I just signed up and I'm trying to make my first API call. Where do I find my API key?",
            "priority": "medium"
        },
        {
            "channel": "whatsapp",
            "customer_phone": "+14155551234",
            "content": "hey my tests are timing out. how do i increase timeout?",
            "priority": "high"
        },
        {
            "channel": "email",
            "customer_email": "pricing@example.com",
            "subject": "Pricing question",
            "content": "How much does the enterprise plan cost? Do you offer volume discounts?",
            "priority": "high"
        },
        {
            "channel": "whatsapp",
            "customer_phone": "+14155559876",
            "content": "This is RIDICULOUS! Your API has been down for 2 hours!",
            "priority": "urgent"
        }
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n{'='*60}")
        print(f"Test Message {i}")
        print(f"{'='*60}")
        print(f"Channel: {message['channel']}")
        print(f"Content: {message.get('content', '')[:100]}...")
        print()
        
        response = agent.process_message(message)
        
        print(f"Response ({response.channel}):")
        print(f"{'-'*40}")
        print(response.response[:500] + "..." if len(response.response) > 500 else response.response)
        print()
        print(f"Should Escalate: {response.should_escalate}")
        if response.escalation_reason:
            print(f"Escalation Reason: {response.escalation_reason}")
        if response.sentiment:
            print(f"Sentiment: {response.sentiment.label} ({response.sentiment.score})")
        print(f"Ticket ID: {response.ticket_id}")
