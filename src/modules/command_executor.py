import datetime
import webbrowser
import os
import pywhatkit
import requests
from src.utils.logger import get_logger
from src.modules.tts_module import tts_engine

logger = get_logger("CommandExecutor")

class CommandExecutor:
    def __init__(self):
        pass

    def execute(self, intent_data):
        intent = intent_data.get("intent")
        entities = intent_data.get("entities", {})
        original_text = intent_data.get("original_text", "")
        
        logger.info(f"Executing intent: {intent}")

        if intent == "check_time":
            now = datetime.datetime.now().strftime("%I:%M %p")
            response = f"The time is {now}."
            tts_engine.speak(response)
            return response
            
        elif intent == "check_date":
            today = datetime.datetime.now().strftime("%B %d, %Y")
            response = f"Today's date is {today}."
            tts_engine.speak(response)
            return response
            
        elif intent == "play_youtube":
            query = entities.get("query", "current news")
            response = f"Playing {query} on YouTube."
            tts_engine.speak(response)
            try:
                pywhatkit.playonyt(query)
            except Exception as e:
                logger.error(f"Failed to play youtube: {e}")
                tts_engine.speak("I couldn't play the video on YouTube.")
            return response

        elif intent == "web_search":
            query = entities.get("query", "")
            if not query:
                response = "What would you like me to search for?"
                tts_engine.speak(response)
                return response
            
            response = f"Searching the web for {query}."
            tts_engine.speak(response)
            try:
                pywhatkit.search(query)
            except Exception as e:
                logger.error(f"Failed to search web: {e}")
                tts_engine.speak("Sorry, the web search failed.")
            return response
            
        elif intent == "open_website":
            site = entities.get("query", "")
            # Basic formatting
            if not site.endswith(".com") and not site.endswith(".org"):
                site += ".com"
            site = site.replace(" ", "")
            url = f"https://www.{site}"
            response = f"Opening {site}."
            tts_engine.speak(response)
            webbrowser.open(url)
            return response

        elif intent == "open_application":
            app = entities.get("application", "")
            response = f"Opening {app}."
            tts_engine.speak(response)
            
            app_lower = app.lower().strip()
            app_map = {
                "visual studio code": "code",
                "vs code": "code",
                "vscode": "code",
                "chrome": "chrome",
                "google chrome": "chrome",
                "notepad": "notepad",
                "calculator": "calc",
                "word": "winword",
                "excel": "excel",
                "powerpoint": "powerpnt",
                "edge": "msedge",
                "command prompt": "cmd",
                "terminal": "wt",
                "file explorer": "explorer"
            }
            exe_name = app_map.get(app_lower, app)
            
            try:
                 os.system(f"start {exe_name}")
            except Exception as e:
                 logger.error(f"Failed to open app {app}: {e}")
                 tts_engine.speak(f"I don't know how to open {app}.")
            return response

        elif intent == "get_weather":
            location = entities.get("location", "your location")
            # If location wasn't extracted by NLP, try to parse it from text
            if location == "your location" and " in " in original_text:
                location = original_text.split(" in ")[-1].strip()
                
            query_loc = location if location != "your location" else ""
            
            try:
                url = f"https://wttr.in/{query_loc}?format=%l:+%C,+with+a+temperature+of+%t"
                res = requests.get(url, timeout=5)
                if res.status_code == 200:
                    text_resp = res.text.strip()
                    if "<html" not in text_resp:
                        response = f"Current weather: {text_resp}."
                    else:
                        response = f"I couldn't retrieve the weather for {location} right now due to server limits."
                else:
                    response = f"I couldn't retrieve the weather for {location} right now."
            except Exception as e:
                logger.error(f"Weather fetch error: {e}")
                response = "I'm sorry, I couldn't reach the weather service."
                
            tts_engine.speak(response)
            return response
            
        elif intent == "send_whatsapp":
            response = "Sending WhatsApp messages requires me to know the contact number and message. Currently this requires manual setup in the code."
            tts_engine.speak(response)
            return response
            
        elif intent == "exit":
            response = "Goodbye! Have a nice day."
            tts_engine.speak(response)
            return "EXIT"
            
        return None

executor_engine = CommandExecutor()
