import spacy
from src.utils.logger import get_logger

logger = get_logger("NLPModule")

class NLPModule:
    def __init__(self):
        try:
            # We try to load a small English model. If not available, fallback to basic intent mapping
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("spaCy model loaded successfully.")
        except OSError:
            logger.warning("spaCy 'en_core_web_sm' model not found. Using regex/keyword fallback.")
            self.nlp = None

    def get_intent_and_entities(self, text):
        """
        Parses the text and tries to extract the primary intent and relevant entities.
        Returns a dict: {"intent": str, "entities": dict, "original_text": str}
        """
        text = text.lower().strip()
        result = {"intent": "unknown", "entities": {}, "original_text": text}
        
        # 1. Basic Keyword Matching (Fast Intent Recognition)
        if "time" in text or "what is the time" in text:
            result["intent"] = "check_time"
            return result
        elif "date" in text or "what is the date" in text:
            result["intent"] = "check_date"
            return result
        elif "play" in text and ("youtube" in text or "song" in text):
            result["intent"] = "play_youtube"
            # Extract what to play roughly
            song = text.replace("play", "").replace("on youtube", "").strip()
            result["entities"]["query"] = song
            return result
        elif "search" in text or "google" in text:
            result["intent"] = "web_search"
            query = text.replace("search", "").replace("for", "").replace("on google", "").strip()
            result["entities"]["query"] = query
            return result
        elif "open" in text and ("website" in text or "site" in text or ".com" in text):
            result["intent"] = "open_website"
            site = text.replace("open", "").replace("website", "").strip()
            result["entities"]["query"] = site
            return result
        elif "open" in text:
             result["intent"] = "open_application"
             app = text.replace("open", "").strip()
             result["entities"]["application"] = app
             return result
        elif "weather" in text:
            result["intent"] = "get_weather"
            # Attempt to find location using spacy
            if self.nlp:
                doc = self.nlp(text)
                for ent in doc.ents:
                    if ent.label_ in ["GPE", "LOC"]:
                        result["entities"]["location"] = ent.text
            return result
        elif "whatsapp" in text or "send message" in text:
            result["intent"] = "send_whatsapp"
            # Complex extraction needed, fallback to AI conversation if failed
            return result
        elif "exit" in text or "quit" in text or "goodbye" in text or "stop" in text:
             result["intent"] = "exit"
             return result
        
        # 2. If no basic keyword matches, it might be a general query for the AI module
        result["intent"] = "general_conversation"
        return result

nlp_engine = NLPModule()
