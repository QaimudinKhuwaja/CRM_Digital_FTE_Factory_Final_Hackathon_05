"""
Memory and State Management Module

Provides persistent storage and retrieval for:
- Customer profiles (unified across channels)
- Conversation history
- Ticket lifecycle
- Cross-channel identity resolution

This module uses in-memory storage for the prototype.
Production will use PostgreSQL.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
import uuid
import json


class TicketStatus(Enum):
    """Ticket lifecycle statuses."""
    OPEN = "open"
    PROCESSING = "processing"
    WAITING_CUSTOMER = "waiting_customer"
    ESCALATED = "escalated"
    RESOLVED = "resolved"
    CLOSED = "closed"


class ConversationStatus(Enum):
    """Conversation statuses."""
    ACTIVE = "active"
    IDLE = "idle"
    RESOLVED = "resolved"
    ESCALATED = "escalated"


@dataclass
class CustomerProfile:
    """
    Unified customer profile across all channels.
    
    Attributes:
        id: Unique customer identifier (UUID)
        primary_email: Primary email address
        primary_phone: Primary phone number
        name: Customer name
        created_at: Profile creation timestamp
        metadata: Additional customer data (company, plan, etc.)
        identifiers: All known identifiers (emails, phones)
        total_conversations: Total conversation count
        total_tickets: Total ticket count
        last_contacted: Last interaction timestamp
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    primary_email: Optional[str] = None
    primary_phone: Optional[str] = None
    name: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    identifiers: List[Dict[str, str]] = field(default_factory=list)
    total_conversations: int = 0
    total_tickets: int = 0
    last_contacted: Optional[datetime] = None
    
    def add_identifier(self, identifier_type: str, value: str):
        """Add a new identifier (email, phone, etc.)."""
        identifier = {
            "type": identifier_type,
            "value": value.lower() if identifier_type == "email" else value,
            "verified": False,
            "added_at": datetime.utcnow().isoformat()
        }
        # Avoid duplicates
        if not any(i["value"] == identifier["value"] for i in self.identifiers):
            self.identifiers.append(identifier)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "primary_email": self.primary_email,
            "primary_phone": self.primary_phone,
            "name": self.name,
            "created_at": self.created_at.isoformat(),
            "metadata": self.metadata,
            "identifiers": self.identifiers,
            "total_conversations": self.total_conversations,
            "total_tickets": self.total_tickets,
            "last_contacted": self.last_contacted.isoformat() if self.last_contacted else None
        }


@dataclass
class Message:
    """
    Individual message in a conversation.
    
    Attributes:
        id: Message identifier
        conversation_id: Parent conversation ID
        channel: Source channel (email, whatsapp, web_form)
        direction: inbound (customer) or outbound (agent)
        role: customer, agent, or system
        content: Message content
        created_at: Message timestamp
        sentiment_score: Sentiment analysis score
        metadata: Additional data (tool calls, latency, etc.)
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    conversation_id: str = None
    channel: str = "web_form"
    direction: str = "inbound"
    role: str = "customer"
    content: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
    sentiment_score: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "channel": self.channel,
            "direction": self.direction,
            "role": self.role,
            "content": self.content,
            "created_at": self.created_at.isoformat(),
            "sentiment_score": self.sentiment_score,
            "metadata": self.metadata
        }


@dataclass
class Conversation:
    """
    A conversation thread with a customer.
    
    Attributes:
        id: Conversation identifier
        customer_id: Associated customer ID
        initial_channel: Channel where conversation started
        current_channel: Current channel (may change if customer switches)
        status: Conversation status
        started_at: Conversation start time
        ended_at: Conversation end time (if resolved)
        messages: All messages in conversation
        sentiment_trend: List of sentiment scores over time
        topics: Topics discussed
        resolution_type: How conversation was resolved
        escalated_to: Human agent ID (if escalated)
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    customer_id: str = None
    initial_channel: str = "web_form"
    current_channel: str = "web_form"
    status: ConversationStatus = ConversationStatus.ACTIVE
    started_at: datetime = field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None
    messages: List[Message] = field(default_factory=list)
    sentiment_trend: List[float] = field(default_factory=list)
    topics: List[str] = field(default_factory=list)
    resolution_type: Optional[str] = None
    escalated_to: Optional[str] = None
    
    def add_message(self, message: Message):
        """Add a message to the conversation."""
        self.messages.append(message)
        if message.sentiment_score is not None:
            self.sentiment_trend.append(message.sentiment_score)
    
    def get_recent_messages(self, limit: int = 10) -> List[Message]:
        """Get most recent messages."""
        return self.messages[-limit:]
    
    def get_full_history(self) -> List[Dict[str, Any]]:
        """Get full conversation history as list of dicts."""
        history = []
        for msg in self.messages:
            history.append({
                "role": msg.role,
                "content": msg.content,
                "channel": msg.channel,
                "timestamp": msg.created_at.isoformat()
            })
        return history
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "initial_channel": self.initial_channel,
            "current_channel": self.current_channel,
            "status": self.status.value,
            "started_at": self.started_at.isoformat(),
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "message_count": len(self.messages),
            "sentiment_trend": self.sentiment_trend,
            "topics": self.topics,
            "resolution_type": self.resolution_type,
            "escalated_to": self.escalated_to
        }


