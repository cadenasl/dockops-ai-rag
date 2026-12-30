import asyncio

from app.providers.llm.base import LLMProvider
from app.providers.llm.exceptions import LLMTimeoutError
from app.schemas.llm import LLMResponse


class AssistantService:

    def __init__(self, provider: LLMProvider, timeout_seconds: float = 30.0,):
        self.provider = provider
        self.timeout_seconds = timeout_seconds

    async def generate_answer(self, question: str) -> LLMResponse:
        deadline = asyncio.timeout(self.timeout_seconds)

        try:
            async with deadline:
                return await self.provider.generate(question)

        except TimeoutError as exc:
            if not deadline.expired():
                raise

            raise LLMTimeoutError(
                "LLM request deadline exceeded"
            ) from exc