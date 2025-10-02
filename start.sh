#!/bin/bash

echo "🎲 Starting Poker GTO Solver..."
echo "================================"
echo ""
echo "🌐 Server will be available at http://localhost:8000"
echo "📱 Access the web interface in your browser"
echo ""
echo "Features:"
echo "  🎤 Voice input for hand recording"
echo "  🧠 GTO analysis and recommendations"
echo "  💬 Natural language queries"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "================================"
echo ""

# Add local bin to PATH if needed
export PATH="$HOME/.local/bin:$PATH"

# Start the server
python3 main.py
