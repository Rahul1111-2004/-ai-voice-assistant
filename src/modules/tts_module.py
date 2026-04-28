import pyttsx3
from src.utils.logger import get_logger
from src import config

logger = get_logger("TTSModule")

class TTSModule:
    def __init__(self):
        pass

    def speak(self, text):
        """Converts text to speech and plays it."""
        logger.info(f"Speaking: '{text}'")
        try:
            # Initialize engine per utterance to avoid COM background thread failures on Windows
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            if len(voices) > 0:
                engine.setProperty('voice', voices[0].id)
            
            engine.setProperty('rate', config.TTS_RATE)
            engine.setProperty('volume', config.TTS_VOLUME)
            
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            logger.error(f"Error during TTS speak: {e}")

# Singleton instance
tts_engine = TTSModule()

def speak(text):
    """Utility function to speak text using the singleton."""
    tts_engine.speak(text)

