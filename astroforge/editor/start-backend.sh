#!/bin/bash

# ASTROFORGE Config Generator Backend Startup Script

# Check if API key is set
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "❌ ANTHROPIC_API_KEY not set!"
    echo ""
    echo "To get your API key:"
    echo "1. Go to: https://console.anthropic.com/settings/keys"
    echo "2. Create or copy your API key"
    echo "3. Run: export ANTHROPIC_API_KEY='your-key-here'"
    echo "4. Then run this script again"
    echo ""
    exit 1
fi

echo "✓ ANTHROPIC_API_KEY is set (${#ANTHROPIC_API_KEY} characters)"
echo ""

# Kill existing backend
if [ -f /tmp/canvas_backend.pid ]; then
    OLD_PID=$(cat /tmp/canvas_backend.pid)
    if kill -0 $OLD_PID 2>/dev/null; then
        echo "Stopping old backend (PID: $OLD_PID)..."
        kill $OLD_PID
        sleep 1
    fi
fi

# Start backend
echo "Starting backend with API key..."
cd "$(dirname "$0")/backend"

nohup poetry run uvicorn main:app --host 0.0.0.0 --port 7420 --reload \
    > /tmp/canvas_backend.log 2>&1 &

echo $! > /tmp/canvas_backend.pid

sleep 2

# Check if it started
if curl -s http://localhost:7420/health > /dev/null; then
    echo ""
    echo "✅ Backend started successfully!"
    echo "   PID: $(cat /tmp/canvas_backend.pid)"
    echo "   URL: http://localhost:7420"
    echo "   Logs: tail -f /tmp/canvas_backend.log"
    echo ""
    echo "🚀 Open http://localhost:7420 in your browser"
else
    echo ""
    echo "❌ Backend failed to start. Check logs:"
    echo "   tail -20 /tmp/canvas_backend.log"
fi
