import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv('GOOGLE_API_KEY')
print(f"API Key loaded: {api_key[:10]}..." if api_key else "No API key found")

# Configure the API
genai.configure(api_key=api_key)

# List available models
print("\nAvailable models:")
try:
    for model in genai.list_models():
        if 'generateContent' in model.supported_generation_methods:
            print(f"- {model.name}")
except Exception as e:
    print(f"Error listing models: {e}")

# Test with a simple prompt
print("\nTesting model...")
try:
    model = genai.GenerativeModel('gemini-1.5-flash-latest')
    response = model.generate_content("Say 'Hello, the API is working!'")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error with gemini-1.5-flash-latest: {e}")

    # Try alternative model name
    print("\nTrying alternative model name...")
    try:
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content("Say 'Hello, the API is working!'")
        print(f"Response: {response.text}")
    except Exception as e2:
        print(f"Error with gemini-pro: {e2}")
