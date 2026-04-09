"""
Customer Success FTE - Channel Handlers

Handlers for all three communication channels:
- Gmail (Email)
- WhatsApp (Twilio)
- Web Form
"""

import os
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from fastapi import Request, HTTPException
import httpx

from ..agent.customer_success_agent import process_customer_message

logger = logging.getLogger(__name__)


# =============================================================================
# Gmail Channel Handler
# =============================================================================

class GmailHandler:
    """
    Handler for Gmail/Email channel.
    
    Integrates with Gmail API for:
    - Receiving emails via Pub/Sub webhooks
    - Sending responses via Gmail API
    """
    
    def __init__(self):
        self.api_key = os.getenv("GMAIL_CREDENTIALS_JSON")
        self.enabled = os.getenv("GMAIL_ENABLED", "true").lower() == "true"
    
    async def handle_webhook(self, request: Request) -> Dict[str, Any]:
        """
        Handle Gmail Pub/Sub webhook notification.
        
        This is called when a new email arrives.
        """
        try:
            body = await request.json()
            logger.info(f"Received Gmail webhook notification: {body}")
            
            # In production:
            # 1. Verify Pub/Sub message signature
            # 2. Extract message ID from notification
            # 3. Fetch email content from Gmail API
            # 4. Parse email (from, to, subject, body)
            # 5. Process through agent
            # 6. Send response via Gmail API
            
            # For prototype, return acknowledgment
            return {
                "status": "received",
                "message": "Gmail webhook notification received",
                "processing": "queued"
            }
            
        except Exception as e:
            logger.error(f"Error processing Gmail webhook: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def fetch_email(self, message_id: str) -> Dict[str, Any]:
        """
        Fetch email content from Gmail API.
        
        In production, this calls the Gmail API to get the full email.
        """
        # Placeholder for Gmail API integration
        # In production:
        # 1. Use google-api-python-client
        # 2. Authenticate with OAuth credentials
        # 3. Call gmail.users.messages.get()
        # 4. Parse MIME message
        
        return {
            "message_id": message_id,
            "from": "customer@example.com",
            "to": "support@techcorp.com",
            "subject": "API Help",
            "body": "Email content here"
        }
    
    async def send_email(self, to: str, subject: str, body: str, 
                        in_reply_to: Optional[str] = None) -> Dict[str, Any]:
        """
        Send email response via Gmail API.
        
        In production, this sends the email through Gmail.
        """
        logger.info(f"Sending email to {to}, subject: {subject}")
        
        # Placeholder for Gmail API integration
        # In production:
        # 1. Create MIME message
        # 2. Use gmail.users.messages.send()
        # 3. Store message ID for tracking
        
        return {
            "status": "sent",
            "to": to,
            "subject": subject,
            "message_id": f"gmail-{datetime.utcnow().isoformat()}"
        }
    
    async def process_incoming_email(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process an incoming email through the agent.
        
        Args:
            email_data: Dictionary containing:
                - from: sender email
                - subject: email subject
                - body: email content
                - message_id: Gmail message ID
        
        Returns:
            Processing result with ticket_id and response
        """
        # Prepare message for agent
        message_data = {
            "channel": "email",
            "customer_email": email_data.get("from"),
            "customer_name": self._extract_name(email_data.get("from")),
            "content": email_data.get("body", ""),
            "subject": email_data.get("subject", ""),
            "priority": "medium"
        }
        
        # Process through agent
        result = await process_customer_message(message_data)
        
        # Send response via Gmail API
        if result.get("success") and result.get("response"):
            await self.send_email(
                to=email_data.get("from"),
                subject=f"Re: {email_data.get('subject', '')}",
                body=result["response"],
                in_reply_to=email_data.get("message_id")
            )
        
        return result
    
    def _extract_name(self, email: str) -> Optional[str]:
        """Extract name from email address."""
        if not email:
            return None
        
        # Handle "Name <email@example.com>" format
        if "<" in email:
            return email.split("<")[0].strip()
        
        # Handle just email - use part before @
        if "@" in email:
            name_part = email.split("@")[0]
            # Capitalize and replace dots
            name = name_part.replace(".", " ").title()
            return name
        
        return None


# =============================================================================
# WhatsApp Channel Handler
# =============================================================================

class WhatsAppHandler:
    """
    Handler for WhatsApp channel via Twilio.
    
    Integrates with Twilio WhatsApp API for:
    - Receiving messages via webhook
    - Sending responses via Twilio API
    """
    
    def __init__(self):
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.whatsapp_number = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")
        self.enabled = os.getenv("WHATSAPP_ENABLED", "true").lower() == "true"
    
    async def handle_webhook(self, request: Request) -> str:
        """
        Handle incoming WhatsApp message from Twilio webhook.
        
        Returns TwiML response.
        """
        try:
            form_data = await request.form()
            
            from_number = form_data.get("From", "")
            message_body = form_data.get("Body", "")
            message_sid = form_data.get("MessageSid", "")
            
            logger.info(f"Received WhatsApp message from {from_number}: {message_body}")
            
            # Process the message through agent
            if message_body and message_body.strip():
                result = await self.process_incoming_whatsapp(
                    from_number=from_number,
                    message_body=message_body,
                    message_sid=message_sid
                )
                
                logger.info(f"WhatsApp processing result: {result}")
            
            # Return empty TwiML response (agent will respond asynchronously)
            # In production, you can return immediate response if needed
            return '<?xml version="1.0" encoding="UTF-8"?><Response></Response>'
            
        except Exception as e:
            logger.error(f"Error processing WhatsApp webhook: {e}")
            # Return error TwiML
            return '<?xml version="1.0" encoding="UTF-8"?><Response><Message>Sorry, we encountered an error. Please try again.</Message></Response>'
    
    async def process_incoming_whatsapp(self, from_number: str, message_body: str,
                                        message_sid: str) -> Dict[str, Any]:
        """
        Process incoming WhatsApp message through the agent.
        
        Args:
            from_number: WhatsApp sender number
            message_body: Message content
            message_sid: Twilio message SID
        
        Returns:
            Processing result
        """
        # Prepare message for agent
        message_data = {
            "channel": "whatsapp",
            "customer_phone": from_number,
            "content": message_body,
            "priority": "medium"
        }
        
        # Process through agent
        result = await process_customer_message(message_data)
        
        # Send response via Twilio if successful
        if result.get("success") and result.get("response"):
            await self.send_whatsapp_message(
                to=from_number,
                message=result["response"]
            )
        
        return result
    
    async def send_whatsapp_message(self, to: str, message: str) -> Dict[str, Any]:
        """
        Send WhatsApp message via Twilio API.
        
        Production implementation using Twilio Python SDK.
        """
        logger.info(f"📱 Sending WhatsApp message to {to}")
        
        # Truncate for WhatsApp if needed (max 1600 chars)
        if len(message) > 1600:
            message = message[:1597] + "..."
        
        try:
            # Use Twilio Python SDK
            from twilio.rest import Client
            
            client = Client(self.account_sid, self.auth_token)
            
            # Ensure phone number is in WhatsApp format
            if not to.startswith('whatsapp:'):
                to = f'whatsapp:{to}'
            
            twilio_message = client.messages.create(
                body=message,
                from_=self.whatsapp_number,
                to=to
            )
            
            logger.info(f"✅ WhatsApp message sent: SID={twilio_message.sid}, Status={twilio_message.status}")
            
            return {
                "status": "sent",
                "to": to,
                "message_sid": twilio_message.sid,
                "message_status": twilio_message.status,
                "message_length": len(message)
            }
            
        except Exception as e:
            logger.error(f"❌ Error sending WhatsApp message: {e}")
            return {
                "status": "failed",
                "to": to,
                "error": str(e),
                "message_length": len(message)
            }
    
    def validate_twilio_signature(self, request: Request) -> bool:
        """
        Validate Twilio webhook signature.
        
        In production, this verifies the webhook is from Twilio.
        """
        # In production:
        # 1. Get X-Twilio-Signature header
        # 2. Get request body
        # 3. Use twilio.security.RequestValidator
        # 4. Compare signatures
        
        # For prototype, skip validation
        return True


# =============================================================================
# Web Form Handler
# =============================================================================

class WebFormHandler:
    """
    Handler for Web Form channel.
    
    Handles support form submissions from the website.
    """
    
    def __init__(self):
        self.enabled = os.getenv("WEBFORM_ENABLED", "true").lower() == "true"
        self.max_file_size = int(os.getenv("WEBFORM_MAX_FILE_SIZE_MB", "10")) * 1024 * 1024
    
    async def process_submission(self, submission_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a support form submission.
        
        Args:
            submission_data: Dictionary containing:
                - name: customer name
                - email: customer email
                - subject: form subject
                - category: issue category
                - message: message content
                - priority: optional priority
        
        Returns:
            Processing result with ticket_id and confirmation message
        """
        # Validate submission
        validation_errors = self._validate_submission(submission_data)
        
        if validation_errors:
            return {
                "success": False,
                "errors": validation_errors,
                "message": "Please correct the errors and resubmit"
            }
        
        # Prepare message for agent
        message_data = {
            "channel": "web_form",
            "customer_email": submission_data.get("email"),
            "customer_name": submission_data.get("name"),
            "content": submission_data.get("message", ""),
            "subject": submission_data.get("subject", ""),
            "category": submission_data.get("category", "general"),
            "priority": submission_data.get("priority", "medium")
        }
        
        # Process through agent
        result = await process_customer_message(message_data)
        
        if result.get("success"):
            return {
                "success": True,
                "ticket_id": result.get("ticket_id"),
                "message": "Thank you for contacting us! Our AI assistant will respond shortly.",
                "estimated_response_time": "Usually within 5 minutes",
                "response": result.get("response")
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Unknown error"),
                "message": "Sorry, we encountered an error processing your request. Please try again."
            }
    
    def _validate_submission(self, data: Dict[str, Any]) -> list:
        """Validate form submission."""
        errors = []
        
        # Name validation
        name = data.get("name", "").strip()
        if not name or len(name) < 2:
            errors.append("Name is required (minimum 2 characters)")
        
        # Email validation
        email = data.get("email", "").strip()
        if not email or "@" not in email or "." not in email:
            errors.append("Valid email address is required")
        
        # Message validation
        message = data.get("message", "").strip()
        if not message or len(message) < 10:
            errors.append("Please provide more details (minimum 10 characters)")
        
        # Category validation
        valid_categories = ["technical", "billing", "account", "general", "feedback", "bug_report"]
        category = data.get("category", "general")
        if category not in valid_categories:
            errors.append(f"Invalid category. Must be one of: {valid_categories}")
        
        # Priority validation
        valid_priorities = ["low", "medium", "high", "urgent"]
        priority = data.get("priority", "medium")
        if priority not in valid_priorities:
            errors.append(f"Invalid priority. Must be one of: {valid_priorities}")
        
        return errors
    
    async def get_ticket_status(self, ticket_id: str) -> Dict[str, Any]:
        """
        Get ticket status and conversation history.
        
        Args:
            ticket_id: Ticket identifier
        
        Returns:
            Ticket status and messages
        """
        # In production, fetch from database
        # For prototype, return placeholder
        
        return {
            "ticket_id": ticket_id,
            "status": "processing",
            "created_at": datetime.utcnow().isoformat(),
            "last_updated": datetime.utcnow().isoformat(),
            "messages": [],
            "estimated_response": "We're working on your request. Expected response within 1 hour."
        }


# =============================================================================
# Channel Handler Registry
# =============================================================================

class ChannelHandlerRegistry:
    """
    Registry for all channel handlers.
    
    Provides unified interface for processing messages from any channel.
    """
    
    def __init__(self):
        self.gmail_handler = GmailHandler()
        self.whatsapp_handler = WhatsAppHandler()
        self.web_form_handler = WebFormHandler()
        
        self.handlers = {
            "email": self.gmail_handler,
            "whatsapp": self.whatsapp_handler,
            "web_form": self.web_form_handler
        }
    
    def get_handler(self, channel: str):
        """Get handler for a specific channel."""
        return self.handlers.get(channel)
    
    def is_channel_enabled(self, channel: str) -> bool:
        """Check if a channel is enabled."""
        handler = self.get_handler(channel)
        if handler:
            return getattr(handler, "enabled", True)
        return False
    
    def get_enabled_channels(self) -> list:
        """Get list of enabled channels."""
        return [
            channel for channel, handler in self.handlers.items()
            if self.is_channel_enabled(channel)
        ]


# =============================================================================
# Convenience Functions
# =============================================================================

_channel_registry: Optional[ChannelHandlerRegistry] = None


def get_channel_registry() -> ChannelHandlerRegistry:
    """Get or create channel handler registry."""
    global _channel_registry
    if _channel_registry is None:
        _channel_registry = ChannelHandlerRegistry()
    return _channel_registry


async def process_message_from_channel(channel: str, message_data: Dict[str, Any]) -> Dict[str, Any]:
    """Process a message from any channel."""
    registry = get_channel_registry()
    
    if channel == "email":
        return await registry.gmail_handler.process_incoming_email(message_data)
    elif channel == "whatsapp":
        return await registry.whatsapp_handler.process_incoming_whatsapp(
            from_number=message_data.get("from_number", ""),
            message_body=message_data.get("message_body", ""),
            message_sid=message_data.get("message_sid", "")
        )
    elif channel == "web_form":
        return await registry.web_form_handler.process_submission(message_data)
    else:
        return {
            "success": False,
            "error": f"Unknown channel: {channel}"
        }
