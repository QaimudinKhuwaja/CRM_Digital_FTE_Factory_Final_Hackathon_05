"""
Manual Email Authentication Script
Run this ONCE to authorize Google to send emails.
"""

import os
import sys
import json
from google_auth_oauthlib.flow import InstalledAppFlow

# 1. Setup Paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CREDS_FILE = os.path.join(SCRIPT_DIR, "credentials", "gmail-credentials.json")

print("="*60)
print("📧 TechCorp Support - Email Authentication Helper")
print("="*60)

# 2. Check if credentials file exists
if not os.path.exists(CREDS_FILE):
    print("❌ ERROR: gmail-credentials.json not found!")
    print(f"Expected path: {CREDS_FILE}")
    print("\nPlease download it from Google Cloud Console and put it in the 'credentials' folder.")
    sys.exit(1)

print(f"✅ Found credentials file.")

# 3. Start Authentication Flow
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

try:
    print("🔐 Starting authentication flow...")
    flow = InstalledAppFlow.from_client_secrets_file(CREDS_FILE, SCOPES)
    
    # This attempts to open a browser. 
    # If it fails, it will give you a URL to copy-paste.
    creds = flow.run_local_server(port=0)
    
    print("✅ Authentication Successful!")
    print(f"Token saved to: {os.path.join(SCRIPT_DIR, 'credentials', 'token.json')}")
    print("\n🚀 You can now close this window.")
    print("Your backend (FastAPI) can now send emails automatically!")
    
except Exception as e:
    print(f"❌ Auth Error: {e}")
    print("\nTroubleshooting:")
    print("1. Ensure your Google account is added to 'Test Users' in Google Cloud Console.")
    print("2. Ensure you downloaded the 'OAuth 2.0 Client IDs' (Desktop) JSON.")
    print("3. Ensure the file is named 'gmail-credentials.json' in the credentials folder.")
    input("Press Enter to exit...")
