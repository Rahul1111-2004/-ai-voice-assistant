# Voice-Controlled AI Assistant

A modular, Python-based Voice Assistant capable of speech recognition, natural language processing, command execution (web searches, playing YouTube, etc.), and conversational AI powered by Google Gemini.

## Features
- **Speech-to-Text**: Continuous wake-word listening and voice transcription.
- **Text-to-Speech**: Spoken responses using `pyttsx3`.
- **NLP**: Basic intent detection and entity extraction.
- **Action Execution**: Web search, opening sites/applications, checking time.
- **Conversational AI**: Fallback to Google Gemini for general conversation.
- **GUI**: Tkinter-based interactive controller interface.

## Setup Requirements

1. **Python 3.10+** is recommended.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. (Optional but recommended) Install the English spaCy model for better NLP:
   ```bash
   python -m spacy download en_core_web_sm
   ```

## Configuration
1. Create a `.env` file in the root folder (or `src/` folder) and add your Gemini API Key if you want conversational AI:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```
2. You can tweak speech speeds and assistant name in `src/config.py`.

## Running the Assistant
You can run the Tkinter GUI which will handle the background AI loop:
```bash
python main.py
```

## Supported Commands
Try saying:
- "Hey Bob" (wake word)
- "What time is it?"
- "Play smooth jazz on youtube"
- "Search for python tutorials"
- "Open github website"
- "Who was the first president?" (General AI conversation)
