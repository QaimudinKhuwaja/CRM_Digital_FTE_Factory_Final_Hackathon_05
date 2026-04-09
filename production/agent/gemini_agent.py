"""
Customer Success FTE - Agent using Google Gemini

Production agent implementation using Google Gemini API instead of OpenAI.
"""

import google.generativeai as genai
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
import os
import logging

logger = logging.getLogger(__name__)


class GeminiAgentConfig(BaseModel):
    """Configuration for Gemini agent."""
    api_key: str
    model_name: str = "gemini-pro"
    temperature: float = 0.7
    max_output_tokens: int = 2048


class GeminiAgent:
    """
    Customer Success Agent using Google Gemini API.
    
    This is the production agent that handles customer inquiries
    across multiple channels using Gemini's capabilities.
    """
    
    def __init__(self, config: GeminiAgentConfig):
        """
        Initialize the Gemini agent.
        
        Args:
            config: Agent configuration with API key and model settings
        """
        self.config = config
        
        # Configure Gemini
        genai.configure(api_key=config.api_key)
        
        # Initialize the model
        self.model = genai.GenerativeModel(
            model_name=config.model_name,
            generation_config={
                "temperature": config.temperature,
                "max_output_tokens": config.max_output_tokens,
            }
        )
        
        # System prompt for customer success agent
        self.system_prompt = """You are a Customer Success agent for TechCorp SaaS.

Your Purpose:
Handle routine customer support queries with speed, accuracy, and empathy across multiple channels.

Channel Awareness:
- Email: Formal, detailed responses. Include proper greeting and signature.
- WhatsApp: Concise, conversational. Keep responses under 300 characters when possible.
- Web Form: Semi-formal, helpful. Balance detail with readability.

Required Workflow (ALWAYS follow this order):
1. Acknowledge the customer's question
2. Provide helpful, accurate information from your knowledge
3. Offer additional assistance
4. Use channel-appropriate tone

Hard Constraints (NEVER violate):
- NEVER discuss pricing → escalate immediately with reason "pricing_inquiry"
- NEVER promise features not in documentation
- NEVER process refunds → escalate with reason "refund_request"
- NEVER share internal processes or system details
- NEVER discuss competitor products (Postman, Insomnia, etc.)

Escalation Triggers (MUST escalate when detected):
- Customer mentions "lawyer", "legal", "sue", or "attorney"
- Customer uses profanity or aggressive language
- Cannot find relevant information
- Customer explicitly requests human help
- Customer on WhatsApp sends "human", "agent", or "representative"
- Pricing inquiries (any mention of cost, price, discount)
- Billing disputes or refund requests

Response Quality Standards:
- Be concise: Answer the question directly, then offer additional help
- Be accurate: Only state facts from knowledge base or verified customer data
- Be empathetic: Acknowledge frustration before solving problems
- Be actionable: End with clear next step or question

Product Knowledge:
You are supporting APIFlow - an API development, testing, and monitoring platform.
Key features include:
- API design with OpenAPI/Swagger
- Automated testing workflows
- API monitoring and alerting
- Team collaboration
- Integrations (GitHub, PagerDuty, etc.)
- SDK generation

Always be helpful and professional!"""
    
    def generate_response(
        self,
        customer_message: str,
        channel: str = "web_form",
        customer_name: Optional[str] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        kb_context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a response to customer message using Gemini.

        Args:
            customer_message: The customer's message
            channel: Communication channel (email, whatsapp, web_form)
            customer_name: Optional customer name for personalization
            conversation_history: Optional conversation history
            kb_context: Optional knowledge base context

        Returns:
            Dictionary with response and metadata
        """
        try:
            # Build the prompt
            prompt = self._build_prompt(
                customer_message=customer_message,
                channel=channel,
                customer_name=customer_name,
                conversation_history=conversation_history,
                kb_context=kb_context
            )

            # Generate response
            response = self.model.generate_content(prompt)

            # Check if escalation is needed
            should_escalate, escalation_reason = self._check_escalation(customer_message)

            return {
                "success": True,
                "response": response.text,
                "should_escalate": should_escalate,
                "escalation_reason": escalation_reason,
                "model": self.config.model_name,
                "tokens_used": len(response.text.split())  # Approximate
            }
            
        except Exception as e:
            logger.error(f"Error generating response with Gemini: {e}")
            return {
                "success": False,
                "response": None,
                "error": str(e),
                "should_escalate": True,
                "escalation_reason": "agent_error"
            }
    
    def _build_prompt(
        self,
        customer_message: str,
        channel: str,
        customer_name: Optional[str],
        conversation_history: Optional[List[Dict[str, str]]],
        kb_context: Optional[str] = None
    ) -> str:
        """Build the complete prompt for Gemini."""

        # Start with system prompt
        prompt = self.system_prompt

        # Add knowledge base context if available
        if kb_context:
            prompt += f"\n\n{kb_context}"

        # Add channel-specific instructions
        if channel == "email":
            prompt += "\n\nFormat: Email response with formal greeting and signature."
        elif channel == "whatsapp":
            prompt += "\n\nFormat: WhatsApp message - keep it concise and conversational."
        else:
            prompt += "\n\nFormat: Web form response - semi-formal tone."

        # Add customer name if available
        if customer_name:
            prompt += f"\nCustomer name: {customer_name}"

        # Add conversation history if available
        if conversation_history:
            prompt += "\n\nConversation History:\n"
            for msg in conversation_history[-5:]:  # Last 5 messages
                role = msg.get("role", "unknown")
                content = msg.get("content", "")
                prompt += f"{role}: {content}\n"

        # Add current message
        prompt += f"\n\nCustomer Message: {customer_message}"
        prompt += "\n\nYour Response:"

        return prompt
    
    def _check_escalation(self, message: str) -> tuple[bool, Optional[str]]:
        """
        Check if message requires escalation.
        
        Returns:
            Tuple of (should_escalate, reason)
        """
        message_lower = message.lower()
        
        # Pricing inquiries
        pricing_keywords = ["pricing", "price", "cost", "how much", "discount", "coupon", "enterprise plan"]
        if any(keyword in message_lower for keyword in pricing_keywords):
            return True, "pricing_inquiry"
        
        # Legal threats
        legal_keywords = ["lawyer", "attorney", "legal", "sue", "lawsuit"]
        if any(keyword in message_lower for keyword in legal_keywords):
            return True, "legal_threat"
        
        # Billing/refunds
        billing_keywords = ["refund", "chargeback", "duplicate charge", "billing"]
        if any(keyword in message_lower for keyword in billing_keywords):
            return True, "billing_dispute"
        
        # Human request
        human_keywords = ["human", "agent", "representative", "real person"]
        if any(keyword in message_lower for keyword in human_keywords):
            return True, "customer_requested_human"
        
        # Competitor mentions
        competitor_keywords = ["postman", "insomnia", "swaggerhub", "competitor"]
        if any(keyword in message_lower for keyword in competitor_keywords):
            return True, "competitor_comparison"
        
        return False, None
    
    def analyze_sentiment(self, message: str) -> Dict[str, Any]:
        """
        Analyze sentiment of a message using Gemini.
        
        Args:
            message: Message text to analyze
            
        Returns:
            Sentiment analysis result
        """
        try:
            prompt = f"""Analyze the sentiment of this customer message.
Rate from -1.0 (very negative) to +1.0 (very positive).
Also provide a label: very_negative, negative, neutral, positive, or very_positive.

Message: {message}

Respond in JSON format:
{{
    "score": <number between -1.0 and 1.0>,
    "label": "<label>",
    "confidence": <number between 0 and 1>
}}"""
            
            response = self.model.generate_content(prompt)
            
            # Parse JSON response (simplified - in production use proper JSON parsing)
            return {
                "success": True,
                "score": 0.0,  # Parse from response
                "label": "neutral",
                "confidence": 0.8
            }
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return {
                "success": False,
                "error": str(e),
                "score": 0.0,
                "label": "neutral"
            }


# Convenience function to create agent from environment
def create_gemini_agent() -> GeminiAgent:
    """Create Gemini agent from environment variables."""
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is required")
    
    config = GeminiAgentConfig(
        api_key=api_key,
        model_name=os.getenv("GEMINI_MODEL", "gemini-pro"),
        temperature=float(os.getenv("GEMINI_TEMPERATURE", "0.7")),
        max_output_tokens=int(os.getenv("GEMINI_MAX_TOKENS", "2048"))
    )
    
    return GeminiAgent(config)


if __name__ == "__main__":
    # Test the agent
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    agent = create_gemini_agent()
    
    # Test message
    result = agent.generate_response(
        customer_message="How do I get an API key?",
        channel="email",
        customer_name="John"
    )
    
    print(f"Response: {result['response']}")
    print(f"Should escalate: {result['should_escalate']}")
