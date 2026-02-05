#!/bin/bash
# Quick setup script for virtual environment

echo "🔧 Setting up Python virtual environment..."

# Create venv if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "To use the agent, run these commands:"
echo "  source venv/bin/activate"
echo "  python3 main.py"
echo ""
echo "To deactivate the venv later, just run:"
echo "  deactivate"
