# find_model.py
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

print("Available models for generateContent:")
print("-" * 50)

try:
    models = client.models.list()
    for model in models:
        if 'generateContent' in str(model.supported_actions):
            print(f"✓ {model.name}")
except Exception as e:
    print(f"Error: {e}")