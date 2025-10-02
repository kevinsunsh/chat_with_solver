"""
Main FastAPI application for Poker GTO Solver
Provides REST API endpoints for voice input and natural language interaction
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import speech_recognition as sr
from pydub import AudioSegment
import os
import tempfile
from typing import Optional
import json

from poker_solver import GTOSolver, parse_cards, Card
from voice_processor import VoiceProcessor
from nlp_interface import NLPInterface

# Initialize FastAPI app
app = FastAPI(
    title="Poker GTO Solver",
    description="Voice-enabled Texas Hold'em GTO Solver with Natural Language Interface",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
solver = GTOSolver()
voice_processor = VoiceProcessor()
nlp_interface = NLPInterface()

# Global state for current hand
current_hand = {}


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main web interface"""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Poker GTO Solver - Voice Enabled</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
            color: #fff;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        header {
            text-align: center;
            padding: 40px 0;
        }
        
        h1 {
            font-size: 3em;
            margin-bottom: 10px;
            background: linear-gradient(45deg, #FFD700, #FFA500);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        .subtitle {
            font-size: 1.2em;
            color: #b0b0b0;
        }
        
        .main-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 40px;
        }
        
        @media (max-width: 768px) {
            .main-grid {
                grid-template-columns: 1fr;
            }
        }
        
        .card {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .card h2 {
            margin-bottom: 20px;
            color: #FFD700;
            font-size: 1.8em;
        }
        
        .input-section {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            color: #b0b0b0;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        input[type="text"], input[type="number"], select {
            width: 100%;
            padding: 12px;
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 8px;
            color: #fff;
            font-size: 1em;
            transition: all 0.3s;
        }
        
        input:focus, select:focus {
            outline: none;
            border-color: #FFD700;
            background: rgba(255, 255, 255, 0.15);
        }
        
        button {
            width: 100%;
            padding: 15px;
            background: linear-gradient(45deg, #FFD700, #FFA500);
            border: none;
            border-radius: 10px;
            color: #000;
            font-size: 1.1em;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s;
            margin-top: 10px;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(255, 215, 0, 0.4);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .voice-button {
            background: linear-gradient(45deg, #e74c3c, #c0392b);
            position: relative;
            overflow: hidden;
        }
        
        .voice-button.recording {
            animation: pulse 1.5s infinite;
        }
        
        @keyframes pulse {
            0%, 100% { box-shadow: 0 0 0 0 rgba(231, 76, 60, 0.7); }
            50% { box-shadow: 0 0 0 20px rgba(231, 76, 60, 0); }
        }
        
        #result {
            background: rgba(0, 0, 0, 0.3);
            border-radius: 10px;
            padding: 20px;
            margin-top: 20px;
            white-space: pre-wrap;
            font-family: 'Courier New', monospace;
            min-height: 100px;
            max-height: 400px;
            overflow-y: auto;
        }
        
        #handContext {
            background: rgba(0, 0, 0, 0.3);
            border-radius: 10px;
            padding: 15px;
            margin-top: 15px;
            font-size: 0.9em;
            color: #b0b0b0;
        }
        
        .full-width {
            grid-column: 1 / -1;
        }
        
        .status {
            padding: 10px;
            border-radius: 8px;
            margin-top: 10px;
            text-align: center;
            font-weight: bold;
        }
        
        .status.success {
            background: rgba(46, 204, 113, 0.2);
            border: 1px solid #2ecc71;
        }
        
        .status.error {
            background: rgba(231, 76, 60, 0.2);
            border: 1px solid #e74c3c;
        }
        
        .status.info {
            background: rgba(52, 152, 219, 0.2);
            border: 1px solid #3498db;
        }
        
        .emoji {
            font-size: 1.5em;
            margin-right: 10px;
        }
        
        #queryInput {
            margin-bottom: 10px;
        }
        
        .example-queries {
            margin-top: 15px;
            padding: 15px;
            background: rgba(0, 0, 0, 0.2);
            border-radius: 8px;
        }
        
        .example-queries h3 {
            font-size: 1em;
            margin-bottom: 10px;
            color: #FFD700;
        }
        
        .example-queries ul {
            list-style: none;
            padding-left: 0;
        }
        
        .example-queries li {
            padding: 5px 0;
            color: #b0b0b0;
            font-size: 0.9em;
        }
        
        .example-queries li:before {
            content: "→ ";
            color: #FFD700;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>♠️ Poker GTO Solver ♣️</h1>
            <p class="subtitle">Voice-Enabled Texas Hold'em Solver with AI Analysis</p>
        </header>
        
        <div class="main-grid">
            <!-- Voice Input Section -->
            <div class="card">
                <h2>🎤 Voice Input</h2>
                <p style="margin-bottom: 20px; color: #b0b0b0;">
                    Record your hand information using voice commands
                </p>
                
                <button id="recordButton" class="voice-button" onclick="toggleRecording()">
                    🎙️ Start Recording
                </button>
                
                <div id="voiceStatus" style="margin-top: 15px; text-align: center; color: #b0b0b0;">
                    Ready to record
                </div>
                
                <div style="margin-top: 20px; padding: 15px; background: rgba(0, 0, 0, 0.2); border-radius: 8px;">
                    <h3 style="font-size: 1em; margin-bottom: 10px; color: #FFD700;">Example Commands:</h3>
                    <ul style="list-style: none; padding-left: 0; font-size: 0.9em; color: #b0b0b0;">
                        <li>• "My hole cards are Ace of Spades King of Hearts"</li>
                        <li>• "Board is As Kh Qd"</li>
                        <li>• "Pot is 100, bet to call is 50"</li>
                        <li>• "Position is button, 2 opponents"</li>
                    </ul>
                </div>
            </div>
            
            <!-- Manual Input Section -->
            <div class="card">
                <h2>⌨️ Manual Input</h2>
                
                <div class="input-section">
                    <label>Hole Cards (e.g., AsKh)</label>
                    <input type="text" id="holeCards" placeholder="AsKh">
                </div>
                
                <div class="input-section">
                    <label>Board Cards (e.g., QdJhTs)</label>
                    <input type="text" id="boardCards" placeholder="QdJhTs">
                </div>
                
                <div class="input-section">
                    <label>Position</label>
                    <select id="position">
                        <option value="UTG">UTG (Under the Gun)</option>
                        <option value="MP">MP (Middle Position)</option>
                        <option value="CO">CO (Cut Off)</option>
                        <option value="BTN" selected>BTN (Button)</option>
                        <option value="SB">SB (Small Blind)</option>
                        <option value="BB">BB (Big Blind)</option>
                    </select>
                </div>
                
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                    <div class="input-section">
                        <label>Pot Size ($)</label>
                        <input type="number" id="potSize" value="100" min="0">
                    </div>
                    
                    <div class="input-section">
                        <label>Bet to Call ($)</label>
                        <input type="number" id="betToCall" value="50" min="0">
                    </div>
                </div>
                
                <div class="input-section">
                    <label>Number of Opponents</label>
                    <input type="number" id="numOpponents" value="1" min="1" max="9">
                </div>
                
                <button onclick="updateHand()">📊 Update Hand Context</button>
            </div>
            
            <!-- Current Hand Context -->
            <div class="card full-width">
                <h2>🃏 Current Hand Context</h2>
                <div id="handContext">
                    No hand data loaded. Use voice or manual input to set up a hand.
                </div>
            </div>
            
            <!-- Natural Language Query -->
            <div class="card full-width">
                <h2>💬 Ask Questions</h2>
                
                <div class="input-section">
                    <label>Your Question</label>
                    <input type="text" id="queryInput" placeholder="What should I do?" onkeypress="handleQueryKeypress(event)">
                </div>
                
                <button onclick="submitQuery()">🤔 Get Analysis</button>
                
                <div class="example-queries">
                    <h3>Example Questions:</h3>
                    <ul>
                        <li>What should I do?</li>
                        <li>What's my equity?</li>
                        <li>Should I call or fold?</li>
                        <li>What are the pot odds?</li>
                        <li>What's my hand strength?</li>
                        <li>Show me the GTO range for this position</li>
                    </ul>
                </div>
                
                <div id="result"></div>
            </div>
        </div>
    </div>
    
    <script>
        let mediaRecorder;
        let audioChunks = [];
        let isRecording = false;
        
        async function toggleRecording() {
            const button = document.getElementById('recordButton');
            const status = document.getElementById('voiceStatus');
            
            if (!isRecording) {
                try {
                    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                    mediaRecorder = new MediaRecorder(stream);
                    
                    mediaRecorder.ondataavailable = (event) => {
                        audioChunks.push(event.data);
                    };
                    
                    mediaRecorder.onstop = async () => {
                        const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                        audioChunks = [];
                        
                        // Send to server
                        await processVoiceInput(audioBlob);
                        
                        // Stop all tracks
                        stream.getTracks().forEach(track => track.stop());
                    };
                    
                    mediaRecorder.start();
                    isRecording = true;
                    button.textContent = '⏹️ Stop Recording';
                    button.classList.add('recording');
                    status.textContent = '🔴 Recording in progress...';
                    status.className = 'status info';
                } catch (error) {
                    status.textContent = '❌ Error: ' + error.message;
                    status.className = 'status error';
                }
            } else {
                mediaRecorder.stop();
                isRecording = false;
                button.textContent = '🎙️ Start Recording';
                button.classList.remove('recording');
                status.textContent = '⏳ Processing audio...';
            }
        }
        
        async function processVoiceInput(audioBlob) {
            const status = document.getElementById('voiceStatus');
            const formData = new FormData();
            formData.append('audio', audioBlob, 'recording.webm');
            
            try {
                const response = await fetch('/api/voice-input', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    status.textContent = '✅ Transcribed: ' + data.transcription;
                    status.className = 'status success';
                    
                    // Update hand context display
                    displayHandContext(data.hand_data);
                    
                    // Show parsed information
                    document.getElementById('result').textContent = 
                        'Voice Input Processed:\\n\\n' + data.hand_description;
                } else {
                    status.textContent = '❌ Error: ' + data.detail;
                    status.className = 'status error';
                }
            } catch (error) {
                status.textContent = '❌ Network error: ' + error.message;
                status.className = 'status error';
            }
        }
        
        async function updateHand() {
            const handData = {
                hole_cards: document.getElementById('holeCards').value,
                board_cards: document.getElementById('boardCards').value,
                position: document.getElementById('position').value,
                pot_size: parseFloat(document.getElementById('potSize').value),
                bet_to_call: parseFloat(document.getElementById('betToCall').value),
                num_opponents: parseInt(document.getElementById('numOpponents').value)
            };
            
            try {
                const response = await fetch('/api/update-hand', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(handData)
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    displayHandContext(data.hand_data);
                    document.getElementById('result').textContent = 
                        '✅ Hand context updated successfully!';
                } else {
                    document.getElementById('result').textContent = 
                        '❌ Error: ' + data.detail;
                }
            } catch (error) {
                document.getElementById('result').textContent = 
                    '❌ Network error: ' + error.message;
            }
        }
        
        function displayHandContext(handData) {
            const contextDiv = document.getElementById('handContext');
            let html = '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">';
            
            if (handData.hole_cards && handData.hole_cards.length > 0) {
                html += `<div><strong>🂠 Hole Cards:</strong> ${handData.hole_cards.join(' ')}</div>`;
            }
            
            if (handData.board_cards && handData.board_cards.length > 0) {
                html += `<div><strong>🃏 Board:</strong> ${handData.board_cards.join(' ')}</div>`;
            }
            
            if (handData.position) {
                html += `<div><strong>📍 Position:</strong> ${handData.position}</div>`;
            }
            
            if (handData.pot_size != null) {
                html += `<div><strong>💰 Pot:</strong> $${handData.pot_size}</div>`;
            }
            
            if (handData.bet_to_call != null) {
                html += `<div><strong>💵 To Call:</strong> $${handData.bet_to_call}</div>`;
            }
            
            if (handData.num_opponents) {
                html += `<div><strong>👥 Opponents:</strong> ${handData.num_opponents}</div>`;
            }
            
            html += '</div>';
            contextDiv.innerHTML = html;
        }
        
        async function submitQuery() {
            const query = document.getElementById('queryInput').value;
            const resultDiv = document.getElementById('result');
            
            if (!query.trim()) {
                resultDiv.textContent = '❌ Please enter a question';
                return;
            }
            
            resultDiv.textContent = '⏳ Analyzing...';
            
            try {
                const response = await fetch('/api/query', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query: query })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    resultDiv.textContent = data.response;
                } else {
                    resultDiv.textContent = '❌ Error: ' + data.detail;
                }
            } catch (error) {
                resultDiv.textContent = '❌ Network error: ' + error.message;
            }
        }
        
        function handleQueryKeypress(event) {
            if (event.key === 'Enter') {
                submitQuery();
            }
        }
        
        // Auto-focus on query input when page loads
        window.onload = function() {
            document.getElementById('queryInput').focus();
        };
    </script>
