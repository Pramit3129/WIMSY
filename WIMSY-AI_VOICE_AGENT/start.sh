#!/bin/bash

# Exit on any error
set -e

# Print environment info
echo "Starting WIMSY Voice Agent..."
echo "Python version: $(python --version)"
echo "Working directory: $(pwd)"
echo "Port: ${PORT:-8000}"

# Start the application
exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1
