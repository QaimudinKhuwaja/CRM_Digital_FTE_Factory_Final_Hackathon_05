# Google Gemini API Quick Start Guide

## Get Your Free Gemini API Key

### Step 1: Visit Google AI Studio

Go to: **https://makersuite.google.com/app/apikey**

### Step 2: Sign In

Sign in with your Google account (Gmail).

### Step 3: Create API Key

1. Click **"Create API Key"**
2. Select a Google Cloud project or create a new one
3. Copy your API key (it starts with `AIza...`)

**Important:** Save your API key securely. You'll need it for the `.env` file.

### Step 4: Add to Environment File

Create or update `production/.env`:

```bash
# Required
GEMINI_API_KEY=AIza-your-actual-api-key-here

# Optional (defaults shown)
GEMINI_MODEL=gemini-pro
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=2048
```

---

## Test Your API Key

### Option 1: Python Test

```bash
# Install Gemini SDK
pip install google-generativeai

# Create test file: test_gemini.py
cat > test_gemini.py << 'EOF'
import google.generativeai as genai

# Configure with your API key
genai.configure(api_key="YOUR_API_KEY_HERE")

# Create model
model = genai.GenerativeModel('gemini-pro')

# Test message
response = model.generate_content("Hello! I'm building a customer support bot. What can you help me with?")

print("Gemini Response:")
print(response.text)
EOF

# Run test
python test_gemini.py
```

### Option 2: Docker Compose Test

```bash
cd production

# Start services
docker-compose up -d

# Test the API endpoint
curl http://localhost:8000/health
```

---

## Gemini API Pricing

**Free Tier:**
- 60 requests per minute (free)
- 1,500 requests per day (free)
- Perfect for development and testing

**Paid Tier:**
- $0.00025 per 1K characters (input)
- $0.0005 per 1K characters (output)
- Much cheaper than OpenAI for most use cases

**Reference:** https://ai.google.dev/pricing

---

## Available Models

| Model | Best For | Max Tokens |
|-------|----------|------------|
| `gemini-pro` | Text-only tasks (recommended) | 32,768 |
| `gemini-1.5-pro` | Latest model, better reasoning | 1,048,576 |
| `gemini-1.5-flash` | Fast, lightweight tasks | 1,048,576 |

**Recommendation:** Use `gemini-pro` for customer support (good balance of speed and quality).

---

## Configuration Options

### Temperature (Creativity)

```bash
GEMINI_TEMPERATURE=0.0  # Very focused, deterministic
GEMINI_TEMPERATURE=0.7  # Balanced (default)
GEMINI_TEMPERATURE=1.0  # More creative, varied responses
```

**For customer support:** Use 0.5-0.7 for consistent, helpful responses.

### Max Output Tokens

```bash
GEMINI_MAX_TOKENS=2048   # Default (good for most responses)
GEMINI_MAX_TOKENS=4096   # Longer, detailed responses
GEMINI_MAX_TOKENS=8192   # Very long responses (gemini-1.5-pro only)
```

---

## Troubleshooting

### Error: "API_KEY_INVALID"

**Solution:**
1. Verify API key starts with `AIza...`
2. Check for extra spaces in `.env` file
3. Restart Docker containers after changing `.env`

### Error: "QUOTA_EXCEEDED"

**Solution:**
1. Check usage at https://makersuite.google.com
2. Wait for quota to reset (per-minute or per-day)
3. Request quota increase if needed

### Error: "MODEL_NOT_FOUND"

**Solution:**
1. Use `gemini-pro` (most widely available)
2. Check model availability in your region
3. Update to latest SDK: `pip install -U google-generativeai`

---

## Useful Links

- **API Key Management:** https://makersuite.google.com/app/apikey
- **Gemini Documentation:** https://ai.google.dev/docs
- **Python SDK:** https://github.com/google/generative-ai-python
- **Pricing:** https://ai.google.dev/pricing
- **Models:** https://ai.google.dev/models/gemini

---

## Next Steps

1. ✅ Get Gemini API key
2. ✅ Add to `.env` file
3. ✅ Test with Python script
4. ✅ Start Docker Compose
5. ✅ Test customer support agent

**Ready to proceed!** 🚀
