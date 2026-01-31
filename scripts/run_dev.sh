#!/bin/bash
# Development run script

echo "🚀 Starting Genie in development mode..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Please run ./scripts/setup.sh first"
    exit 1
fi

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    echo "Activating virtual environment..."
    source .venv/bin/activate
fi

# Start Redis if not running (using Docker)
if ! docker ps | grep -q redis; then
    echo "Starting Redis..."
    docker run -d --name genie-redis -p 6379:6379 redis:7-alpine
fi

# Create necessary directories
mkdir -p data/vectorstore logs

# Run the application
echo "Starting FastAPI application..."
echo "API will be available at: http://localhost:8000"
echo "Docs will be available at: http://localhost:8000/docs"
echo ""

uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
