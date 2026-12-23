from time import perf_counter

from openai import AsyncOpenAI

from app.schemas.llm import LLMResponse, TokenUsage


class OpenAIProvider:

    def __init__(self, client: AsyncOpenAI, model: str):
        self.client = client
        self.model = model

    async def generate(self, prompt: str) -> LLMResponse:
        start = perf_counter()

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
          