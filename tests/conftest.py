import pytest

from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app
from app.core.database import get_db
from app.providers.llm.openai_provider import OpenAIProvider


@pytest.fixture
def mock_db():
    return AsyncMock(spec=AsyncSession)


@pytest.fixture
def mock_openai_client():
    client = MagicMock(spec=AsyncOpenAI)
    client.responses.create = AsyncMock()
    mock_response = MagicMock()
    mock_response.output_text = "Hello, world!"
    mock_response.model = "gpt-4.1-mini"
    mock_response.usage.input_tokens = 5
    mock_response.usage.output_tokens = 3
    client.responses.create.return_value = mock_response
    return client


@pytest.fixture
def openai_provider(mock_openai_client):
    return OpenAIProvider(client=mock_openai_client, model="gpt-4.1-mini")


@pytest.fixture
def client(mock_db):

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
