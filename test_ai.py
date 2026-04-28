import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from src.modules.ai_module import ai_engine
import google.generativeai as genai

from src.modules.ai_module import ai_engine
import google.generativeai as genai

ai_engine.model = genai.GenerativeModel('gemini-2.0-flash')
ai_engine.chat_session = ai_engine.model.start_chat(history=[])

response = ai_engine.generate_response("Hello, are you there?")
print("Response:", response)
