import time
from src.utils.logger import get_logger
from src.modules.stt_module import stt_engine
from src.modules.tts_module import tts_engine
from src.modules.nlp_module import nlp_engine
from src.modules.command_executor import executor_engine
from src.modules.ai_module import ai_engine
from src import config

logger = get_logger("AssistantCore")

class AssistantCore:
    def __init__(self, use_wake_word=True):
        self.use_wake_word = use_wake_word
        self.is_running = True
        # For GUI callbacks
        self.on_state_change = None
        self.on_transcription = None

    def set_callbacks(self, on_state_change, on_transcription):
        self.on_state_change = on_state_change
        self.on_transcription = on_transcription

    def _update_state(self, state_text):
        if self.on_state_change:
             self.on_state_change(state_text)
        logger.info(f"State: {state_text}")

    def _notify_transcription(self, user_text, ai_response):
        if self.on_transcription:
            self.on_transcription(user_text, ai_response)

    def run(self):
        self._update_state("Initializing...")
        tts_engine.speak(f"Hello, I am {config.ASSISTANT_NAME}. I am coming online.")
        
        while self.is_running:
            try:
                if self.use_wake_word:
                    self._update_state(f"Waiting for wake word '{config.WAKE_WORDS[0]}'...")
                    stt_engine.listen_for_wake_word()
                    tts_engine.speak("I'm listening.")
                
                self._update_state("Listening for command...")
                user_input = stt_engine.listen_and_recognize(timeout=8, phrase_time_limit=10)
                
                if not user_input:
                    # Retry once silently or go back to sleep
                    continue
                
                self._update_state("Processing...")
                
                # Check for NLP intent
                intent_data = nlp_engine.get_intent_and_entities(user_input)
                intent = intent_data.get("intent")
                
                response_text = ""
                
                if intent == "general_conversation":
                    # Pass to LLM
                    response_text = ai_engine.generate_response(user_input)
                    tts_engine.speak(response_text)
                else:
                    # Execute deterministic command
                    res = executor_engine.execute(intent_data)
                    if res == "EXIT":
                        self.is_running = False
                        break
                    if res: # Might be purely action based
                        response_text = res
                        
                self._notify_transcription(user_input, response_text or "[Action Executed Silently]")
                
            except KeyboardInterrupt:
                logger.info("Keyboard interrupt received. Shutting down...")
                self.is_running = False
            except Exception as e:
                logger.error(f"Core loop error: {e}")
                time.sleep(1) # Prevent tight crash loops

    def stop(self):
        self.is_running = False
        tts_engine.speak("Shutting down core systems. Goodbye.")
