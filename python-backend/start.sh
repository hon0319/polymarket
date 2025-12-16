#!/bin/bash

# Polymarket Insights - Python Backend Startup Script

echo "🌙 Starting Polymarket Insights Python Backend..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f "../.env" ]; then
    echo "⚠️ Warning: .env file not found in parent directory"
    echo "Please create a .env file with the following variables:"
    echo "  - DATABASE_URL=mysql://user:password@host:port/database"
    echo "  - OPENROUTER_API_KEY=sk-or-v1-your-api-key-here"
    echo ""
    echo "Optional variables:"
    echo "  - TRADE_NOTIONAL_THRESHOLD=1000 (default: 1000)"
    echo "  - WHALE_TRADE_THRESHOLD=10000 (default: 10000)"
    echo "  - WS_SERVER_HOST=localhost (default: localhost)"
    echo "  - WS_SERVER_PORT=8765 (default: 8765)"
    echo ""
    echo "See ENV_VARIABLES.md for more details."
    exit 1
fi

# Run the Python backend
echo "🚀 Starting Python backend service..."
python main.py
