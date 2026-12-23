


from pydantic_core import ValidationError
import pytest
from app.schemas.llm import TokenUsage, LLMResponse


@pytest.mark.parametrize(
    "input_tokens, output_tokens",
    [
        (-10, 20),
        (10, -20),
    ],
)
def test_negative_token_count(input_tokens, output_tokens):
    with pytest.raises(ValidationError):
        TokenUsage(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
    

def test_correct_total_token_count(
   
):
    usage = TokenUsage(
        input_tokens=10,
        output_tokens=20,
    )
    assert usage.total_tokens == 30

def test_missing_metadata():
        response = LLMResponse(
            content="Example response",
            model="test-model",
            provider="test-provider",
            latency_ms=150.0,
        )
        assert response.usage is None
        assert response.estimated_cost_usd is None
        assert response.content == "Example response"
        
