"""
Message Normalizer Module

Normalizes incoming messages from different channels (Email, WhatsApp, Web Form)
into a unified format for processing by the Customer Success FTE.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from enum import Enum
import re


class Channel(Enum):
    """Supported communication channels."""
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    WEB_FORM = "web_form"


class Priority(Enum):
    """Ticket priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"
    CRITICAL = "critical"


@dataclass
class NormalizedMessage:
    """
    Normalized message structure that unifies input from all channels.
    
    Attributes:
        channel: Source channel of the message
        customer_id: Unique customer identifier (email or phone)
        customer_email: Customer's email address (if available)
        customer_phone: Customer's phone number (if available)
        customer_name: Customer's name (if available)
        subject: Message subject (for email/web form)
        content: Message body/content
        category: Message category (technical, billing, etc.)
        priority: Message priority level
        metadata: Additional channel-specific metadata
        original_message: Original raw message for reference
    """
    channel: Channel
    customer_id: str
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_name: Optional[str] = None
    subject: Optional[str] = None
    content: str = ""
    category: str = "general"
    priority: Priority = Priority.MEDIUM
    metadata: Dict[str, Any] = None
    original_message: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class MessageNormalizer:
    """
    Normalizes messages from different channels into a unified format.
    
    Handles channel-specific quirks:
    - Email: Extracts from headers, handles threading
    - WhatsApp: Handles casual language, short messages
    - Web Form: Validates structured data
    """
    
    # Urgency keywords that indicate high priority
    URGENCY_KEYWORDS = [
        'urgent', 'critical', 'emergency', 'asap', 'immediately',
        'right now', 'losing money', 'production down', 'outage'
    ]
    
    # Priority indicators
    CRITICAL_INDICATORS = [
        'losing thousands', 'production api down', 'critical',
        '!!!', 'all caps'  # Will be detected separately
    ]
    
    def normalize(self, raw_message: Dict[str, Any]) -> NormalizedMessage:
        """
        Normalize a raw message from any channel.
        
        Args:
            raw_message: Raw message dictionary from channel handler
            
        Returns:
            NormalizedMessage: Unified message structure
        """
        channel = Channel(raw_message.get('channel', 'web_form'))
        
        # Extract customer identifiers
        customer_email = self._extract_email(raw_message)
        customer_phone = self._extract_phone(raw_message)
        customer_name = raw_message.get('customer_name')
        
        # Determine customer ID (email preferred, fallback to phone)
        customer_id = customer_email or customer_phone or 'unknown'
        
        # Extract and clean content
        content = self._extract_content(raw_message, channel)
        
        # Detect priority from content and metadata
        priority = self._detect_priority(raw_message, content)
        
        # Detect category from content
        category = self._detect_category(content, raw_message)
        
        # Extract subject (email and web form)
        subject = raw_message.get('subject')
        
        return NormalizedMessage(
            channel=channel,
            customer_id=customer_id,
            customer_email=customer_email,
            customer_phone=customer_phone,
            customer_name=customer_name,
            subject=subject,
            content=content,
            category=category,
            priority=priority,
            metadata=raw_message.get('metadata', {}),
            original_message=raw_message
        )
    
    def _extract_email(self, raw_message: Dict[str, Any]) -> Optional[str]:
        """Extract email address from message."""
        # Direct email field
        email = raw_message.get('customer_email')
        if email:
            return email.lower().strip()
        
        # Try to extract from content (for follow-ups)
        content = raw_message.get('content', '') or raw_message.get('message', '')
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', content)
        if email_match:
            return email_match.group(0).lower()
        
        return None
    
    def _extract_phone(self, raw_message: Dict[str, Any]) -> Optional[str]:
        """Extract phone number from message."""
        phone = raw_message.get('customer_phone')
        if phone:
            # Normalize phone format
            return re.sub(r'[^\d+]', '', phone)
        return None
    
    def _extract_content(self, raw_message: Dict[str, Any], channel: Channel) -> str:
        """Extract and clean message content."""
        # Get content from various possible fields
        content = (
            raw_message.get('content') or 
            raw_message.get('message') or 
            ''
        )
        
        # Clean up whitespace
        content = ' '.join(content.split())
        
        # Channel-specific preprocessing
        if channel == Channel.WHATSAPP:
            # WhatsApp: preserve casual style but clean up
            content = self._preprocess_whatsapp(content)
        elif channel == Channel.EMAIL:
            # Email: remove signatures and quoted text
            content = self._preprocess_email(content)
        
        return content.strip()
    
    def _preprocess_whatsapp(self, content: str) -> str:
        """Preprocess WhatsApp messages."""
        # WhatsApp messages are already clean, just normalize spacing
        return content
    
    def _preprocess_email(self, content: str) -> str:
        """Preprocess email messages - remove signatures and quotes."""
        # Remove common signature patterns
        signature_patterns = [
            r'\n--\s*$',  # Standard signature delimiter
            r'\nBest regards,?.*$',
            r'\nThanks,?.*$',
            r'\nRegards,?.*$',
            r'\nSincerely,?.*$',
        ]
        
        for pattern in signature_patterns:
            content = re.sub(pattern, '', content, flags=re.IGNORECASE | re.DOTALL)
        
        # Remove quoted replies (lines starting with >)
        lines = content.split('\n')
        clean_lines = [line for line in lines if not line.strip().startswith('>')]
        content = '\n'.join(clean_lines)
        
        return content
    
    def _detect_priority(self, raw_message: Dict[str, Any], content: str) -> Priority:
        """Detect message priority from content and metadata."""
        # Check explicit priority in metadata
        explicit_priority = raw_message.get('priority')
        if explicit_priority:
            try:
                return Priority(explicit_priority.lower())
            except ValueError:
                pass
        
        # Check for critical indicators
        content_lower = content.lower()
        
        # Critical: production down, losing money
        for indicator in self.CRITICAL_INDICATORS:
            if indicator.lower() in content_lower:
                return Priority.CRITICAL
        
        # Check for ALL CAPS (urgency indicator)
        if content.isupper() and len(content) > 10:
            return Priority.URGENT
        
        # Check for multiple exclamation marks
        if content.count('!!!') > 0 or content.count('!!') > 0:
            return Priority.URGENT
        
        # Check urgency keywords
        for keyword in self.URGENCY_KEYWORDS:
            if keyword in content_lower:
                return Priority.URGENT
        
        # Check for explicit high priority indicators
        high_priority_keywords = ['broken', 'not working', 'failed', 'error', 'down']
        for keyword in high_priority_keywords:
            if keyword in content_lower:
                return Priority.HIGH
        
        return Priority.MEDIUM
    
    def _detect_category(self, content: str, raw_message: Dict[str, Any]) -> str:
        """Detect message category from content."""
        # Check explicit category
        explicit_category = raw_message.get('category')
        if explicit_category:
            return explicit_category.lower()
        
        content_lower = content.lower()
        
        # Pricing keywords (must escalate)
        pricing_keywords = [
            'pricing', 'price', 'cost', 'how much', 'discount', 'coupon',
            'enterprise plan', 'volume discount', 'startup discount',
            'education discount', 'billing', 'charged', 'refund'
        ]
        for keyword in pricing_keywords:
            if keyword in content_lower:
                return 'pricing'
        
        # Legal keywords (must escalate)
        legal_keywords = [
            'lawyer', 'attorney', 'legal', 'sue', 'lawsuit',
            'compliance', 'soc2', 'gdpr', 'data residency'
        ]
        for keyword in legal_keywords:
            if keyword in content_lower:
                return 'legal'
        
        # Security keywords
        security_keywords = [
            'security', 'encryption', 'data encryption', 'soc2',
            'compliance', 'data residency'
        ]
        for keyword in security_keywords:
            if keyword in content_lower:
                return 'security'
        
        # Technical keywords
        technical_keywords = [
            'api', 'authentication', 'api key', 'timeout', 'error',
            'import', 'export', 'webhook', 'integration', 'test',
            'monitor', 'alert', 'ssl', 'certificate'
        ]
        for keyword in technical_keywords:
            if keyword in content_lower:
                return 'technical'
        
        # Account keywords
        account_keywords = [
            'password', 'reset', 'login', 'account', '2fa', 
            'delete account', 'close account'
        ]
        for keyword in account_keywords:
            if keyword in content_lower:
                return 'account'
        
        # Competitor keywords (must escalate)
        competitor_keywords = ['postman', 'insomnia', 'swaggerhub', 'vs', 'versus', 'compare']
        for keyword in competitor_keywords:
            if keyword in content_lower:
                return 'competitor'
        
        # Human request (must escalate)
        human_keywords = ['human', 'agent', 'representative', 'person', 'live support']
        for keyword in human_keywords:
            if keyword in content_lower:
                return 'escalation_request'
        
        return 'general'
    
    def is_empty_message(self, normalized: NormalizedMessage) -> bool:
        """Check if message is empty or too short to process."""
        if not normalized.content:
            return True
        if len(normalized.content.strip()) < 3:
            return True
        return False
    
    def needs_clarification(self, normalized: NormalizedMessage) -> bool:
        """Check if message needs clarification (too vague)."""
        if self.is_empty_message(normalized):
            return True
        
        # Check for messages without clear intent
        vague_patterns = [
            r'^hello$',
            r'^hi$',
            r'^help$',
            r'^\?$',
            r'^test$',
        ]
        
        content_lower = normalized.content.lower().strip()
        for pattern in vague_patterns:
            if re.match(pattern, content_lower):
                return True
        
        return False


# Convenience function for quick normalization
def normalize_message(raw_message: Dict[str, Any]) -> NormalizedMessage:
    """
    Convenience function to normalize a message.
    
    Args:
        raw_message: Raw message dictionary
        
    Returns:
        NormalizedMessage: Unified message structure
    """
    normalizer = MessageNormalizer()
    return normalizer.normalize(raw_message)
