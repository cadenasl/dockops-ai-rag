import pytest
import httpx2

from app.schemas.llm import LLMResponse
from openai import APITimeoutError, RateLimitError, InternalServerError, APIConnectionError, AuthenticationError,BadRequestError,APIError
from app.providers.llm.exceptions import LLMTimeoutError, LLMUnavailableError,LLMRateLimitError, LLMQuotaExceededError,LLMAuthenticationError,LLMInvalidRequestError, LLMProviderError


@pytest.mark.anyio
async def test_successful_generate(openai_provider):
    response = await openai_provider.generate("Hello")

    assert isinstance(response, LLMResponse)
    assert response.content == "Hello, world!"
    assert response.model == "gpt-4.1-mini"
    assert response.provider == "openai"
    assert response.usage is not None
    assert response.usage.input_tokens == 5
    assert response.usage.output_tokens == 3
    assert response.latency_ms >= 0
    assert response.estimated_cost_usd is None

@pytest.mark.anyio
async def test_correct_model_and_prompt(openai_provider, mock_openai_client):
    prompt = "Hello, world!"
    response = await openai_provider.generate(prompt)
    assert response.content == "Hello, world!"
    assert response.model == "gpt-4.1-mini"
    mock_openai_client.responses.create.assert_awaited_once_with(
        model="gpt-4.1-mini",
        input=prompt,
        store=False,
    )
    
@pytest.mark.anyio
async def test_missing_token_usage(openai_provider, mock_openai_client):
    mock_openai_client.responses.create.return_value.usage = None
    response = await openai_provider.generate("Hello, world!")

    assert isinstance(response, LLMResponse)
    assert response.usage is None
    assert response.content == "Hello, world!"

@pytest.mark.anyio
async def test_exception_handling(openai_provider, mock_openai_client):
    mock_openai_client.responses.create.side_effect = RuntimeError("OpenAI request failed")
    with pytest.raises(RuntimeError, match="OpenAI request failed") as exc_info:
        await openai_provider.generate("Hello, world!")
    assert str(exc_info.value) == "OpenAI request failed"
    mock_openai_client.responses.create.assert_awaited_once_with(
        model="gpt-4.1-mini",
        input="Hello, world!",
        store=False,
    )
@pytest.mark.anyio
async def test_timeout_error_normalization(
    openai_provider,
    mock_openai_client,
):
    request = httpx2.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )

    original_error = APITimeoutError(request=request)

    mock_openai_client.responses.create.side_effect = (
        original_error
    )

    with pytest.raises(LLMTimeoutError) as exc_info:
        await openai_provider.generate("Hello")

    assert exc_info.value.__cause__ is original_error

    mock_openai_client.responses.create.assert_awaited_once()

@pytest.mark.anyio
async def test_rate_limit_error_normalization(
    openai_provider,
    mock_openai_client,
):
    request = httpx2.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )
    response = httpx2.Response(
        429,
        request=request
    )
    original_error = RateLimitError("Rate limit exceeded",response=response,body=None)

    mock_openai_client.responses.create.side_effect = (
        original_error
    )

    with pytest.raises(LLMRateLimitError) as exc_info:
        await openai_provider.generate("Hello")

    assert exc_info.value.__cause__ is original_error

    mock_openai_client.responses.create.assert_awaited_once()

@pytest.mark.anyio
async def test_internal_server_error_normalization(
    openai_provider,
    mock_openai_client,
):
    request = httpx2.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )

    response = httpx2.Response(
        500,
        request=request
    )

    original_error = InternalServerError("Internal server error", response=response, body=None)

    mock_openai_client.responses.create.side_effect = (
        original_error
    )

    with pytest.raises(LLMUnavailableError) as exc_info:
        await openai_provider.generate("Hello")

    assert exc_info.value.__cause__ is original_error

    mock_openai_client.responses.create.assert_awaited_once()

@pytest.mark.anyio
async def test_quota_exceeded_error_normalization(
    openai_provider,
    mock_openai_client,
):
    request = httpx2.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )

    response = httpx2.Response(
        429,
        request=request,
    )

    original_error = RateLimitError(
        "Quota exceeded",
        response=response,
        body={"code": "insufficient_quota"},
    )

    mock_openai_client.responses.create.side_effect = (
        original_error
    )

    with pytest.raises(LLMQuotaExceededError) as exc_info:
        await openai_provider.generate("Hello")

    assert exc_info.value.__cause__ is original_error

    mock_openai_client.responses.create.assert_awaited_once()

@pytest.mark.anyio
async def test_api_connection_error_normalization(
    openai_provider,
    mock_openai_client,
):
    request = httpx2.Request(
            "POST",
            "https://api.openai.com/v1/responses",
        )
    original_error = APIConnectionError(request=request)

    mock_openai_client.responses.create.side_effect = (
        original_error
    )

    with pytest.raises(LLMUnavailableError) as exc_info:
        await openai_provider.generate("Hello")

    assert exc_info.value.__cause__ is original_error

    mock_openai_client.responses.create.assert_awaited_once()
    
@pytest.mark.anyio
async def test_authentication_error_normalization(
    openai_provider,
    mock_openai_client,
):
    request = httpx2.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )
    response = httpx2.Response(
        401,
        request=request,
    )

    original_error = AuthenticationError(
        "Authentication failed",
        response=response,
        body=None,
    )

    mock_openai_client.responses.create.side_effect = (
        original_error
    )

    with pytest.raises(LLMAuthenticationError) as exc_info:
        await openai_provider.generate("Hello")

    assert exc_info.value.__cause__ is original_error

    mock_openai_client.responses.create.assert_awaited_once()
    
@pytest.mark.anyio
async def test_bad_request_error(
    openai_provider,
    mock_openai_client,
):
    request = httpx2.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )
    response = httpx2.Response(
        400,
        request=request,
    )

    original_error = BadRequestError(
        "Bad request",
        response=response,
        body=None,
    )

    mock_openai_client.responses.create.side_effect = (
        original_error
    )

    with pytest.raises(LLMInvalidRequestError) as exc_info:
        await openai_provider.generate("Hello")

    assert exc_info.value.__cause__ is original_error

    mock_openai_client.responses.create.assert_awaited_once()
@pytest.mark.anyio
async def test_unhandled_api_error(
    openai_provider,
    mock_openai_client,
):
    request = httpx2.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )
  

    original_error = APIError(
        "API error",
        request=request,
        body=None,
    )

    mock_openai_client.responses.create.side_effect = (
        original_error
    )

    with pytest.raises(LLMProviderError) as exc_info:
        await openai_provider.generate("Hello")

    assert exc_info.value.__cause__ is original_error
    assert type(exc_info.value) is LLMProviderError
    mock_openai_client.responses.create.assert_awaited_once()
