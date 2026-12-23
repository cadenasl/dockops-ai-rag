from app.providers.llm.base import LLMProvider
from app.schemas.llm import LLMResponse


class AssistantService:

    def __init__(self, provider: LLMProvider):
        self.provider = provider

    async def generate_answer(self, question: str) -> LLMResponse:
        return await self.provider.generate(question)