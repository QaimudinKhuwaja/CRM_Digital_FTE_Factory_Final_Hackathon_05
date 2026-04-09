import google.generativeai as genai
import os
from dotenv import load_dotenv
      
      # Load environment variables
     load_dotenv() 
     
     # Configure Gemini
      genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    
     # Test the model
      model = genai.GenerativeModel('gemini-pro')
      response = model.generate_content("Hello! I'm building a customer support bot. What can you help me with?")
     
     print("✅ Gemini API Connection Successful!")
     print("\nResponse:")
     print(response.text)