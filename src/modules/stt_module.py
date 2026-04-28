import speech_recognition as sr
from src.utils.logger import get_logger
from src import config
from src.modules import tts_module

logger = get_logger("STTModule")

class STTModule:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        # Initial threshold configuration
        self.recognizer.energy_threshold = config.ENERGY_THRESHOLD
        self.recognizer.dynamic_energy_threshold = config.DYNAMIC_ENERGY_THRESHOLD
        self.recognizer.pause_threshold = config.PAUSE_THRESHOLD
        
    def listen_and_recognize(self, timeout=None, phrase_time_limit=10, background_noise_calibration=True):
        """
        Listens to the microphone and converts speech to text.
        Returns the recognized string or None if it fails.
        """
        try:
            with sr.Microphone() as source:
                if background_noise_calibration:
                    logger.info("Calibrating for ambient noise...")
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                logger.info("Listening...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                
                logger.info("Recognizing using Google Web Speech API...")
                text = self.recognizer.recognize_google(audio)
                logger.info(f"User said: {text}")
                return text.lower()
                
        except sr.WaitTimeoutError:
            logger.debug("Listening timed out.")
            return None
        except sr.UnknownValueError:
            logger.warning("Speech Recognition could not understand audio.")
            return None
        except sr.RequestError as e:
            logger.error(f"Could not request results from Speech Recognition service; {e}")
            tts_module.speak("I am having trouble connecting to the speech recognition service.")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during STT: {e}")
            return None

    def listen_for_wake_word(self):
        """Continuously listens until the wake word is detected."""
        logger.info(f"Listening for wake words: {config.WAKE_WORDS}")
        while True:
            text = self.listen_and_recognize(timeout=5, phrase_time_limit=3, background_noise_calibration=False)
            if text:
                for wake_word in config.WAKE_WORDS:
                    if wake_word in text:
                        logger.info(f"Wake word '{wake_word}' detected!")
                        return True
# Singleton instance
stt_engine = STTModule()
