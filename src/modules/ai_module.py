import google.generativeai as genai
from src import config
from src.utils.logger import get_logger

logger = get_logger("AIModule")

class AIModule:
    def __init__(self):
        self.api_key = config.GEMINI_API_KEY
        self.model = None
        self.chat_session = None
        
        if not self.api_key:
            logger.warning("GEMINI_API_KEY is missing. Conversational AI fallback will not work.")
        else:
            try:
                genai.configure(api_key=self.api_key)
                # Use available gemini-2.5-flash model for text
                self.model = genai.GenerativeModel('gemini-2.5-flash')
                self.chat_session = self.model.start_chat(history=[])
                logger.info("Gemini AI Model initialized effectively.")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini AI: {e}")

    def generate_response(self, text):
        """Generates conversational response for general queries."""
        if not self.model or not self.chat_session:
             return "I'm sorry, my conversational AI module is not configured. Please add a Gemini API key."
             
        try:
            logger.info(f"Asking AI: {text}")
            # We prompt the AI to act as a voice assistant: concise responses
            prompt = f"You are a helpful, conversational voice assistant named {config.ASSISTANT_NAME}. The user says: '{text}'. Respond concisely and naturally, as your response will be spoken aloud via text-to-speech."
            response = self.chat_session.send_message(prompt)
            # Remove any asterisks or markdown to ensure clean Text-To-Speech
            clean_text = response.text.replace("*", "").replace("#", "")
            return clean_text
        except Exception as e:
            logger.error(f"Gemini API Error: {e}")
            return "I'm currently having trouble connecting to my AI brain."

ai_engine = AIModule()
