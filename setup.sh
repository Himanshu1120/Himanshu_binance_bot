#!/bin/bash
# Setup script for Binance Futures Trading Bot

echo "=================================="
echo "Binance Futures Bot Setup"
echo "=================================="
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p logs

# Copy environment template
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your API credentials"
else
    echo ""
    echo "✓ .env file already exists"
fi

# Make Python files executable
echo ""
echo "Setting file permissions..."
chmod +x src/*.py
chmod +x src/advanced/*.py

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your Binance API credentials"
echo "2. Activate virtual environment: source venv/bin/activate"
echo "3. Run a test order: python src/market_orders.py BTCUSDT BUY 0.001"
echo ""
echo "For detailed usage, see README.md"
echo ""
