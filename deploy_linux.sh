#!/bin/bash
# Linux deployment script for Board Game Framework

set -e

echo "=== Board Game Framework Linux Deployment ==="

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not installed."
    exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "Found Python $PYTHON_VERSION"

# Check if version is adequate
if [[ $(echo "$PYTHON_VERSION >= 3.8" | bc -l) -eq 0 ]]; then
    echo "Error: Python 3.8+ required, found $PYTHON_VERSION"
    exit 1
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
python -m pip install PyQt6 numpy pygame PyInstaller

# Run the application
echo "Starting Board Game Framework..."
python main.py

echo "Thank you for using Board Game Framework!"