@dataclass
class Ticket:
    """
    Support ticket for tracking customer issues.
    
    Attributes:
        id: Ticket identifier
        conversation_id: Associated conversation ID
        customer_id: Associated customer ID
        source_channel: Channel where ticket originated
        category: Ticket category (technical, billing, etc.)
        priority: Priority level (low, medium, high, urgent, critical)
        status: Ticket status
        subject: Ticket subject
        description: Initial problem description
        created_at: Ticket creation time
        resolved_at: Resolution time
        resolution_notes: Resolution summary
        escalation_reason: Reason for escalation (if any)
        assigned_to: Assigned human agent (if escalated)
        metadata: Additional ticket data
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    conversation_id: str = None
    customer_id: str = None
    source_channel: str = "web_form"
    category: str = "general"
    priority: str = "medium"
    status: TicketStatus = TicketStatus.OPEN
    subject: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    resolution_notes: Optional[str] = None
    escalation_reason: Optional[str] = None
    assigned_to: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def resolve(self, notes: str = ""):
        """Mark ticket as resolved."""
        self.status = TicketStatus.RESOLVED
        self.resolved_at = datetime.utcnow()
        self.resolution_notes = notes
    
    def escalate(self, reason: str, assigned_to: str = None):
        """Mark ticket as escalated."""
        self.status = TicketStatus.ESCALATED
        self.escalation_reason = reason
        self.assigned_to = assigned_to
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "customer_id": self.customer_id,
            "source_channel": self.source_channel,
            "category": self.category,
            "priority": self.priority,
            "status": self.status.value,
            "subject": self.subject,
            "created_at": self.created_at.isoformat(),
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "resolution_notes": self.resolution_notes,
            "escalation_reason": self.escalation_reason,
            "assigned_to": self.assigned_to,
            "metadata": self.metadata
        }


class MemoryManager:
    """
    Manages all memory and state for the Customer Success FTE.
    
    This is a prototype implementation using in-memory storage.
    Production will use PostgreSQL with the schema defined in Step 2.
    
    Features:
    - Customer profile management
    - Cross-channel identity resolution
    - Conversation history tracking
    - Ticket lifecycle management
    - Sentiment trend tracking
    """
    
    def __init__(self):
        """Initialize the memory manager."""
        # In-memory storage (prototype only)
        self.customers: Dict[str, CustomerProfile] = {}
        self.conversations: Dict[str, Conversation] = {}
        self.tickets: Dict[str, Ticket] = {}
        
        # Indexes for fast lookups
        self.email_index: Dict[str, str] = {}  # email -> customer_id
        self.phone_index: Dict[str, str] = {}  # phone -> customer_id
        self.customer_conversations: Dict[str, List[str]] = {}  # customer_id -> conversation_ids
        self.customer_tickets: Dict[str, List[str]] = {}  # customer_id -> ticket_ids
    
    def resolve_customer(self, email: str = None, phone: str = None) -> Optional[CustomerProfile]:
        """
        Resolve customer identity from email or phone.
        
        Implements cross-channel identity resolution:
        - First checks direct index lookup
        - Then checks all known identifiers
        - Returns unified customer profile
        
        Args:
            email: Customer email address
            phone: Customer phone number
            
        Returns:
            CustomerProfile if found, None otherwise
        """
        customer_id = None
        
        # Try email lookup
        if email:
            email_lower = email.lower().strip()
            customer_id = self.email_index.get(email_lower)
            
            # Also check all identifiers
            if not customer_id:
                for cid, profile in self.customers.items():
                    for identifier in profile.identifiers:
                        if identifier["type"] == "email" and identifier["value"] == email_lower:
                            customer_id = cid
                            break
                    if customer_id:
                        break
        
        # Try phone lookup
        if not customer_id and phone:
            phone_clean = self._clean_phone(phone)
            customer_id = self.phone_index.get(phone_clean)
            
            # Also check all identifiers
            if not customer_id:
                for cid, profile in self.customers.items():
                    for identifier in profile.identifiers:
                        if identifier["type"] == "phone" and identifier["value"] == phone_clean:
                            customer_id = cid
                            break
                    if customer_id:
                        break
        
        if customer_id:
            return self.customers.get(customer_id)
        return None
    
    def create_customer(self, email: str = None, phone: str = None, 
                       name: str = None, metadata: Dict = None) -> CustomerProfile:
        """
        Create a new customer profile.
        
        Args:
            email: Customer email
            phone: Customer phone
            name: Customer name
            metadata: Additional customer data
            
        Returns:
            CustomerProfile: Newly created profile
        """
        profile = CustomerProfile(
            primary_email=email,
            primary_phone=phone,
            name=name,
            metadata=metadata or {}
        )
        
        # Add identifiers
        if email:
            profile.add_identifier("email", email)
            self.email_index[email.lower()] = profile.id
        if phone:
            phone_clean = self._clean_phone(phone)
            profile.add_identifier("phone", phone_clean)
            self.phone_index[phone_clean] = profile.id
        
        # Store profile
        self.customers[profile.id] = profile
        self.customer_conversations[profile.id] = []
        self.customer_tickets[profile.id] = []
        
        return profile
    
    def get_or_create_customer(self, email: str = None, phone: str = None,
                                name: str = None) -> CustomerProfile:
        """
        Get existing customer or create new one.
        
        This is the main entry point for customer resolution.
        
        Args:
            email: Customer email
            phone: Customer phone
            name: Customer name
            
        Returns:
            CustomerProfile: Existing or new profile
        """
        # Try to resolve existing customer
        customer = self.resolve_customer(email, phone)
        
        if customer:
            # Update name if provided and not set
            if name and not customer.name:
                customer.name = name
            return customer
        
        # Create new customer
        return self.create_customer(email=email, phone=phone, name=name)
    
    def create_conversation(self, customer_id: str, channel: str) -> Conversation:
        """
        Create a new conversation for a customer.
        
        Args:
            customer_id: Customer identifier
            channel: Source channel
            
        Returns:
            Conversation: New conversation
        """
        conversation = Conversation(
            customer_id=customer_id,
            initial_channel=channel,
            current_channel=channel
        )
        
        # Store conversation
        self.conversations[conversation.id] = conversation
        
        # Update customer index
        if customer_id not in self.customer_conversations:
            self.customer_conversations[customer_id] = []
        self.customer_conversations[customer_id].append(conversation.id)
        
        # Update customer stats
        if customer_id in self.customers:
            self.customers[customer_id].total_conversations += 1
        
        return conversation
    
    def get_active_conversation(self, customer_id: str, 
                                 channel: str = None) -> Optional[Conversation]:
        """
        Get active conversation for a customer.
        
        Returns the most recent active conversation within 24 hours.
        
        Args:
            customer_id: Customer identifier
            channel: Optional channel filter
            
        Returns:
            Conversation if found, None otherwise
        """
        conv_ids = self.customer_conversations.get(customer_id, [])
        
        active_conversations = []
        for cid in conv_ids:
            conv = self.conversations.get(cid)
            if conv and conv.status == ConversationStatus.ACTIVE:
                # Check if within 24 hours
                age = datetime.utcnow() - conv.started_at
                if age.total_seconds() < 86400:  # 24 hours
                    if channel is None or conv.current_channel == channel:
                        active_conversations.append(conv)
        
        if active_conversations:
            # Return most recent
            return max(active_conversations, key=lambda c: c.started_at)
        return None
    
    def create_ticket(self, customer_id: str, conversation_id: str,
                      channel: str, category: str = "general",
                      priority: str = "medium", subject: str = None,
                      description: str = None) -> Ticket:
        """
        Create a new support ticket.
        
        Args:
            customer_id: Customer identifier
            conversation_id: Associated conversation
            channel: Source channel
            category: Ticket category
            priority: Priority level
            subject: Ticket subject
            description: Problem description
            
        Returns:
            Ticket: New ticket
        """
        ticket = Ticket(
            customer_id=customer_id,
            conversation_id=conversation_id,
            source_channel=channel,
            category=category,
            priority=priority,
            subject=subject,
            description=description
        )
        
        # Store ticket
        self.tickets[ticket.id] = ticket
        
        # Update customer index
        if customer_id not in self.customer_tickets:
            self.customer_tickets[customer_id] = []
        self.customer_tickets[customer_id].append(ticket.id)
        
        # Update customer stats
        if customer_id in self.customers:
            self.customers[customer_id].total_tickets += 1
        
        return ticket
    
    def get_customer_history(self, customer_id: str, 
                             limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get customer's conversation history across all channels.
        
        Args:
            customer_id: Customer identifier
            limit: Maximum conversations to return
            
        Returns:
            List of conversation summaries with messages
        """
        conv_ids = self.customer_conversations.get(customer_id, [])
        
        # Get conversations sorted by start date (most recent first)
        conversations = []
        for cid in conv_ids:
            conv = self.conversations.get(cid)
            if conv:
                conversations.append(conv)
        
        conversations.sort(key=lambda c: c.started_at, reverse=True)
        
        # Build history
        history = []
        for conv in conversations[:limit]:
            history.append({
                "conversation_id": conv.id,
                "channel": conv.initial_channel,
                "started_at": conv.started_at.isoformat(),
                "status": conv.status.value,
                "message_count": len(conv.messages),
                "messages": conv.get_full_history()[-10:],  # Last 10 messages
                "sentiment_trend": conv.sentiment_trend[-5:],  # Last 5 sentiments
                "topics": conv.topics
            })
        
        return history
    
    def get_customer_tickets(self, customer_id: str, 
                             status: str = None) -> List[Ticket]:
        """
        Get customer's tickets.
        
        Args:
            customer_id: Customer identifier
            status: Optional status filter
            
        Returns:
            List of tickets
        """
        ticket_ids = self.customer_tickets.get(customer_id, [])
        
        tickets = []
        for tid in ticket_ids:
            ticket = self.tickets.get(tid)
            if ticket:
                if status is None or ticket.status.value == status:
                    tickets.append(ticket)
        
        tickets.sort(key=lambda t: t.created_at, reverse=True)
        return tickets
    
    def add_message_to_conversation(self, conversation_id: str, message: Message):
        """
        Add a message to a conversation.
        
        Args:
            conversation_id: Conversation identifier
            message: Message to add
        """
        if conversation_id in self.conversations:
            conversation = self.conversations[conversation_id]
            conversation.add_message(message)
            
            # Update conversation channel if message is from different channel
            if message.channel != conversation.current_channel:
                conversation.current_channel = message.channel
            
            # Update customer last contacted
            if conversation.customer_id in self.customers:
                self.customers[conversation.customer_id].last_contacted = message.created_at
    
    def update_conversation_status(self, conversation_id: str, 
                                    status: ConversationStatus,
                                    resolution_type: str = None):
        """
        Update conversation status.
        
        Args:
            conversation_id: Conversation identifier
            status: New status
            resolution_type: Resolution type (if resolved)
        """
        if conversation_id in self.conversations:
            conversation = self.conversations[conversation_id]
            conversation.status = status
            if status == ConversationStatus.RESOLVED:
                conversation.ended_at = datetime.utcnow()
                conversation.resolution_type = resolution_type
            elif status == ConversationStatus.ESCALATED:
                conversation.ended_at = datetime.utcnow()
    
    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        """Get ticket by ID."""
        return self.tickets.get(ticket_id)
    
    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """Get conversation by ID."""
        return self.conversations.get(conversation_id)
    
    def get_customer(self, customer_id: str) -> Optional[CustomerProfile]:
        """Get customer by ID."""
        return self.customers.get(customer_id)
    
    def _clean_phone(self, phone: str) -> str:
        """Clean phone number to standard format."""
        return ''.join(c for c in phone if c.isdigit() or c == '+')
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory manager statistics."""
        return {
            "total_customers": len(self.customers),
            "total_conversations": len(self.conversations),
            "total_tickets": len(self.tickets),
            "email_index_size": len(self.email_index),
            "phone_index_size": len(self.phone_index),
            "active_conversations": sum(
                1 for c in self.conversations.values() 
                if c.status == ConversationStatus.ACTIVE
            ),
            "open_tickets": sum(
                1 for t in self.tickets.values() 
                if t.status == TicketStatus.OPEN
            ),
            "escalated_tickets": sum(
                1 for t in self.tickets.values() 
                if t.status == TicketStatus.ESCALATED
            )
        }
    
    def export_data(self) -> Dict[str, Any]:
        """Export all data for serialization."""
        return {
            "customers": {cid: c.to_dict() for cid, c in self.customers.items()},
            "conversations": {cid: c.to_dict() for cid, c in self.conversations.items()},
            "tickets": {tid: t.to_dict() for tid, t in self.tickets.items()},
            "stats": self.get_stats()
        }


# Singleton instance for easy access
_memory_manager: Optional[MemoryManager] = None


def get_memory_manager() -> MemoryManager:
    """Get or create the singleton memory manager."""
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
    return _memory_manager


def reset_memory_manager():
    """Reset the memory manager (for testing)."""
    global _memory_manager
    _memory_manager = None
