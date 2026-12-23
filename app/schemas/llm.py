from decimal import Decimal
from pydantic import BaseModel, Field


class TokenUsage(BaseModel):
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class LLMResponse(BaseModel):
    content: str
    model: str
    provider: str
    usage: TokenUsage | None = None
    latency_ms: float = Field(ge=0)
    estimated_cost_usd: Decimal | None = Field(
        default=None,
        ge=0,
    )