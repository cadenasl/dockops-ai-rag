from fastapi import Request
from fastapi.responses import JSONResponse

from app.providers.llm.exceptions import (
    LLMProviderError,
    LLMTimeoutError,
    LLMRateLimitError,
    LLMUnavailableError,
    LLMQuotaExceededError,
    LLMAuthenticationError,
    LLMInvalidRequestError,
)

ERROR_MAPPING = {
    LLMTimeoutError: (504, "AI provider timed out"),
    LLMRateLimitError: (503, "AI provider rate limit exceeded"),
    LLMUnavailableError: (503, "AI provider unavailable"),
    LLMQuotaExceededError: (503, "AI provider quota exceeded"),
    LLMAuthenticationError: (502, "AI provider authentication error"),
    LLMInvalidRequestError: (502, "AI provider invalid request"),
}


async def llm_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:

    status_code, detail = ERROR_MAPPING.get(
        type(exc),
        (502, "AI provider error"),
    )

    return JSONResponse(
        status_code=status_code,
        content={"detail": detail},
    )