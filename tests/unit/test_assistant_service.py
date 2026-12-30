import asyncio

import pytest

from unittest.mock import AsyncMock, patch
from pydantic import ValidationError
from app.providers.llm.base import LLMProvider
from app.providers.llm.exceptions import LLMRateLimitError, LLMTimeoutError
from app.providers.llm.retry_provider import RetryingLLMProvider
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
@pytest.mark.anyio
async def test_response_exceeds_deadline(mock_provider):
    async def slow_generate(_question):
        await asyncio.sleep(1)

    mock_provider.generate.side_effect = slow_generate
    assistant_service = AssistantService(mock_provider, timeout_seconds=0.01)

    with pytest.raises(LLMTimeoutError, match="LLM request deadline exceeded"):
        await assistant_service.generate_answer("What is a loading dock?")

    mock_provider.generate.assert_awaited_once_with(
        "What is a loading dock?"
    )
@pytest.mark.anyio
async def test_response_before_deadline(mock_provider):
    async def fast_generate(_question):
        await asyncio.sleep(0.001)
        return LLMResponse(
            content="Example response",
            model="test-model",
            provider="test-provider",
            usage=TokenUsage(
                input_tokens=10,
                output_tokens=20,
            ),
            latency_ms=150.0,
        )

    mock_provider.generate.side_effect = fast_generate
    assistant_service = AssistantService(mock_provider, timeout_seconds=1)

    result = await assistant_service.generate_answer("What is a loading dock?")

    assert result.content == "Example response"
    mock_provider.generate.assert_awaited_once_with(
        "What is a loading dock?"
    )

@pytest.mark.anyio
async def test_external_task_cancellation(mock_provider):
    async def slow_generate(_question):
        await asyncio.sleep(1)

    mock_provider.generate.side_effect = slow_generate
    assistant_service = AssistantService(mock_provider, timeout_seconds=1)

    task = asyncio.create_task(
        assistant_service.generate_answer("What is a loading dock?")
    )
    await asyncio.sleep(0.01)
    task.cancel()

    with pytest.raises(asyncio.CancelledError):
        await task

    mock_provider.generate.assert_awaited_once_with(
        "What is a loading dock?"
    )
    
@pytest.mark.anyio
async def test_deadline_retry_backoff_expires(mock_provider):
    mock_provider.generate.side_effect = LLMRateLimitError("Rate limited")
    retrying_provider = RetryingLLMProvider(
        mock_provider, max_attempts=3, base_delay=1.0, max_delay=1.0
    )
    assistant_service = AssistantService(retrying_provider, timeout_seconds=0.1)

    with patch("app.providers.llm.retry_provider.random.uniform", return_value=1.0):
        with patch(
            "app.providers.llm.retry_provider.asyncio.sleep", wraps=asyncio.sleep
        ) as sleep:
            with pytest.raises(LLMTimeoutError, match="LLM request deadline exceeded"):
                await assistant_service.generate_answer("What is a loading dock?")

    sleep.assert_awaited_once_with(1.0)
    mock_provider.generate.assert_awaited_once_with(
        "What is a loading dock?"
    )
