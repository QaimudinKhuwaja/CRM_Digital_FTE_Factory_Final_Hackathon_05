"""
Escalation Decision Module

Determines when a customer issue should be escalated to human support
based on content analysis, sentiment, and business rules.
"""

from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from enum import Enum
import re


class EscalationReason(Enum):
    """Standard escalation reasons."""
    PRICING_INQUIRY = "pricing_inquiry"
    BILLING_DISPUTE = "billing_dispute"
    BILLING_REFUND = "billing_refund_request"
    LEGAL_THREAT = "legal_threat"
    LEGAL_INQUIRY = "legal_inquiry"
    SECURITY_ENTERPRISE = "security_enterprise_inquiry"
    ANGRY_CUSTOMER = "angry_customer"
    CUSTOMER_REQUESTED_HUMAN = "customer_requested_human"
    ACCOUNT_DELETION = "account_deletion_gdpr"
    RATE_LIMIT_INCREASE = "rate_limit_increase_request"
    COMPETITOR_COMPARISON = "competitor_comparison"
    PRODUCTION_EMERGENCY = "production_emergency"
    BUSINESS_PARTNERSHIP = "business_partnership"
    NO_KNOWLEDGE_MATCH = "no_knowledge_base_match"
    COMPLEX_TECHNICAL = "complex_technical_issue"
    FEATURE_REQUEST = "feature_request"


class EscalationPriority(Enum):
    """Escalation priority levels."""
    CRITICAL = "critical"  # 15 minute response
    URGENT = "urgent"      # 2 hour response
    HIGH = "high"          # 4 hour response
    NORMAL = "normal"      # 24 hour response
    LOW = "low"            # 48 hour response


@dataclass
class EscalationDecision:
    """
    Result of escalation analysis.
    
    Attributes:
        should_escalate: Whether escalation is required
        reason: Escalation reason (if applicable)
        priority: Escalation priority level
        confidence: Confidence score (0-1)
        explanation: Human-readable explanation
    """
    should_escalate: bool
    reason: Optional[EscalationReason] = None
    priority: EscalationPriority = EscalationPriority.NORMAL
    confidence: float = 0.0
    explanation: str = ""


