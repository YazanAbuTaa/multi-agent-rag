"""Pytest configuration and fixtures."""

import pytest
import asyncio
from typing import Generator
from httpx import AsyncClient

from src.api.main import app


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def client() -> AsyncClient:
    """Create async HTTP client for testing."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def sample_chat_request():
    """Sample chat request for testing."""
    return {
        "message": "How do I integrate device X?",
        "conversation_id": "test-conv-123",
        "user_id": "test-user-456"
    }


@pytest.fixture
def sample_widget_text():
    """Sample text widget for testing."""
    return {
        "type": "text",
        "content": "This is a test widget"
    }


@pytest.fixture
def sample_widget_table():
    """Sample table widget for testing."""
    return {
        "type": "table",
        "title": "Test Table",
        "columns": [
            {"key": "id", "label": "ID"},
            {"key": "name", "label": "Name"}
        ],
        "rows": [
            {"id": "1", "name": "Item 1"},
            {"id": "2", "name": "Item 2"}
        ]
    }


@pytest.fixture
def mock_openai_response():
    """Mock OpenAI API response."""
    class MockResponse:
        content = "This is a mocked AI response"
    
    return MockResponse()
