#!/bin/bash

# Simple script to check if requirements are installed

echo "Checking your system..."
echo ""

# Check Python
echo -n "Python 3: "
if command -v python3 &> /dev/null; then
    python3 --version
else
    echo "NOT INSTALLED ❌"
    echo "  Install from: https://www.python.org/downloads/"
    echo "  Or with Homebrew: brew install python@3.11"
fi

echo ""

# Check Node.js
echo -n "Node.js: "
if command -v node &> /dev/null; then
    node --version
else
    echo "NOT INSTALLED ❌"
    echo "  Install from: https://nodejs.org/"
    echo "  Or with Homebrew: brew install node"
fi

echo ""

# Check Homebrew (helpful for installing things)
echo -n "Homebrew: "
if command -v brew &> /dev/null; then
    brew --version | head -1
else
    echo "NOT INSTALLED (optional but helpful)"
    echo "  Install from: https://brew.sh/"
fi

echo ""
echo "If anything shows 'NOT INSTALLED', you'll need to install it before proceeding."
