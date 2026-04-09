# 🚀 Quick Setup Guide (After Cloning from GitHub)

## ⚠️ IMPORTANT: Before Running the Project

The code on GitHub does **NOT** include any credentials or secrets. You need to set up your own.

---

## 🔐 Step 1: Create Environment File

```bash
cd production
copy .env.example .env
```

Edit `.env` and fill in your actual values:

### **Required** (Must set):
```bash
POSTGRES_PASSWORD=your_secure_password_here
GEMINI_API_KEY=your_gemini_api_key_here
```

### **Optional** (Set as needed):
```bash
OPENAI_API_KEY=your_openai_api_key
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
ADMIN_EMAIL=admin@yourcompany.com
GRAFANA_ADMIN_PASSWORD=your_grafana_password
ALERTMANAGER_SMTP_PASSWORD=your_smtp_password
```

---

## 📧 Step 2: Set Up Gmail Credentials (If Using Email Channel)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Client ID and Client Secret)
5. Download the JSON file
6. Save it as: `production/credentials/gmail-credentials.json`

⚠️ **This file is gitignored** - it will never be committed to GitHub.

---

## 🐳 Step 3: Start Services

### Option A: Local Development
```bash
cd production
docker-compose up -d postgres
```

### Option B: All Services (Including Kafka, Workers, API)
```bash
cd production
docker-compose up -d
```

### Option C: With Monitoring
```bash
cd production
docker-compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d
```

---

## 🗄️ Step 4: Initialize Database

```bash
cd production
python scripts/load_db.py
```

---

## ✅ Step 5: Verify Setup

```bash
# Check if services are running
docker-compose ps

# Check API health
curl http://localhost:8000/health

# Check database connection
docker-compose exec postgres pg_isready -U fte_user
```

---

## 🔧 Troubleshooting

### Error: "POSTGRES_PASSWORD environment variable must be set"
- Make sure your `.env` file exists in the `production/` folder
- Verify `POSTGRES_PASSWORD` is set (not empty)

### Error: "Connection refused" to database
- Check if PostgreSQL container is running: `docker-compose ps`
- Wait 10-20 seconds for database to fully start

### Gmail credentials not working
- Ensure the file is at: `production/credentials/gmail-credentials.json`
- Verify OAuth scopes include Gmail API
- Check that Gmail API is enabled in Google Cloud Console

---

## 📚 Additional Resources

- **Security Audit**: See `SECURITY-AUDIT.md` for full details
- **Environment Template**: See `production/.env.example` for all variables
- **Main Documentation**: See `README.md` for project overview

---

**Last Updated**: 2026-04-09
