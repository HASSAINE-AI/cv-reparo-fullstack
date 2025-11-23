import os

from agents import OpenAIChatCompletionsModel
from openai import AsyncOpenAI

from app.core.config import settings

USE_LOCAL_MODEL = os.getenv("USE_LOCAL_MODEL", "false")

model: str | OpenAIChatCompletionsModel = settings.MODEL_NAME  # default model
spell_model: str | OpenAIChatCompletionsModel = settings.MODEL_NAME


if settings.USE_LOCAL_MODEL:  # if local model is enabled, use the local model
    model = OpenAIChatCompletionsModel(
        model=settings.LOCAL_MODEL_NAME,
        openai_client=AsyncOpenAI(
            base_url=settings.OLLAMA_HOST + "/v1",
            api_key="ollama",  # Placeholder API key for Ollama
        ),
    )
    spell_model = OpenAIChatCompletionsModel(
        model=settings.LOCAL_MODEL_NAME,
        openai_client=AsyncOpenAI(
            base_url=settings.OLLAMA_HOST + "/v1",
            api_key="ollama",  # Placeholder API key for Ollama
        ),
    )