</body>
</html>
"""


@app.post("/api/voice-input")
async def process_voice_input(audio: UploadFile = File(...)):
    """Process voice input and extract poker hand information"""
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_audio:
            content = await audio.read()
            temp_audio.write(content)
            temp_audio_path = temp_audio.name
        
        try:
            # Convert webm to wav using pydub
            audio_segment = AudioSegment.from_file(temp_audio_path)
            wav_path = temp_audio_path.replace(".webm", ".wav")
            audio_segment.export(wav_path, format="wav")
            
            # Transcribe audio
            transcription = voice_processor.transcribe_audio_file(wav_path)
            
            # Parse poker hand information
            hand_data = voice_processor.parse_poker_hand(transcription)
            
            # Update global hand context
            global current_hand
            current_hand.update(hand_data)
            
            # Update NLP interface context
            nlp_interface.set_hand_context(current_hand)
            
            # Format hand description
            hand_description = voice_processor.format_hand_description(hand_data)
            
            return {
                "transcription": transcription,
                "hand_data": hand_data,
                "hand_description": hand_description
            }
        
        finally:
            # Cleanup temp files
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
            if os.path.exists(wav_path):
                os.unlink(wav_path)
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/update-hand")
async def update_hand_context(hand_data: dict):
    """Update hand context manually"""
    try:
        global current_hand
        
        # Parse and validate cards
        processed_data = {}
        
        if hand_data.get("hole_cards"):
            hole_str = hand_data["hole_cards"].replace(" ", "").replace(",", "")
            if hole_str:
                # Validate cards
                cards = parse_cards(hole_str)
                processed_data["hole_cards"] = [str(c) for c in cards]
        
        if hand_data.get("board_cards"):
            board_str = hand_data["board_cards"].replace(" ", "").replace(",", "")
            if board_str:
                cards = parse_cards(board_str)
                processed_data["board_cards"] = [str(c) for c in cards]
        
        if hand_data.get("position"):
            processed_data["position"] = hand_data["position"]
        
        if hand_data.get("pot_size") is not None:
            processed_data["pot_size"] = float(hand_data["pot_size"])
        
        if hand_data.get("bet_to_call") is not None:
            processed_data["bet_to_call"] = float(hand_data["bet_to_call"])
        
        if hand_data.get("num_opponents"):
            processed_data["num_opponents"] = int(hand_data["num_opponents"])
        
        # Update global context
        current_hand.update(processed_data)
        nlp_interface.set_hand_context(current_hand)
        
        return {
            "status": "success",
            "hand_data": current_hand
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/query")
async def process_query(request: dict):
    """Process natural language query about current hand"""
    try:
        query = request.get("query", "")
        if not query:
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Process query through NLP interface
        response = nlp_interface.process_query(query)
        
        return {
            "query": query,
            "response": response
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/hand-context")
async def get_hand_context():
    """Get current hand context"""
    return current_hand


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    print("🎲 Starting Poker GTO Solver...")
    print("🌐 Server will be available at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
