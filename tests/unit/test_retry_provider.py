import pytest
from app.providers.llm.base import LLMProvider
from unittest.mock import AsyncMock, call, patch
from app.schemas.llm import LLMResponse, TokenUsage
from app.providers.llm.exceptions import LLMQuotaExceededError, LLMAuthenticationError, LLMRateLimitError, LLMUnavailableError, LLMInvalidRequestError
from app.providers.llm.retry_provider import RetryingLLMProvider

@pytest.fixture
def mock_provider():
    return AsyncMock(spec=LLMProvider)



@pytest.mark.parametrize("max_attempts", [1])
@pytest.mark.anyio
async def test_successful_generate_on_first_attempt(mock_provider, max_attempts):
    expected = LLMResponse(
        content="Hello, world!",
        model="test-model",
        provider="test-provider",
        usage=TokenUsage(input_tokens=5, output_tokens=3),
        latency_ms=10,
    )
    mock_provider.generate.return_value = expected
    provider = RetryingLLMProvider(mock_provider, max_attempts=max_attempts)

    with patch("app.providers.llm.retry_provider.asyncio.sleep", new_callable=AsyncMock) as sleep:
        response = await provider.generate("Hello")

    assert response is expected
    mock_provider.generate.assert_awaited_once_with("Hello")
    sleep.assert_not_awaited()


@pytest.mark.anyio
async def test_rate_limit_followed_by_success(mock_provider):
    expected = LLMResponse(
        content="Hello, world!",
        model="test-model",
        provider="test-provider",
        latency_ms=10,
    )
    mock_provider.generate.side_effect = [LLMRateLimitError("Rate limited"), expected]
    provider = RetryingLLMProvider(mock_provider, max_attempts=2)

    with patch("app.providers.llm.retry_provider.random.uniform", return_value=0.25) as jitter:
        with patch("app.providers.llm.retry_provider.asyncio.sleep", new_callable=AsyncMock) as sleep:
            response = await provider.generate("Hello")

    assert response is expected
    assert mock_provider.generate.await_args_list == [call("Hello"), call("Hello")]
    assert mock_provider.generate.call_count == 2
    jitter.assert_called_once_with(0, 0.5)
    sleep.assert_awaited_once_with(0.25)
@pytest.mark.anyio
async def test_two_trasnient_failure_then_success(mock_provider):
    expected = LLMResponse(
        content="Hello, world!",
        model="test-model",
        provider="test-provider",
        latency_ms=10,
    )
    mock_provider.generate.side_effect = [
    LLMRateLimitError("Rate limited"),
    LLMUnavailableError("Unavailable"),
    expected,
]
    provider = RetryingLLMProvider(mock_provider, max_attempts=3)

    with patch("app.providers.llm.retry_provider.random.uniform", return_value=0.25) as jitter:
        with patch("app.providers.llm.retry_provider.asyncio.sleep", new_callable=AsyncMock) as sleep:
            response = await provider.generate("Hello")

    assert response is expected
    assert mock_provider.generate.await_args_list == [call("Hello"), call("Hello"), call("Hello")]
    assert mock_provider.generate.call_count == 3
    assert jitter.call_count == 2
    assert sleep.await_count == 2
    assert jitter.call_args_list == [
    call(0, 0.5),
    call(0, 1.0),
    ]

    assert sleep.await_args_list == [
        call(0.25),
        call(0.25),
    ]
@pytest.mark.anyio
async def test_three_transient_failures(mock_provider):
    mock_provider.generate.side_effect = [LLMRateLimitError("Rate limited")] * 3
    provider = RetryingLLMProvider(mock_provider, max_attempts=3)

    with patch("app.providers.llm.retry_provider.random.uniform", return_value=0.25) as jitter:
        with patch("app.providers.llm.retry_provider.asyncio.sleep", new_callable=AsyncMock) as sleep:
            with pytest.raises(LLMRateLimitError):
                await provider.generate("Hello")

    assert mock_provider.generate.await_args_list == [call("Hello"), call("Hello"), call("Hello")]
    assert mock_provider.generate.call_count == 3
    assert sleep.await_count == 2
    assert jitter.call_count == 2   

@pytest.mark.parametrize(
    "error",
    [
        LLMAuthenticationError("Authentication failed"),
        LLMQuotaExceededError("Quota exceeded"),
        LLMInvalidRequestError("Invalid request"),
    ],
    ids=[
        "authentication",
        "quota-exceeded",
        "invalid-request",
    ],
)
@pytest.mark.anyio
async def test_non_retryable_error(mock_provider, error):
    mock_provider.generate.side_effect = error

    provider = RetryingLLMProvider(
        mock_provider,
        max_attempts=3,
    )

    with patch(
        "app.providers.llm.retry_provider.asyncio.sleep",
        new_callable=AsyncMock,
    ) as sleep:
        with pytest.raises(type(error)) as exc_info:
            await provider.generate("Hello")

    assert exc_info.value is error
    mock_provider.generate.assert_awaited_once_with("Hello")
    sleep.assert_not_awaited()

@pytest.mark.parametrize(
    "config",
    [
        {"max_attempts": 0},
        {"max_attempts": -1},
        {"base_delay": -0.5},
        {"max_delay": -1.0},
    ],
)
def test_invalid_configuration(mock_provider, config):
    with pytest.raises(ValueError):
        RetryingLLMProvider(
            mock_provider,
            **config,
        )

    mock_provider.generate.assert_not_awaited()
@pytest.mark.anyio
async def test_exponential_backoff_respects_max_delay(mock_provider):
    expected = LLMResponse(
          content="Hello, world!",
          model="test-model",
          provider="test-provider",
          usage=TokenUsage(input_tokens=5, output_tokens=3),
          latency_ms=10,
      )
    mock_provider.generate.side_effect = [LLMRateLimitError("Rate limited"), LLMRateLimitError("Rate limited"),LLMRateLimitError("Rate limited"), expected] 
    provider = RetryingLLMProvider(mock_provider, max_attempts=4,base_delay=0.5, max_delay=0.75)

    with patch("app.providers.llm.retry_provider.random.uniform", return_value=0.25) as jitter:
        with patch("app.providers.llm.retry_provider.asyncio.sleep", new_callable=AsyncMock) as sleep:
                response = await provider.generate("Hello")

    assert mock_provider.generate.await_args_list == [call("Hello"), call("Hello"), call("Hello"), call("Hello")]
    assert mock_provider.generate.call_count == 4
    assert response is expected
    assert sleep.await_count == 3
    assert sleep.await_args_list == [
    call(0.25),
    call(0.25),
    call(0.25),
]
    assert jitter.call_count == 3 
    assert jitter.call_args_list == [
    call(0, 0.5),
    call(0, 0.75),
    call(0, 0.75),
] 