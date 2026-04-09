# 🚀 Complete Workflow Guide - Customer Success FTE

## 📋 How The System Works

### Complete Flow (End-to-End)
ngrok http 8000
```
┌─────────────────────────────────────────────────────────────────────┐
│                        COMPLETE WORKFLOW                             │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  1. USER SUBMITS FORM                                                │
│     ┌──────────────────────────────────────────────────────────┐   │
│     │  Frontend (Next.js) - http://localhost:3000/support      │   │
│     │  - User fills: Name, Email, Subject, Category, Message   │   │
│     │  - User clicks "Submit Support Request"                  │   │
│     └────────────────────────┬─────────────────────────────────┘   │
│                              │                                      │
│                              ▼                                      │
│  2. BACKEND RECEIVES REQUEST                                         │
│     ┌──────────────────────────────────────────────────────────┐   │
│     │  FastAPI (Python) - http://localhost:8000                │   │
│     │  POST /support/submit                                    │   │
│     │  - Validates form data                                   │   │
│     │  - Prepares message for agent                            │   │
│     └────────────────────────┬─────────────────────────────────┘   │
│                              │                                      │
│                              ▼                                      │
│  3. AI AGENT PROCESSES                                               │
│     ┌──────────────────────────────────────────────────────────┐   │
│     │  Customer Success Agent (Gemini AI)                      │   │
│     │  Step 1: Create ticket (ALWAYS FIRST)                    │   │
│     │  Step 2: Get customer history (if returning)             │   │
│     │  Step 3: Analyze sentiment                               │   │
│     │  Step 4: Check escalation triggers                       │   │
│     │         ├─ If escalate → Generate escalation response    │   │
│     │         └─ If not → Continue                             │   │
│     │  Step 5: Search knowledge base                           │   │
│     │  Step 6: Generate response from KB                       │   │
│     │  Step 7: Format for channel (web_form)                   │   │
│     │  Step 8: Send response                                   │   │
│     └────────────────────────┬─────────────────────────────────┘   │
│                              │                                      │
│                              ▼                                      │
│  4. RESPONSE RETURNED TO USER                                        │
│     ┌──────────────────────────────────────────────────────────┐   │
│     │  Frontend shows:                                         │   │
│     │  - Ticket ID (e.g., TKT-A80F193E)                        │   │
│     │  - Status: Resolved or Escalated                         │   │
│     │  - Full AI response message                              │   │
│     └──────────────────────────────────────────────────────────┘   │
│                                                                      │
│  5. USER TRACKS TICKET                                               │
│     ┌──────────────────────────────────────────────────────────┐   │
│     │  Frontend - http://localhost:3000/track?id=TKT-XXXXX     │   │
│     │  - Shows ticket status                                   │   │
│     │  - Shows conversation history                            │   │
│     │  - Shows AI response                                     │   │
│     └──────────────────────────────────────────────────────────┘   │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Step-by-Step User Journey

### Step 1: User Visits Support Page

1. Open browser to: **http://localhost:3000/support**
2. See the support form with fields:
   - Name (required)
   - Email (required)
   - Subject (required)
   - Category (dropdown: Technical, Account, Billing, etc.)
   - Priority (Low, Medium, High, Urgent)
   - Message (required, min 10 characters)
   - Preferred Contact Method (Email, WhatsApp, Web Form)

### Step 2: User Submits Form

Example submission:
```
Name: John Doe
Email: john@example.com
Subject: How to get API key?
Category: Technical Support
Priority: Medium
Message: Hi, I just signed up and I'm trying to find my API key. 
         I looked in the settings but couldn't find it. Can you help?
Channel: Web Form
```

### Step 3: Backend Processing (Automatic)

When you click "Submit", this happens:

1. **Frontend sends POST request** to `http://localhost:8000/support/submit`
2. **FastAPI receives the request** and validates the data
3. **FastAPI calls the AI Agent** with the message data
4. **AI Agent processes the request**:
   - Creates a ticket (e.g., `TKT-A80F193E`)
   - Checks customer history (new customer = no history)
   - Analyzes sentiment (neutral/positive)
   - Checks escalation triggers (none detected)
   - Searches knowledge base for "API key"
   - Generates a helpful response
   - Formats response for web form channel
5. **Agent returns response** to FastAPI
6. **FastAPI stores the ticket** in memory with the response
7. **FastAPI returns** ticket ID and response to frontend

### Step 4: User Sees Response

The frontend shows:
```
✅ Request Processed Successfully!

Ticket ID: TKT-A80F193E
Status: Resolved
Response Time: Immediate

┌─────────────────────────────────────────────────┐
│ 🤖 AI Assistant Response                        │
├─────────────────────────────────────────────────┤
│ Hello John Doe,                                 │
│                                                 │
│ Thank you for reaching out to TechCorp Support. │
│                                                 │
│ To get your API key:                            │
│ 1. Log in to your APIFlow dashboard             │
│ 2. Navigate to Settings → API Keys              │
│ 3. Click "Generate New Key"                     │
│ 4. Copy and securely store your key             │
│                                                 │
│ Note: The key is shown only once!               │
│                                                 │
│ If you have any further questions, please       │
│ don't hesitate to reply.                        │
│                                                 │
│ Best regards,                                   │
│ TechCorp AI Support Team                        │
│ ---                                             │
│ Ticket Reference: TKT-A80F193E                  │
└─────────────────────────────────────────────────┘

[Track Your Ticket]  [Submit Another Request]
```

### Step 5: User Tracks Ticket

