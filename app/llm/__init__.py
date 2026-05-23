from functools import lru_cache

from app.llm.base import LLMClient
from app.llm.errors import LLMConfigurationError
from app.llm.gemini_client import GeminiLLMClient
from app.llm.openai_client import OpenAILLMClient
from app.settings import settings


@lru_cache(maxsize=1)
def get_llm_client() -> LLMClient:
    provider = settings.llm_provider.lower().strip()

    if provider == "openai":
        return OpenAILLMClient()

    if provider == "gemini":
        return GeminiLLMClient()

    raise LLMConfigurationError(f"Unsupported LLM provider: {settings.llm_provider}")
