#!/bin/bash
# Setup script for Gmail AI Assistant

set -e

echo "==================================="
echo "Gmail AI Assistant Setup"
echo "==================================="
echo

# Check Python version
echo "Checking Python version..."
python3 --version || { echo "Error: Python 3 is required"; exit 1; }
echo "✓ Python 3 found"
echo

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo

# Check for credentials
if [ ! -f "credentials.json" ]; then
    echo "⚠ Warning: credentials.json not found"
    echo "  Please download OAuth 2.0 credentials from Google Cloud Console"
    echo "  See README.md for detailed instructions"
    echo
else
    echo "✓ Gmail credentials found"
fi

# Check for .env file
if [ ! -f ".env" ]; then
    if [ -f "env.example" ]; then
        echo "Creating .env from example..."
        cp env.example .env
        echo "✓ .env file created"
    else
        echo "⚠ Warning: .env file not found and no example available"
    fi
else
    echo "✓ .env file exists"
fi
echo

# Check if Ollama is installed
echo "Checking for Ollama..."
if command -v ollama &> /dev/null; then
    echo "✓ Ollama found"
    echo
    echo "Checking Ollama models..."
    ollama list
    echo
    echo "If you don't see deepseek-r1:14b, run:"
    echo "  ollama pull deepseek-r1:14b"
else
    echo "⚠ Warning: Ollama not found"
    echo "  Please install Ollama from https://ollama.ai/"
    echo "  Then run: ollama pull deepseek-r1:14b"
fi
echo

echo "==================================="
echo "Setup complete!"
echo "==================================="
echo
echo "Next steps:"
echo "1. Ensure Ollama is running: ollama serve"
echo "2. Activate virtual environment: source venv/bin/activate"
echo "3. Test LLM connection: python main.py test-llm"
echo "4. Preview emails: python main.py preview"
echo "5. Process emails: python main.py process --dry-run"
echo
echo "For more information, see README.md"

