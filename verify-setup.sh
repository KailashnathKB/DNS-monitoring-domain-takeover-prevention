#!/bin/bash

# NS Checker - Complete Setup & Test Script
# Run this to verify everything is working

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  NS Checker - Setup Verification ✨"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Navigate to project directory
cd "$(dirname "$0")"

echo "📁 Checking project structure..."
REQUIRED_FILES=(
    "app.py"
    "requirements.txt"
    "templates/index.html"
    "static/css/style.css"
    "static/js/script.js"
)

ALL_GOOD=true
for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✓ $file"
    else
        echo "  ✗ $file - MISSING!"
        ALL_GOOD=false
    fi
done

echo ""
echo "🐍 Checking Python environment..."

if [ -d "venv" ]; then
    echo "  ✓ Virtual environment exists"
    source venv/bin/activate
else
    echo "  ✗ Virtual environment not found!"
    echo "  Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
fi

echo ""
echo "📦 Checking dependencies..."

python -c "import flask" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "  ✓ Flask installed"
else
    echo "  ✗ Flask not installed"
    ALL_GOOD=false
fi

python -c "import requests" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "  ✓ Requests installed"
else
    echo "  ✗ Requests not installed"
    ALL_GOOD=false
fi

python -c "import boto3" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "  ✓ Boto3 installed"
else
    echo "  ✗ Boto3 not installed"
    ALL_GOOD=false
fi

if [ "$ALL_GOOD" = false ]; then
    echo ""
    echo "⚠️  Installing missing dependencies..."
    pip install -r requirements.txt
    echo ""
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ✅ Setup Complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🚀 To start the server, run:"
echo "   ./start.sh"
echo ""
echo "📚 Documentation:"
echo "   • PROJECT_SUMMARY.md - Complete overview"
echo "   • QUICKSTART.md - Quick start guide"
echo "   • README.md - Full documentation"
echo ""
echo "🌐 The app will be available at:"
echo "   http://localhost:5000"
echo ""
echo "Have fun checking those nameservers! 💜✨"
echo ""

