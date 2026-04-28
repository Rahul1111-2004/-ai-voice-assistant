import os
from dotenv import load_dotenv

# Load environment variables from a .env file if present
load_dotenv()

# Basic assistant configuration
ASSISTANT_NAME = "Bob"
WAKE_WORDS = [ASSISTANT_NAME.lower(), "hey " + ASSISTANT_NAME.lower(), "hello " + ASSISTANT_NAME.lower()]

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Speech Recognition Settings
ENERGY_THRESHOLD = 300
DYNAMIC_ENERGY_THRESHOLD = True
PAUSE_THRESHOLD = 0.8

# Text-to-Speech Settings
TTS_RATE = 175  # Speed of speech
TTS_VOLUME = 1.0  # Volume (0.0 to 1.0)
