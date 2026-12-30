from contextlib import asynccontextmanager
from openai import AsyncOpenAI
from app.api.exception_handlers import llm_exception_handler
from app.providers.llm.exceptions import LLMProviderError
from fastapi import FastAPI
from app.core.config import settings
from app.api.v1.health import router as health_router
from app.api.v1.assistant import router as assistant_router

from app.core.database import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        client = AsyncOpenAI(
            api_key=settings.openai_api_key.get_secret_value(),
            timeout=settings.openai_timeout,
            max_retries=0,
        )

        try:
            app.state.openai_client = client
            yield
        finally:
            await client.close()

    finally:
        await engine.dispose()


app = FastAPI(
    title="DockOps AI",
    lifespan=lifespan,
)
app.add_exception_handler(
    LLMProviderError,
    llm_exception_handler,
)
app.include_router(health_router)
app.include_router(
    assistant_router,
    prefix="/api/v1",
)