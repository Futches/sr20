#!/bin/bash

# SR20 Training Companion - Start Script
# This opens the app in two terminal windows

echo "Starting SR20 Training Companion..."
echo ""

# Check if setup has been run
if [ ! -d "backend/venv" ]; then
    echo "ERROR: Setup not complete!"
    echo "Please run ./setup.sh first"
    exit 1
fi

if [ ! -d "frontend/node_modules" ]; then
    echo "ERROR: Setup not complete!"
    echo "Please run ./setup.sh first"
    exit 1
fi

# Get the directory of this script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Start backend in a new terminal
osascript <<EOF
tell application "Terminal"
    do script "cd '$DIR/backend' && source venv/bin/activate && echo 'Starting Backend Server...' && echo '' && python main.py"
    activate
end tell
EOF

# Wait a moment for backend to start
sleep 2

# Start frontend in a new terminal
osascript <<EOF
tell application "Terminal"
    do script "cd '$DIR/frontend' && echo 'Starting Frontend...' && echo '' && npm start"
    activate
end tell
EOF

echo ""
echo "✓ Application starting in two new terminal windows"
echo ""
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo ""
echo "Once both are running, open your browser to:"
echo "  http://localhost:3000"
echo ""
echo "To stop: Press Ctrl+C in each terminal window"
echo ""
