from time import perf_counter

from openai import  AsyncOpenAI, RateLimitError,APITimeoutError,APIConnectionError,InternalServerError,AuthenticationError,BadRequestError,APIError

from app.providers.llm.exceptions import LLMInvalidRequestError, LLMQuotaExceededError, LLMRateLimitError, LLMTimeoutError, LLMAuthenticationError, LLMUnavailableError, LLMProviderError

from app.schemas.llm import LLMResponse, TokenUsage


class OpenAIProvider:

    def __init__(self, client: AsyncOpenAI, model: str):
        self.client = client
        self.model = model

    async def generate(self, prompt: str) -> LLMResponse:
        start = perf_counter()

        try:
            response = await self.client.responses.create(
                model=self.model,
                input=prompt,
                store=False,
            )
            latency_ms = (perf_counter() - start) * 1000
            
            return LLMResponse(
                        content=response.output_text,
                        model=response.model,
                        provider="openai",
                        latency_ms=latency_ms,
                        usage=TokenUsage(
                            input_tokens=response.usage.input_tokens,
                            output_tokens=response.usage.output_tokens,
                        ) if response.usage else None,
                    )
        except RateLimitError as exc:
            if exc.code == "insufficient_quota":
                raise LLMQuotaExceededError(
                    "LLM provider quota exceeded"
                ) from exc

            raise LLMRateLimitError(
                "LLM provider rate limit exceeded"
            ) from exc
        except APITimeoutError as exc:
            raise LLMTimeoutError(
                "LLM provider request timed out"
            ) from exc

        except AuthenticationError as exc:
            raise LLMAuthenticationError(
                "LLM provider authentication failed"
            ) from exc

        except (APIConnectionError, InternalServerError) as exc:
            raise LLMUnavailableError(
                "LLM provider unavailable"
            ) from exc
        except BadRequestError as exc:
            raise LLMInvalidRequestError(
                "LLM provider bad request"
            ) from exc
        except APIError as exc:
            raise  LLMProviderError(
                "LLM provider API error"
            ) from exc

        
          