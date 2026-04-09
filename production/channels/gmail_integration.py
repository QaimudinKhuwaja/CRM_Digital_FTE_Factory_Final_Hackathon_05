"""
Gmail Integration - Complete Implementation

Handles Gmail API integration with:
- Pub/Sub webhook setup
- Email parsing and ticket creation
- Response sending via Gmail API
- Thread management for conversation continuity
"""

import os
import base64
import logging
import email as email_module
from email.mime.text import MIMEText
from typing import Optional, Dict, Any, List
from datetime import datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.cloud import pubsub_v1
import json

logger = logging.getLogger(__name__)

# =============================================================================
# Gmail Handler Class
# =============================================================================

class GmailIntegration:
    """
    Complete Gmail integration for Customer Success FTE.
    
    Handles:
    1. OAuth2 authentication
    2. Pub/Sub webhook setup
    3. Email parsing
    4. Ticket creation
    5. Response sending
    6. Thread management
    """
    
    def __init__(self):
        self.credentials_path = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials/gmail-token.json")
        self.project_id = os.getenv("GCP_PROJECT_ID", "")
        self.topic_name = os.getenv("GMAIL_PUBSUB_TOPIC", "gmail-notifications")
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Gmail API using OAuth2."""
        try:
            if os.path.exists(self.credentials_path):
                creds = Credentials.from_authorized_user_file(self.credentials_path)
                self.service = build('gmail', 'v1', credentials=creds)
                # Test authentication
                profile = self.service.users().getProfile(userId='me').execute()
                logger.info(f"✅ Gmail authenticated: {profile.get('emailAddress')}")
            else:
                logger.warning("⚠️ Gmail credentials not found. Run Gmail OAuth setup.")
                self.service = None
        except Exception as e:
            logger.error(f"❌ Gmail authentication failed: {e}")
            self.service = None
    
    async def setup_watch(self) -> Dict[str, Any]:
        """
        Set up Gmail watch to push notifications to Pub/Sub.
        
        Call this once to enable real-time email notifications.
        """
        if not self.service:
            return {"success": False, "error": "Gmail not authenticated"}
        
        try:
            topic = f"projects/{self.project_id}/topics/{self.topic_name}"
            
            request = {
                'labelIds': ['INBOX'],
                'topicName': topic,
                'labelFilterAction': 'include'
            }
            
            response = self.service.users().watch(userId='me', body=request).execute()
            logger.info(f"✅ Gmail watch setup: {response}")
            return {"success": True, "data": response}
            
        except HttpError as error:
            logger.error(f"❌ Gmail watch setup failed: {error}")
            return {"success": False, "error": str(error)}
    
    async def handle_pubsub_notification(self, pubsub_message: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Handle incoming Pub/Sub notification from Gmail.
        
        This is called when a new email arrives in the inbox.
        
        Args:
            pubsub_message: Pub/Sub message with historyId
        
        Returns:
            List of processed email messages
        """
        if not self.service:
            return []
        
        try:
            # Extract history ID from Pub/Sub message
            data = pubsub_message.get('data', '')
            decoded_data = base64.b64decode(data).decode('utf-8')
            message_data = json.loads(decoded_data)
            history_id = message_data.get('historyId', '')
            
            logger.info(f"📧 Processing Gmail notification: historyId={history_id}")
            
            # Get new messages since last history ID
            messages = await self._fetch_new_messages(history_id)
            
            return messages
            
        except Exception as e:
            logger.error(f"❌ Error handling Pub/Sub notification: {e}")
            return []
    
    async def _fetch_new_messages(self, history_id: str) -> List[Dict[str, Any]]:
        """Fetch new messages from Gmail using history ID."""
        messages = []
        
        try:
            # Get history
            history = self.service.users().history().list(
                userId='me',
                startHistoryId=history_id,
                historyTypes=['messageAdded']
            ).execute()
            
            for record in history.get('history', []):
                for msg_added in record.get('messagesAdded', []):
                    msg_id = msg_added['message']['id']
                    
                    # Fetch full message
                    email_data = await self.get_email(msg_id)
                    if email_data:
                        messages.append(email_data)
            
            logger.info(f"✅ Fetched {len(messages)} new emails")
            return messages
            
        except HttpError as error:
            logger.error(f"❌ Error fetching messages: {error}")
            return []
    
    async def get_email(self, message_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch and parse a complete email message.
        
        Args:
            message_id: Gmail message ID
        
        Returns:
            Parsed email data dictionary
        """
        if not self.service:
            return None
        
        try:
            # Get message
            msg = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()
            
            # Parse headers
            headers = {h['name']: h['value'] for h in msg['payload']['headers']}
            
            # Extract sender
            from_email = self._extract_email(headers.get('From', ''))
            from_name = self._extract_name(headers.get('From', ''))
            
            # Extract subject
            subject = headers.get('Subject', 'No Subject')
            
            # Extract body
            body = self._extract_body(msg['payload'])
            
            # Get thread ID for conversation continuity
            thread_id = msg.get('threadId', '')
            
            email_data = {
                'channel': 'email',
                'channel_message_id': message_id,
                'customer_email': from_email,
                'customer_name': from_name,
                'content': body,
                'subject': subject,
                'received_at': datetime.utcnow().isoformat(),
                'thread_id': thread_id,
                'priority': 'medium',
                'metadata': {
                    'headers': headers,
                    'labels': msg.get('labelIds', []),
                    'thread_id': thread_id
                }
            }
            
            logger.info(f"📧 Email parsed: {subject} from {from_email}")
            return email_data
            
        except HttpError as error:
            logger.error(f"❌ Error fetching email {message_id}: {error}")
            return None
    
    def send_reply(self, to_email: str, subject: str, body: str, 
                   thread_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Send email reply via Gmail API.
        
        Args:
            to_email: Recipient email
            subject: Email subject
            body: Email body (can be HTML)
            thread_id: Optional thread ID for conversation continuity
        
        Returns:
            Send result with message ID
        """
        if not self.service:
            return {"success": False, "error": "Gmail not authenticated"}
        
        try:
            # Create message
            message = self._create_message(to_email, subject, body)
            
            # Add thread ID if provided
            send_request = {'raw': message}
            if thread_id:
                send_request['threadId'] = thread_id
            
            # Send
            result = self.service.users().messages().send(
                userId='me',
                body=send_request
            ).execute()
            
            logger.info(f"✅ Email sent to {to_email}: {result['id']}")
            return {
                "success": True,
                "message_id": result['id'],
                "thread_id": result.get('threadId', '')
            }
            
        except HttpError as error:
            logger.error(f"❌ Error sending email: {error}")
            return {"success": False, "error": str(error)}
    
    def _create_message(self, to: str, subject: str, body: str) -> str:
        """Create MIME message and encode to base64."""
        message = MIMEText(body, 'html')
        message['to'] = to
        message['subject'] = subject
        message['from'] = "TechCorp Support <support@techcorp.com>"
        
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        return raw
    
    def _extract_body(self, payload: Dict[str, Any]) -> str:
        """Extract text body from email payload."""
        # Try plain text first
        if 'body' in payload and payload['body'].get('data'):
            return base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
        
        # Try parts
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
        
        # Try HTML
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/html':
                    html = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                    # Simple HTML to text conversion
                    import re
                    text = re.sub('<[^<]+>', ' ', html)
                    return text.strip()
        
        return ''
    
    def _extract_email(self, from_header: str) -> str:
        """Extract email address from From header."""
        import re
        match = re.search(r'<(.+?)>', from_header)
        return match.group(1) if match else from_header
    
    def _extract_name(self, from_header: str) -> str:
        """Extract name from From header."""
        import re
        match = re.match(r'\"?(.+?)\"?\s*<', from_header)
        if match:
            return match.group(1).strip('"').strip()
        
        # If just email, use part before @
        email_match = re.search(r'<(.+?)>', from_header)
        if email_match:
            email = email_match.group(1)
            return email.split('@')[0].replace('.', ' ').title()
        
        return from_header

# =============================================================================
# Singleton Instance
# =============================================================================

_gmail_instance = None

def get_gmail_integration() -> GmailIntegration:
    """Get or create Gmail integration instance."""
    global _gmail_instance
    if _gmail_instance is None:
        _gmail_instance = GmailIntegration()
    return _gmail_instance
