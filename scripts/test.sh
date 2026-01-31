#!/bin/bash
# Test script for Genie Multi-Agent RAG System

set -e

echo "🧪 Running tests for Genie Multi-Agent System..."

# Activate virtual environment if exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Run tests with coverage
echo "Running unit tests..."
pytest tests/unit -v --cov=src --cov-report=term-missing

echo ""
echo "Running integration tests..."
pytest tests/integration -v

echo ""
echo "Generating coverage report..."
pytest --cov=src --cov-report=html

echo ""
echo "✅ All tests passed!"
echo "📊 Coverage report: htmlcov/index.html"
