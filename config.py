import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Retrieve API credentials
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# Check whether credentials are available
if not DISCORD_TOKEN:
    raise ValueError("Discord token is missing!")

if not OPENROUTER_API_KEY:
    raise ValueError("OpenRouter API key is missing!")

print("Configuration loaded successfully!")
