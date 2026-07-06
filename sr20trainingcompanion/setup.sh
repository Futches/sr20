#!/bin/bash

# SR20 Training Companion - Easy Setup Script
# This script will guide you through setting up the application

set -e  # Exit on any error

echo "========================================="
echo "SR20 Training Companion - Setup"
echo "========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓ Found: $PYTHON_VERSION${NC}"
else
    echo -e "${RED}✗ Python 3 not found${NC}"
    echo ""
    echo "Please install Python 3.11 or later:"
    echo "Visit: https://www.python.org/downloads/"
    echo "Or use Homebrew: brew install python@3.11"
    exit 1
fi

# Check Node.js
echo "Checking Node.js installation..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✓ Found: Node $NODE_VERSION${NC}"
else
    echo -e "${RED}✗ Node.js not found${NC}"
    echo ""
    echo "Please install Node.js 18 or later:"
    echo "Visit: https://nodejs.org/"
    echo "Or use Homebrew: brew install node"
    exit 1
fi

echo ""
echo -e "${GREEN}All prerequisites installed!${NC}"
echo ""

# Check for Anthropic API key
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠ No .env file found${NC}"
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo -e "${YELLOW}IMPORTANT: You need to add your Anthropic API key${NC}"
    echo ""
    echo "1. Get your API key from: https://console.anthropic.com/settings/keys"
    echo "2. Open the .env file (I'll open it for you)"
    echo "3. Replace 'your_api_key_here' with your actual key"
    echo "4. Save and close the file"
    echo ""
    read -p "Press Enter when you're ready to edit the .env file..."

    # Try to open with default editor
    if command -v nano &> /dev/null; then
        nano .env
    else
        open -e .env
    fi
else
    echo -e "${GREEN}✓ .env file exists${NC}"
fi

echo ""
echo "========================================="
echo "Setting up Backend..."
echo "========================================="
echo ""

cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "Installing Python packages (this may take 2-3 minutes)..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

echo -e "${GREEN}✓ Backend dependencies installed${NC}"

cd ..

echo ""
echo "========================================="
echo "Setting up Frontend..."
echo "========================================="
echo ""

cd frontend

# Install Node dependencies
echo "Installing Node packages (this may take 2-3 minutes)..."
npm install

echo -e "${GREEN}✓ Frontend dependencies installed${NC}"

cd ..

echo ""
echo "========================================="
echo -e "${GREEN}Setup Complete!${NC}"
echo "========================================="
echo ""
echo "To start the application:"
echo ""
echo "Terminal 1 (Backend):"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""
echo "Terminal 2 (Frontend):"
echo "  cd frontend"
echo "  npm start"
echo ""
echo "Then open: http://localhost:3000"
echo ""
echo "For mobile access from iPad/iPhone:"
echo "  1. Make sure devices are on same WiFi"
echo "  2. Find your Mac's IP address"
echo "  3. Visit: http://[YOUR-IP]:3000"
echo ""
