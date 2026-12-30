import pytest
from app.schemas.llm import LLMResponse, TokenUsage
from app.providers.llm.exceptions import (
    LLMProviderError,
    LLMTimeoutError,
    LLMRateLimitError,
    LLMUnavailableError,
    LLMQuotaExceededError,
    LLMAuthenticationError,
    LLMInvalidRequestError,
)


def test_ask_success(
    assistant_client,
    mock_assistant_service,
):
    expected = LLMResponse(
        content="A loading dock is...",
        model="test-model",
        provider="openai",
        usage=TokenUsage(
            input_tokens=10,
            output_tokens=20,
        ),
        latency_ms=150.0,
    )

    mock_assistant_service.generate_answer.return_value = expected

    response = assistant_client.post(
        "/api/v1/assistant/ask",
        json={"question": "What is a loading dock?"},
    )

    assert response.status_code == 200
    assert response.json() == expected.model_dump(mode="json")

    mock_assistant_service.generate_answer.assert_awaited_once_with(
        "What is a loading dock?"
    )
    
@pytest.mark.parametrize(
    "payload",
    [
        {"question": ""},
        {"question": "   "},
        {"question": "a" * 4001},
        {},
        {"question": None},
    ],
)
def test_invalid_question(
    assistant_client,
    mock_assistant_service,
    payload,
):
    # TODO: Send POST request with payload
    response = assistant_client.post(
        "/api/v1/assistant/ask",
        json=payload,
    )

    assert response.status_code == 422
    assert response.json() is not None
    assert response.json()["detail"] is not None
    mock_assistant_service.generate_answer.assert_not_awaited()

@pytest.mark.parametrize(
    "error, expected_status, expected_detail",
    [
        (
            LLMTimeoutError("Internal timeout"),
            504,
            "AI provider timed out",
        ),
        (
            LLMRateLimitError("Internal rate limit"),
            503,
            "AI provider rate limit exceeded",
        ),
        (
            LLMUnavailableError("Internal connection failure"),
            503,
            "AI provider unavailable",
        ),
        (
            LLMQuotaExceededError("Internal quota error"),
            503,
            "AI provider quota exceeded",
        ),
        (
            LLMAuthenticationError("Internal authentication failure"),
            502,
            "AI provider authentication error",
        ),
        (
            LLMInvalidRequestError("Internal invalid request"),
            502,
            "AI provider invalid request",
        ),
        (
            LLMProviderError("Internal provider error"),
            502,
            "AI provider error",
        ),
    ],
    ids=[
        "timeout",
        "rate-limit",
        "unavailable",
        "quota-exceeded",
        "authentication",
        "invalid-request",
        "generic-error",
    ],
)
def test_provider_error_response(
    assistant_client,
    mock_assistant_service,
    error,
    expected_status,
    expected_detail,
):
    mock_assistant_service.generate_answer.side_effect = error

    response = assistant_client.post(
        "/api/v1/assistant/ask",
        json={"question": "What is a loading dock?"},
    )

    assert response.status_code == expected_status
    assert response.json() == {"detail": expected_detail}
    mock_assistant_service.generate_answer.assert_awaited_once_with(
    "What is a loading dock?"
)
