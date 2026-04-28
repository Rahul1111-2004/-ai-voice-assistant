import tkinter as tk
from tkinter import scrolledtext
from tkinter import ttk
import threading
from src.assistant_core import AssistantCore
from src import config

class AssistantGUI:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{config.ASSISTANT_NAME} AI Controller")
        self.root.geometry("600x500")
        self.root.configure(bg="#2c3e50")
        
        self.assistant = AssistantCore(use_wake_word=True)
        self.assistant_thread = None

        self.setup_ui()
        
    def setup_ui(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TButton', font=('Segoe UI', 10, 'bold'))

        # Header
        header_frame = tk.Frame(self.root, bg="#34495e", pady=15)
        header_frame.pack(fill=tk.X)
        self.lbl_title = tk.Label(header_frame, text=f"{config.ASSISTANT_NAME} Control Panel", font=("Segoe UI", 16, "bold"), bg="#34495e", fg="white")
        self.lbl_title.pack()

        self.lbl_state = tk.Label(header_frame, text="State: Offline", font=("Segoe UI", 10, "italic"), bg="#34495e", fg="#1abc9c")
        self.lbl_state.pack()

        # Transcript Area
        self.txt_transcript = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, font=("Consolas", 10), bg="#ecf0f1", fg="#2c3e50")
        self.txt_transcript.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        self.txt_transcript.insert(tk.END, "System Ready...\n")
        self.txt_transcript.config(state=tk.DISABLED)

        # Controls
        ctrl_frame = tk.Frame(self.root, bg="#2c3e50", pady=10)
        ctrl_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.btn_start = ttk.Button(ctrl_frame, text="Start Assistant", command=self.start_assistant)
        self.btn_start.pack(side=tk.LEFT, padx=30)
        
        self.btn_stop = ttk.Button(ctrl_frame, text="Stop Assistant", command=self.stop_assistant, state=tk.DISABLED)
        self.btn_stop.pack(side=tk.RIGHT, padx=30)

    def log_message(self, speaker, text, color="black"):
        self.txt_transcript.config(state=tk.NORMAL)
        msg = f"[{speaker}] {text}\n\n"
        self.txt_transcript.insert(tk.END, msg)
        self.txt_transcript.see(tk.END)
        self.txt_transcript.config(state=tk.DISABLED)

    def gui_update_state(self, state_text):
        # Must be called thread-safe ideally, Tkinter mostly handles basic string updates fine
        self.lbl_state.config(text=f"State: {state_text}")

    def gui_on_transcription(self, user_text, ai_response):
        self.log_message("User", user_text, color="#e74c3c")
        self.log_message(config.ASSISTANT_NAME, ai_response, color="#2980b9")

    def start_assistant(self):
        self.btn_start.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL)
        self.txt_transcript.config(bg="#ffffff")
        self.log_message("System", "Starting AI loop thread...")
        
        self.assistant.set_callbacks(self.gui_update_state, self.gui_on_transcription)
        
        self.assistant_thread = threading.Thread(target=self.assistant.run, daemon=True)
        self.assistant_thread.start()

    def stop_assistant(self):
        self.btn_stop.config(state=tk.DISABLED)
        self.assistant.stop()
        self.lbl_state.config(text="State: Offline (Shutting down...)")
        self.btn_start.config(state=tk.NORMAL)
        self.txt_transcript.config(bg="#ecf0f1")

def main():
    root = tk.Tk()
    app = AssistantGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
