"""
Email Sender Module - Sends replies via Gmail API
"""

import os
import base64
import logging
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

logger = logging.getLogger(__name__)

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

class GmailSender:
    def __init__(self):
        self.service = None
        self.creds = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Gmail API using OAuth2."""
        # Paths to credentials and token
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        creds_path = os.path.join(base_dir, "credentials", "gmail-credentials.json")
        token_path = os.path.join(base_dir, "credentials", "token.json")
        
        if not os.path.exists(creds_path):
            logger.error(f"❌ Gmail credentials not found at {creds_path}")
            return
        
        # Check if token exists from previous runs
        if os.path.exists(token_path):
            self.creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        
        # If no valid credentials, get them
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                logger.info("Refreshing expired credentials...")
                self.creds.refresh(Request())
            else:
                # Open browser for first-time authentication
                logger.info("🔐 Opening browser for Gmail authentication...")
                logger.info("⚠️  If a browser window doesn't open, look at the console for a URL to click!")
                flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
                # run_local_server usually opens a browser, but prints the URL if it fails
                self.creds = flow.run_local_server(port=0)
                logger.info("✅ Authentication successful!")
            
            # Save credentials for next run
            with open(token_path, 'w') as token:
                token.write(self.creds.to_json())
        
        self.service = build('gmail', 'v1', credentials=self.creds)
        logger.info("✅ Gmail API authenticated successfully")
    
    def send_email(self, to_email: str, subject: str, body: str, 
                   in_reply_to: str = None) -> dict:
        """Send an email via Gmail API."""
        if not self.service:
            logger.error("❌ Gmail service not initialized")
            return {"success": False, "error": "Not authenticated"}
        
        try:
            # Create message
            message = MIMEText(body)
            message['to'] = to_email
            message['subject'] = subject
            
            # Add In-Reply-To header for threading
            if in_reply_to:
                message['In-Reply-To'] = in_reply_to
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            # Send via API
            sent_message = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            logger.info(f"✅ Email sent to {to_email}, Message ID: {sent_message['id']}")
            return {
                "success": True,
                "message_id": sent_message['id'],
                "thread_id": sent_message.get('threadId')
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to send email: {e}")
            return {"success": False, "error": str(e)}

# Singleton instance
gmail_sender = None

def get_gmail_sender():
    """Get or create Gmail sender instance."""
    global gmail_sender
    if gmail_sender is None:
        gmail_sender = GmailSender()
    return gmail_sender