1. Click "Track Your Ticket" or go to **http://localhost:3000/track?id=TKT-A80F193E**
2. See:
   - Ticket ID: TKT-A80F193E
   - Status: Resolved
   - Created: Apr 3, 2026, 3:44 PM
   - Conversation:
     - **You**: "Hi, I just signed up and I'm trying to find my API key..."
     - **Support Agent**: "Hello John Doe, Thank you for reaching out..."

---

## 🚀 How to Start The System

### Option 1: One-Click Start (Windows)

Double-click: **`start-all.bat`**

This will:
1. Start FastAPI backend on port 8000
2. Start Next.js frontend on port 3000
3. Open two command windows

### Option 2: Manual Start

**Terminal 1 - Backend:**
```bash
cd C:\Users\Aaman\Desktop\Digital-FTE-Hackathon-5\production
py -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 - Frontend:**
```bash
cd C:\Users\Aaman\Desktop\Digital-FTE-Hackathon-5\frontend-nextjs
npm run dev
```

---

## 📊 What Happens When You Submit

### Example 1: Technical Question (No Escalation)

**Input:**
```
Subject: How to get API key?
Message: I need help finding my API key in the dashboard.
```

**Agent Actions:**
1. ✅ Create ticket: `TKT-XXXXX`
2. ✅ Search knowledge base: Found "API Authentication"
3. ✅ Generate response from KB
4. ✅ Format for web form
5. ✅ Return response

**Result:**
- Status: **Resolved**
- Response: Step-by-step guide to get API key

---

### Example 2: Pricing Question (Auto-Escalation)

**Input:**
```
Subject: Enterprise Pricing
Message: What are your enterprise pricing options?
```

**Agent Actions:**
1. ✅ Create ticket: `TKT-XXXXX`
2. ⚠️ Check escalation triggers: **pricing_inquiry detected**
3. ✅ Escalate to human: `ESC-XXXXX`
4. ✅ Generate escalation response
5. ✅ Return escalation acknowledgment

**Result:**
- Status: **Escalated**
- Response: "I understand you have questions about pricing. Our sales team will contact you within 24 hours."

---

### Example 3: Angry Customer (Auto-Escalation)

**Input:**
```
Subject: URGENT - Product is broken!!!
Message: This is RIDICULOUS! Your API has been down for 2 hours!
```

**Agent Actions:**
1. ✅ Create ticket: `TKT-XXXXX`
2. ✅ Analyze sentiment: **Very Negative (-0.85)**
3. ⚠️ Check escalation triggers: **angry_customer detected**
4. ✅ Escalate with urgent priority
5. ✅ Return escalation acknowledgment

**Result:**
- Status: **Escalated**
- Priority: **Urgent**
- Response: "I sincerely apologize for the frustration. Our customer success team will contact you within 2 hours."

---

## 🔧 Current System Status

| Component | Status | Notes |
|-----------|--------|-------|
| Frontend (Next.js) | ✅ Working | http://localhost:3000 |
| Backend API (FastAPI) | ✅ Working | http://localhost:8000 |
| AI Agent (Gemini) | ✅ Working | gemini-2.5-flash |
| Ticket Storage | ✅ Working | In-memory (prototype) |
| Form Submission | ✅ Working | Creates real tickets |
| Ticket Tracking | ✅ Working | Shows real responses |
| Database (PostgreSQL) | ⏳ Not Connected | Schema ready |
| Kafka Streaming | ❌ Not Started | Workers empty |

---

## 📝 Testing The Complete Flow

### Test 1: Technical Question

1. Go to: http://localhost:3000/support
2. Fill form:
   - Name: Test User
   - Email: test@example.com
   - Subject: How to reset password?
   - Category: Account Management
   - Message: I forgot my password. How do I reset it?
3. Click Submit
4. See the AI response immediately
5. Click "Track Your Ticket" to view conversation

### Test 2: Pricing Question (Should Escalate)

1. Go to: http://localhost:3000/support
2. Fill form:
   - Name: Sales Team
   - Email: sales@corp.com
   - Subject: Enterprise Pricing
   - Category: Billing Question
   - Message: What are your enterprise pricing options?
3. Click Submit
4. See escalation response

### Test 3: View Ticket Status

1. Go to: http://localhost:3000/track?id=YOUR_TICKET_ID
2. See full conversation history
3. See the AI response

---

## 🎯 What's Working Now

✅ **Complete End-to-End Flow:**
- Form submission → Agent processing → Response → Ticket tracking

✅ **AI Agent Processing:**
- Creates tickets automatically
- Searches knowledge base
- Detects escalation triggers
- Generates channel-appropriate responses

✅ **Frontend Integration:**
- Beautiful support form
- Real-time validation
- Success page with ticket ID
- Ticket tracking page with conversation history

✅ **Backend API:**
- POST /support/submit - Processes through agent
- GET /support/ticket/{id} - Returns ticket with response
- GET /metrics/summary - Returns system metrics

---

## 🚀 Next Steps (If You Want to Continue)

1. **Connect PostgreSQL Database** - Persist tickets across restarts
2. **Implement Kafka Streaming** - Event-driven processing
3. **Add Real Channel Integrations** - Gmail API, Twilio WhatsApp
4. **Deploy to Production** - Docker + Kubernetes

---

## 💡 Quick Reference

| URL | Purpose |
|-----|---------|
| http://localhost:3000 | Home page |
| http://localhost:3000/support | Submit support request |
| http://localhost:3000/track | Track ticket status |
| http://localhost:3000/analytics | View analytics |
| http://localhost:8000 | Backend API |
| http://localhost:8000/docs | API documentation (Swagger) |
| http://localhost:8000/health | Health check |

---

**Status:** ✅ Complete workflow working end-to-end!
