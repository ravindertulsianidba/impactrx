from functools import lru_cache
from app.llm.base import BaseLLMProvider
from app.config import settings

@lru_cache
def get_llm_provider() -> BaseLLMProvider:
    if settings.LLM_PRIMARY_PROVIDER == "anthropic" and settings.ANTHROPIC_API_KEY:
        from app.llm.anthropic_provider import AnthropicProvider
        return AnthropicProvider()
    from app.llm.openai_provider import OpenAIProvider
    return OpenAIProvider()
