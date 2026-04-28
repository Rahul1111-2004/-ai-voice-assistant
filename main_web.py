import asyncio
import threading
import subprocess
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
import json

from src.assistant_core import AssistantCore
from src import config

app = FastAPI()
clients = set()
main_loop = None

# Initialize assistant
assistant = AssistantCore(use_wake_word=False)
assistant_thread = None

async def push_system_stats():
    while True:
        try:
            try:
                cpu_out = subprocess.getoutput("wmic cpu get loadpercentage")
                cpu_val = cpu_out.split()[1]
                cpu = int(cpu_val)
            except:
                cpu = 0
            try:
                mem_out = subprocess.getoutput("wmic OS get FreePhysicalMemory,TotalVisibleMemorySize /Value")
                lines = mem_out.strip().split('\n')
                free_kb = 0
                total_kb = 0
                for line in lines:
                    if "FreePhysicalMemory" in line:
                        free_kb = int(line.split('=')[1])
                    elif "TotalVisibleMemorySize" in line:
                        total_kb = int(line.split('=')[1])
                used_kb = total_kb - free_kb
                mem_gb = round(used_kb / (1024**2), 1)
            except:
                mem_gb = 0.0
            broadcast({"type": "system_stats", "cpu": cpu, "mem": mem_gb})
        except Exception:
            pass
        await asyncio.sleep(2)

@app.on_event("startup")
def startup():
    global main_loop
    main_loop = asyncio.get_running_loop()
    main_loop.create_task(push_system_stats())

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.add(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            payload = json.loads(data)
            action = payload.get("action")
            
            if action == "start":
                start_assistant()
            elif action == "stop":
                stop_assistant()
    except WebSocketDisconnect:
        clients.remove(websocket)

def broadcast(message: dict):
    if not main_loop:
        return
        
    async def _broadcast():
        for client in list(clients):
            try:
                await client.send_json(message)
            except Exception:
                clients.discard(client)
                
    asyncio.run_coroutine_threadsafe(_broadcast(), main_loop)

def gui_update_state(state_text):
    print(f"[Core] {state_text}")
    
    # Map backend state string to UI state
    ui_state = "idle"
    lower_state = state_text.lower()
    if "listen" in lower_state or "wake word" in lower_state:
        ui_state = "listening"
    elif "process" in lower_state or "initialize" in lower_state:
        ui_state = "thinking"
    elif "speak" in lower_state:
        ui_state = "speaking"
        
    broadcast({
        "type": "state_update",
        "state_text": state_text,
        "ui_state": ui_state
    })

def gui_on_transcription(user_text, ai_response):
    print(f"[Transcript] User: {user_text} | AI: {ai_response}")
    # Simulate a speaking state shortly after
    broadcast({
        "type": "state_update",
        "state_text": "Speaking...",
        "ui_state": "speaking"
    })
    
    broadcast({
        "type": "transcript",
        "user_text": user_text,
        "ai_response": ai_response
    })

def start_assistant():
    global assistant_thread
    # Ensure it's not already running
    if assistant_thread is None or not assistant_thread.is_alive():
        assistant.is_running = True
        assistant.set_callbacks(gui_update_state, gui_on_transcription)
        assistant_thread = threading.Thread(target=assistant.run, daemon=True)
        assistant_thread.start()
        broadcast({"type": "status", "message": "Assistant started"})

def stop_assistant():
    assistant.stop()
    broadcast({"type": "status", "message": "Assistant stopped"})

# Mount the web_ui folder index.html so it serves static files
app.mount("/", StaticFiles(directory="web_ui", html=True), name="web_ui")

if __name__ == "__main__":
    print("=========================================")
    print(" Starting Web UI Backend on port 8080...")
    print(" Access it at: http://localhost:8080")
    print("=========================================")
    uvicorn.run(app, host="127.0.0.1", port=8080)
