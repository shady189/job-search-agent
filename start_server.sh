#!/bin/bash
# Script to start the Job Search AI Agent web server

# Navigate to the script's directory
cd "$(dirname "$0")"

# Set python executable (use venv if it exists)
if [ -x "venv/bin/python" ]; then
    PYTHON_CMD="../venv/bin/python"
else
    PYTHON_CMD="python"
fi

# Navigate to backend and run the Flask app
cd backend
echo "Starting the web server..."
$PYTHON_CMD app.py
