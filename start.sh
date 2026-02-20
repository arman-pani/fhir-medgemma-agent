#!/bin/bash

# FHIR Clinical Assistant - Quick Start Script

set -e

echo "======================================"
echo "FHIR Clinical Assistant - Quick Start"
echo "======================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first:"
    echo "   python3 -m venv venv"
    echo "   source venv/bin/activate"
    echo "   pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
echo "✓ Activating virtual environment..."
source venv/bin/activate

# Check if FHIR server is running
echo "✓ Checking FHIR server connectivity..."
if ! curl -s http://localhost:8080/fhir/Patient > /dev/null 2>&1; then
    echo "❌ FHIR server not accessible at http://localhost:8080/fhir"
    echo "   Please start your FHIR server first."
    exit 1
fi
echo "✓ FHIR server is running"


# Start Streamlit UI
echo "✓ Starting Streamlit UI..."
echo ""
echo "======================================"
echo "System is ready!"
echo "======================================"
echo ""
echo "Streamlit UI will open in your browser..."
echo ""
echo "To stop the system:"
echo "  1. Press Ctrl+C"
echo ""

streamlit run ui/app.py

# Cleanup on exit
echo ""
echo "✓ System stopped"
