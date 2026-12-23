import pytest

from app.schemas.llm import LLMResponse


@pytest.mark.anyio
async def test_successful_generate(openai_provider):
    response = await openai_provider.generate("Hello")

    assert isinstance(response, LLMResponse)
    assert response.content == "Hello, world!"
    assert response.model == "gpt-4.1-mini"
    assert response.provider == "openai"
    assert response.usage is not None
    assert response.usage.input_tokens == 5
    assert response.usage.output_tokens == 3
    assert response.latency_ms >= 0
    assert response.estimated_cost_usd is None

@pytest.mark.anyio
async def test_correct_model_and_prompt(openai_provider, mock_openai_client):
    prompt = "Hello, world!"
    response = await openai_provider.generate(prompt)
    assert response.content == "Hello, world!"
    assert response.model == "gpt-4.1-mini"
    mock_openai_client.responses.create.assert_awaited_once_with(
        model="gpt-4.1-mini",
        input=prompt,
        store=False,
    )
    
@pytest.mark.anyio
async def test_missing_token_usage(openai_provider, mock_openai_client):
    mock_openai_client.responses.create.return_value.usage = None
    response = await openai_provider.generate("Hello, world!")

    assert isinstance(response, LLMResponse)
    assert response.usage is None
    assert response.content == "Hello, world!"

@pytest.mark.anyio
async def test_exception_handling(openai_provider, mock_openai_client):
    mock_openai_client.responses.create.side_effect = RuntimeError("OpenAI request failed")
    with pytest.raises(RuntimeError, match="OpenAI request failed") as exc_info:
        await openai_provider.generate("Hello, world!")
    assert str(exc_info.value) == "OpenAI request failed"
    mock_openai_client.responses.create.assert_awaited_once_with(
        model="gpt-4.1-mini",
        input="Hello, world!",
        store=False,
    )