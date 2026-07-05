#!/bin/bash
# Startup script for AI Inventory Management Service on Unix/Linux/Mac

echo ""
echo "===================================================="
echo "  AI Inventory Management Service"
echo "===================================================="
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
echo ""
echo "Installing dependencies..."
pip install -q -r requirements.txt

echo ""
echo "===================================================="
echo "Starting service on http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo "===================================================="
echo ""

# Start the service
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
