from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_assistant_service
from app.schemas.assistant import AssistantRequest
from app.schemas.llm import LLMResponse
from app.services.assistant_service import AssistantService


router = APIRouter(
    prefix="/assistant",
    tags=["Assistant"],
)

AssistantDependency = Annotated[
    AssistantService,
    Depends(get_assistant_service),
]


@router.post("/ask", response_model=LLMResponse)
async def ask(
    body: AssistantRequest,
    service: AssistantDependency,
) -> LLMResponse:
   try:
       response = await service.generate_answer(body.question)
       return response
   except Exception as e:
       # Handle the exception as needed, for example, log it or raise an HTTPException
       raise e