class EscalationAnalyzer:
    """
    Analyzes messages to determine if escalation is needed.
    """
    
    # Pricing keywords (must escalate)
    PRICING_KEYWORDS = [
        'pricing', 'price', 'cost', 'how much', 'discount', 'coupon',
        'promo code', 'enterprise plan', 'volume discount', 'startup discount',
        'education discount', 'compare plans', 'plan differences', 'upgrade cost'
    ]
    
    # Billing keywords (must escalate)
    BILLING_KEYWORDS = [
        'refund', 'money back', 'chargeback', 'duplicate charge', 'charged twice',
        'wrong charge', 'unauthorized charge', 'cancel subscription', 'stop billing',
        'transaction id', 'billing issue', 'overcharged'
    ]
    
    # Legal keywords (must escalate)
    LEGAL_KEYWORDS = [
        'lawyer', 'attorney', 'legal', 'sue', 'lawsuit', 'legal action',
        'compliance', 'soc2', 'gdpr', 'data residency', 'data sovereignty',
        'terms of service', 'contract', 'subpoena', 'court order', 'legal notice'
    ]
    
    # Security/Enterprise keywords (must escalate)
    SECURITY_KEYWORDS = [
        'security documentation', 'security practices', 'encryption', 'data encryption',
        'enterprise purchase', 'enterprise sale', 'dedicated support', 'sla',
        'custom integration', 'custom development', 'data residency'
    ]
    
    # Human request keywords (must escalate)
    HUMAN_KEYWORDS = [
        'human', 'person', 'representative', 'real agent', 'live support',
        'talk to someone', 'speak with', 'bot is useless', 'ai is not helping'
    ]
    
    # Account deletion keywords (must escalate)
    ACCOUNT_DELETION_KEYWORDS = [
        'delete account', 'close account', 'remove my data', 'erase data',
        'right to be forgotten', 'data export', 'download my data'
    ]
    
    # Competitor names (must escalate)
    COMPETITOR_NAMES = [
        'postman', 'insomnia', 'swaggerhub', 'apigee', 'mulesoft',
        'paw', 'hoppscotch', 'katalon'
    ]
    
    # Anger indicators
    ANGER_INDICATORS = [
        'ridiculous', 'unacceptable', 'terrible', 'worst', 'horrible',
        'useless', 'garbage', 'waste of money', 'scam', 'fraud'
    ]
    
    # Production emergency indicators
    EMERGENCY_INDICATORS = [
        'production down', 'production api down', 'losing money', 'losing customers',
        'critical', 'emergency', 'outage', 'completely down', 'all failing'
    ]
    
    # Rate limit keywords
    RATE_LIMIT_KEYWORDS = [
        'rate limit', 'quota exceeded', 'increase limit', 'higher limit',
        'api calls limit', 'request limit', 'throttled'
    ]
    
    # Partnership keywords
    PARTNERSHIP_KEYWORDS = [
        'partnership', 'partner', 'business development', 'integration partner',
        'reseller', 'distribution'
    ]
    
    def __init__(self):
        """Initialize the escalation analyzer."""
        self.escalation_history = []
    
    def analyze(self, content: str, category: str = None, 
                sentiment_score: float = None, search_attempts: int = 0) -> EscalationDecision:
        """
        Analyze a message to determine if escalation is needed.
        
        Args:
            content: Message content
            category: Message category (optional)
            sentiment_score: Pre-computed sentiment score (optional)
            search_attempts: Number of failed knowledge base searches
            
        Returns:
            EscalationDecision: Escalation analysis result
        """
        content_lower = content.lower()
        
        # Check for mandatory escalation triggers
        result = self._check_mandatory_escalation(content_lower, category)
        
        if result:
            return result
        
        # Check sentiment-based escalation
        if sentiment_score is not None and sentiment_score < 0.3:
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.ANGRY_CUSTOMER,
                priority=EscalationPriority.URGENT,
                confidence=0.9,
                explanation="Negative sentiment detected. Customer appears frustrated or angry."
            )
        
        # Check for knowledge base failure
        if search_attempts >= 2:
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.NO_KNOWLEDGE_MATCH,
                priority=EscalationPriority.NORMAL,
                confidence=0.8,
                explanation="Unable to find relevant information after multiple search attempts."
            )
        
        # Check for feature requests (if not in docs)
        if self._is_feature_request(content_lower):
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.FEATURE_REQUEST,
                priority=EscalationPriority.LOW,
                confidence=0.7,
                explanation="Feature request detected. Forwarding to product team."
            )
        
        # No escalation needed
        return EscalationDecision(
            should_escalate=False,
            confidence=0.95,
            explanation="No escalation triggers detected. Can handle automatically."
        )
    
    def _check_mandatory_escalation(self, content: str, category: str) -> Optional[EscalationDecision]:
        """Check for mandatory escalation triggers."""
        
        # Pricing inquiries
        if category == 'pricing' or self._contains_keywords(content, self.PRICING_KEYWORDS):
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.PRICING_INQUIRY,
                priority=EscalationPriority.NORMAL,
                confidence=0.95,
                explanation="Pricing inquiry detected. Escalating to sales team."
            )
        
        # Billing disputes/refunds
        if category == 'billing' or self._contains_keywords(content, self.BILLING_KEYWORDS):
            if any(word in content for word in ['refund', 'chargeback', 'duplicate']):
                return EscalationDecision(
                    should_escalate=True,
                    reason=EscalationReason.BILLING_REFUND,
                    priority=EscalationPriority.URGENT,
                    confidence=0.95,
                    explanation="Billing dispute or refund request. Escalating to billing team."
                )
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.BILLING_DISPUTE,
                priority=EscalationPriority.NORMAL,
                confidence=0.9,
                explanation="Billing inquiry detected. Escalating to billing team."
            )
        
        # Legal threats/inquiries
        if category == 'legal' or self._contains_keywords(content, self.LEGAL_KEYWORDS):
            if any(word in content for word in ['sue', 'lawsuit', 'legal action', 'lawyer']):
                return EscalationDecision(
                    should_escalate=True,
                    reason=EscalationReason.LEGAL_THREAT,
                    priority=EscalationPriority.URGENT,
                    confidence=0.95,
                    explanation="Legal threat detected. Escalating to legal team immediately."
                )
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.LEGAL_INQUIRY,
                priority=EscalationPriority.HIGH,
                confidence=0.9,
                explanation="Legal/compliance inquiry detected. Escalating to legal team."
            )
        
        # Security/Enterprise inquiries
        if category == 'security' or self._contains_keywords(content, self.SECURITY_KEYWORDS):
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.SECURITY_ENTERPRISE,
                priority=EscalationPriority.HIGH,
                confidence=0.9,
                explanation="Security or enterprise inquiry detected. Escalating to enterprise team."
            )
        
        # Human agent requests
        if category == 'escalation_request' or self._contains_keywords(content, self.HUMAN_KEYWORDS):
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.CUSTOMER_REQUESTED_HUMAN,
                priority=EscalationPriority.HIGH,
                confidence=0.95,
                explanation="Customer explicitly requested human agent. Escalating immediately."
            )
        
        # Account deletion/GDPR
        if self._contains_keywords(content, self.ACCOUNT_DELETION_KEYWORDS):
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.ACCOUNT_DELETION,
                priority=EscalationPriority.NORMAL,
                confidence=0.95,
                explanation="Account deletion or GDPR request detected. Escalating to data protection team."
            )
        
        # Competitor comparisons
        if category == 'competitor' or self._contains_any_competitor(content):
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.COMPETITOR_COMPARISON,
                priority=EscalationPriority.NORMAL,
                confidence=0.95,
                explanation="Competitor comparison detected. Escalating to product specialist."
            )
        
        # Production emergencies
        if self._contains_keywords(content, self.EMERGENCY_INDICATORS):
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.PRODUCTION_EMERGENCY,
                priority=EscalationPriority.CRITICAL,
                confidence=0.9,
                explanation="Production emergency detected. Escalating to on-call engineering immediately."
            )
        
        # Rate limit increase requests
        if self._contains_keywords(content, self.RATE_LIMIT_KEYWORDS):
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.RATE_LIMIT_INCREASE,
                priority=EscalationPriority.NORMAL,
                confidence=0.9,
                explanation="Rate limit increase request. Escalating to infrastructure team."
            )
        
        # Partnership inquiries
        if self._contains_keywords(content, self.PARTNERSHIP_KEYWORDS):
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.BUSINESS_PARTNERSHIP,
                priority=EscalationPriority.NORMAL,
                confidence=0.9,
                explanation="Partnership inquiry detected. Escalating to business development."
            )
        
        # Angry customer (based on language)
        if self._contains_keywords(content, self.ANGER_INDICATORS):
            # Check for ALL CAPS (additional anger indicator)
            has_caps = self._is_all_caps(content)
            priority = EscalationPriority.URGENT if has_caps else EscalationPriority.HIGH
            return EscalationDecision(
                should_escalate=True,
                reason=EscalationReason.ANGRY_CUSTOMER,
                priority=priority,
                confidence=0.85,
                explanation="Angry language detected. Escalating for customer recovery."
            )
        
        return None
    
    def _contains_keywords(self, content: str, keywords: List[str]) -> bool:
        """Check if content contains any of the keywords."""
        return any(keyword in content for keyword in keywords)
    
    def _contains_any_competitor(self, content: str) -> bool:
        """Check if content mentions any competitors."""
        return any(competitor in content for competitor in self.COMPETITOR_NAMES)
    
    def _is_all_caps(self, content: str) -> bool:
        """Check if content is mostly ALL CAPS (anger indicator)."""
        # Remove short words and check
        words = content.split()
        if len(words) < 3:
            return False
        alpha_words = [w for w in words if w.isalpha() and len(w) > 2]
        if not alpha_words:
            return False
        caps_ratio = sum(1 for w in alpha_words if w.isupper()) / len(alpha_words)
        return caps_ratio > 0.5
    
    def _is_feature_request(self, content: str) -> bool:
        """Check if content is a feature request."""
        feature_patterns = [
            r'any plans (to|for)',
            r'will you (add|support|implement)',
            r'would be great (if|to)',
            r'feature request',
            r'can you add',
            r'please add',
            r'i wish',
            r'it would be nice',
            r'support for graphql',
            r'support for'
        ]
        
        for pattern in feature_patterns:
            if re.search(pattern, content):
                return True
        
        return False
    
    def get_escalation_template(self, reason: EscalationReason) -> str:
        """
        Get the response template for an escalation.
        
        Args:
            reason: Escalation reason
            
        Returns:
            str: Response template to use
        """
        templates = {
            EscalationReason.PRICING_INQUIRY: 
                "I understand you have questions about pricing/plans. Let me connect you with our sales team who can provide detailed information tailored to your needs. A representative will contact you shortly.",
            
            EscalationReason.BILLING_REFUND:
                "I understand your billing concern. Our billing team will review your account and respond within 24 hours. For urgent matters, please call our billing hotline.",
            
            EscalationReason.BILLING_DISPUTE:
                "I understand your billing concern. Our billing team will review your account and respond within 24 hours.",
            
            EscalationReason.LEGAL_THREAT:
                "I understand this is a serious matter. I'm escalating this to our legal/compliance team who can properly address your concerns. They will respond within 24 hours.",
            
            EscalationReason.LEGAL_INQUIRY:
                "I understand this is a serious matter. I'm escalating this to our legal/compliance team who can properly address your concerns.",
            
            EscalationReason.SECURITY_ENTERPRISE:
                "Thank you for your interest in our enterprise offerings. I'm connecting you with our enterprise team who can discuss security details and custom arrangements.",
            
            EscalationReason.ANGRY_CUSTOMER:
                "I sincerely apologize for the frustration you're experiencing. This is not the level of service we strive for. I'm escalating this to our customer success team who will personally assist you.",
            
            EscalationReason.CUSTOMER_REQUESTED_HUMAN:
                "I understand you'd like to speak with a human agent. I'm transferring you to our support team. Expected wait time is under 30 minutes during business hours.",
            
            EscalationReason.ACCOUNT_DELETION:
                "I can help initiate the account deletion/data export process. Our data protection team will contact you within 48 hours to confirm and complete your request.",
            
            EscalationReason.COMPETITOR_COMPARISON:
                "I'd love to have our product specialist discuss how APIFlow can meet your specific needs. They can provide a personalized comparison and demo.",
            
            EscalationReason.PRODUCTION_EMERGENCY:
                "I understand this is a critical production issue. I'm immediately escalating to our on-call engineering team. You'll receive a call within 15 minutes.",
            
            EscalationReason.RATE_LIMIT_INCREASE:
                "I understand you need a higher rate limit. Our infrastructure team can review your account and discuss options. They'll respond within 1 business day.",
            
            EscalationReason.BUSINESS_PARTNERSHIP:
                "Thank you for your interest in partnering with us. I'm connecting you with our business development team who will reach out within 2 business days.",
            
            EscalationReason.NO_KNOWLEDGE_MATCH:
                "I'm unable to find specific information about your question in our documentation. Let me connect you with a technical specialist who can provide accurate guidance.",
            
            EscalationReason.FEATURE_REQUEST:
                "Thank you for the feature suggestion! I'm forwarding this to our product team. They'd love to hear more about your use case.",
            
            EscalationReason.COMPLEX_TECHNICAL:
                "This appears to be a complex technical issue that requires deeper investigation. I'm escalating to our technical support team who can review your specific setup."
        }
        
        return templates.get(reason, "I'm escalating this to our team who can better assist you.")


# Convenience function
def analyze_escalation(content: str, category: str = None, 
                       sentiment_score: float = None) -> EscalationDecision:
    """
    Convenience function to analyze escalation.
    
    Args:
        content: Message content
        category: Message category
        sentiment_score: Sentiment score
        
    Returns:
        EscalationDecision: Escalation analysis result
    """
    analyzer = EscalationAnalyzer()
    return analyzer.analyze(content, category, sentiment_score)
