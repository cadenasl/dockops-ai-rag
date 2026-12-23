from typing import Protocol
from app.schemas.llm import LLMResponse


class LLMProvider(Protocol):

    async def generate(self, prompt: str) -> LLMResponse:
        ...