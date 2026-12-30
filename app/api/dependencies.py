from fastapi import Request

from app.core.config import settings
from app.providers.llm.openai_provider import OpenAIProvider
from app.services.assistant_service import AssistantService
from app.providers.llm.retry_provider import RetryingLLMProvider


def get_assistant_service(request: Request) -> AssistantService:
   
    openai_client = request.app.state.openai_client

   
    provider = OpenAIProvider(client=openai_client,model=settings.openai_model)
    retrying_provider = RetryingLLMProvider(
        provider=provider,
        max_attempts=3,
        base_delay=0.5,
        max_delay=4.0,
    )

    
    return AssistantService(
    provider=retrying_provider,
    timeout_seconds=settings.llm_request_timeout,
)