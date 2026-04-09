import google.genai as genai
import os

print("🔍 Getting API key from environment...")

# Try to get API key from environment
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    # Try to read from .env file directly
    try:
        with open('.env', 'r') as f:
            for line in f:
                if line.startswith('GEMINI_API_KEY='):
                    api_key = line.split('=', 1)[1].strip()
                    break
    except:
        pass

if not api_key:
    print("❌ Error: GEMINI_API_KEY not found!")
    print("   Please check your .env file")
    exit(1)

print(f"✅ API Key loaded (first 10 chars: {api_key[:10]}...)")

print("\n🔧 Configuring Gemini Client...")
client = genai.Client(api_key=api_key)

print("📡 Testing connection to Gemini API...")

# Try the latest available models (from your list)
models_to_try = [
    'gemini-2.5-flash',  # Fast and efficient
    'gemini-2.5-pro',    # Most capable
    'gemini-2.0-flash',  # Previous stable version
]

for model_name in models_to_try:
    try:
        print(f"\n🤖 Trying model: {model_name}...")
        response = client.models.generate_content(
            model=model_name,
            contents="Hello! I'm building a customer support bot. What can you help me with? Please give me a brief answer."
        )
        print(f"\n✅ SUCCESS with {model_name}!\n")
        print("📝 Response:")
        print("=" * 60)
        print(response.text)
        print("=" * 60)
        
        # Save the working model name for future use
        print(f"\n💡 Recommended model for your .env file:")
        print(f"   GEMINI_MODEL={model_name}")
        break
        
    except Exception as e:
        print(f"   ❌ Failed: {str(e)[:100]}...")
        continue
else:
    print("\n❌ All models failed to generate content")
    print("\nTrying with gemini-flash-latest...")
    try:
        response = client.models.generate_content(
            model='gemini-flash-latest',
            contents="Hello!"
        )
        print("\n✅ SUCCESS!\n")
        print(response.text)
    except Exception as final_error:
        print(f"\n❌ Final attempt failed: {final_error}")
