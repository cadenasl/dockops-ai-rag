import asyncio
import random

from app.providers.llm.base import LLMProvider
from app.providers.llm.exceptions import (
    LLMRateLimitError,
    LLMUnavailableError,
)
from app.schemas.llm import LLMResponse


class RetryingLLMProvider:

    def __init__(
        self,
        provider: LLMProvider,
        max_attempts: int = 3,
        base_delay: float = 0.5,
        max_delay: float = 4.0,
    ):
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")

        if base_delay < 0 or max_delay < 0:
            raise ValueError("Delay values must be nonnegative")

        self.provider = provider
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay

    async def generate(self, prompt: str) -> LLMResponse:

        for attempt in range(self.max_attempts - 1):
            try:
                return await self.provider.generate(prompt)

            except (LLMRateLimitError, LLMUnavailableError):
                delay = min(
                    self.base_delay * 2 ** attempt,
                    self.max_delay,
                )

                delay = random.uniform(0, delay)

                await asyncio.sleep(delay)

        # Final attempt: propagate any exception directly.
        return await self.provider.generate(prompt)