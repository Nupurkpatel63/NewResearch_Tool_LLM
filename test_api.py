
from dotenv import load_dotenv
import os

# Load API keys from .env
load_dotenv()

groq_key = os.getenv("GROQ_API_KEY")
news_key = os.getenv("NEWS_API_KEY")

if groq_key:
    print("Groq API Key loaded successfully!")
else:
    print("Groq API Key is missing!")

if news_key:
    print("NewsAPI Key loaded successfully!")
else:
    print("NewsAPI Key is missing!")
