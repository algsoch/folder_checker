#!/bin/bash

# Start script for Render deployment
echo "Starting Google Drive Checker..."

# Run uvicorn with environment-specific settings
exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 2
