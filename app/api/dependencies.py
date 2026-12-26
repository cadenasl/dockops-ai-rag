from fastapi import Request

from app.core.config import settings
from app.providers.llm.openai_provider import OpenAIProvider
from app.services.assistant_service import AssistantService


def get_assistant_service(request: Request) -> AssistantService:
   
    openai_client = request.app.state.openai_client

   
    openai_provider = OpenAIProvider(client=openai_client,model=settings.openai_model)

    
    return AssistantService(provider=openai_provider)