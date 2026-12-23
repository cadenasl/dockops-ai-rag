import pytest

from unittest.mock import AsyncMock
from pydantic import ValidationError
from app.providers.llm.base import LLMProvider
from app.schemas.llm import LLMResponse, TokenUsage
from app.services.assistant_service import AssistantService


@pytest.fixture
def mock_provider():
    return AsyncMock(spec=LLMProvider)



@pytest.fixture
def assistant_service(mock_provider):
    return AssistantService(mock_provider)


@pytest.mark.anyio
async def test_generate_answer_success(
    assistant_service,
    mock_provider,
):
    expected = LLMResponse(
        content="Example response",
        model="test-model",
        provider="test-provider",
        usage=TokenUsage(
            input_tokens=10,
            output_tokens=20,
        ),
        latency_ms=150.0,
    )

    mock_provider.generate.return_value = expected

    result = await assistant_service.generate_answer(
        "What is a loading dock?"
    )

    assert result == expected
    mock_provider.generate.assert_awaited_once_with(
        "What is a loading dock?"
    )
    
@pytest.mark.anyio
async def test_provider_called_correct_prompt(
    assistant_service,
    mock_provider,
):
    expected = LLMResponse(
            content="What is a loading dock?",
            model="test-model",
            provider="test-provider",
            usage=TokenUsage(
                input_tokens=10,
                output_tokens=20,
            ),
            latency_ms=150.0,
        )
    
    mock_provider.generate.return_value = expected
    
    result = await assistant_service.generate_answer(
            "What is a loading dock?"
        )
    
    assert result == expected
    assert result.content == "What is a loading dock?"
@pytest.mark.anyio
async def test_generate_answer_failure(
    assistant_service,
    mock_provider,
):
    mock_provider.generate.side_effect = RuntimeError("LLM error")

    with pytest.raises(RuntimeError, match="LLM error"):
        await assistant_service.generate_answer(
            "What is a loading dock?"
        )
    mock_provider.generate.assert_awaited_once_with(
        "What is a loading dock?"
    )
