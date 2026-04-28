const orbContainer = document.getElementById('orb-container');
const transcriptItem = document.getElementById('transcript');
const canvas = document.getElementById('visualizer');
const ctx = canvas.getContext('2d');
const clockEl = document.getElementById('clock');

// --- Clock Logic ---
function updateClock() {
    const now = new Date();
    clockEl.innerText = now.toLocaleTimeString('en-US', { hour12: false });
}
setInterval(updateClock, 1000);
updateClock();

// --- Waveform Visualizer ---
let animationId;
let currentState = 'idle'; // idle, listening, thinking, speaking

const stateParams = {
    idle: { amplitude: 10, speed: 0.05, color: '#00f0ff', lineW: 2 },
    listening: { amplitude: 40, speed: 0.15, color: '#8a2be2', lineW: 3 },
    thinking: { amplitude: 5, speed: 0.2, color: '#ff66cc', lineW: 2 },
    speaking: { amplitude: 60, speed: 0.3, color: '#00ffff', lineW: 4 }
};

let timeVar = 0;

function resizeCanvas() {
    canvas.width = canvas.parentElement.clientWidth;
    canvas.height = canvas.parentElement.clientHeight;
}
window.addEventListener('resize', resizeCanvas);
resizeCanvas();

function drawWaveform() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    const params = stateParams[currentState];
    const width = canvas.width;
    const height = canvas.height;
    const centerY = height / 2;
    
    // Create dual waveforms for a cooler effect
    for (let wave = 0; wave < 2; wave++) {
        ctx.beginPath();
        ctx.lineWidth = params.lineW - wave;
        ctx.strokeStyle = params.color;
        
        // Add glow
        ctx.shadowBlur = 15;
        ctx.shadowColor = params.color;
        
        let offset = wave * 2 * Math.PI;
        
        for (let x = 0; x < width; x++) {
            // Apply a window function so edges taper off
            const taper = Math.sin((x / width) * Math.PI);
            
            // Generate multiple sine waves for complexity
            const noise = currentState === 'speaking' || currentState === 'listening' ? Math.random() * 5 : 0;
            const y = centerY + 
                Math.sin(x * 0.02 + timeVar + offset) * params.amplitude * taper +
                Math.sin(x * 0.05 - timeVar * 2 + offset) * (params.amplitude/2) * taper +
                (Math.random() - 0.5) * noise;
            
            if (x === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }
        ctx.stroke();
    }
    
    timeVar += params.speed;
    animationId = requestAnimationFrame(drawWaveform);
}
drawWaveform();

// --- WebSocket Integration ---
const wsParams = { protocol: window.location.protocol === 'https:' ? 'wss:' : 'ws:', host: window.location.host || 'localhost:8080' };
let ws = null;
let isSessionActive = false;
const sessionBtn = document.getElementById('session-btn');
const systemStatusText = document.querySelector('.system-status .status-text');

function connectWebSocket() {
    ws = new WebSocket(`${wsParams.protocol}//${wsParams.host}/ws`);
    
    ws.onopen = () => {
        console.log("WebSocket connected.");
        systemStatusText.innerText = "SYSTEM ONLINE";
    };
    
    ws.onclose = () => {
        console.log("WebSocket disconnected. Retrying...");
        systemStatusText.innerText = "SYSTEM OFFLINE";
        setAssistantState('idle');
        isSessionActive = false;
        sessionBtn.innerText = "START SESSION";
        setTimeout(connectWebSocket, 3000);
    };
    
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.type === "state_update") {
            setAssistantState(data.ui_state, data.state_text);
        } else if (data.type === "status") {
            console.log("Status: " + data.message);
            if(data.message.includes("started")) {
                isSessionActive = true;
                sessionBtn.innerText = "STOP SESSION";
            } else if (data.message.includes("stopped")) {
                isSessionActive = false;
                sessionBtn.innerText = "START SESSION";
                setAssistantState('idle', "System standing by...");
            }
        } else if (data.type === "transcript") {
            const uiText = `<p class="user-msg" style="color:#aaa; font-style:italic;">👤 ${data.user_text}</p><p class="ai-msg" style="margin-bottom:15px; border-bottom:1px solid rgba(255,255,255,0.1); padding-bottom:15px;">🤖 ${data.ai_response}</p>`;
            transcriptItem.innerHTML += uiText;
            // auto scroll
            const rightData = document.querySelector('.right-data');
            rightData.scrollTop = rightData.scrollHeight;
        } else if (data.type === "system_stats") {
            document.getElementById('sys-cpu').innerText = data.cpu + '%';
            document.getElementById('sys-mem').innerText = data.mem + 'GB';
            // Ping latency fake or could implement real
            document.getElementById('sys-net').innerText = '12ms';
        }
    };
}
connectWebSocket();

function toggleSession() {
    if (!ws || ws.readyState !== WebSocket.OPEN) return;
    if (!isSessionActive) {
        ws.send(JSON.stringify({ action: 'start' }));
    } else {
        ws.send(JSON.stringify({ action: 'stop' }));
    }
}

// --- State Management ---
function setAssistantState(newState, customMsg=null) {
    if (!stateParams[newState]) return;
    
    currentState = newState;
    orbContainer.setAttribute('data-state', newState);
    
    // Update status text separately from transcript history
    if (customMsg) {
        document.getElementById('status-text').innerText = customMsg;
    }
    
    // Add logic if thinking
    if (newState === 'thinking') {
        const rings = orbContainer.querySelectorAll('.ring');
        rings.forEach(r => r.style.opacity = '1');
    } else {
        const rings = orbContainer.querySelectorAll('.ring');
        rings.forEach(r => r.style.opacity = '0');
    }

    console.log(`Assistant state changed to: ${newState.toUpperCase()}`);
}

// Initial state
setAssistantState('idle', "System standing by...");
