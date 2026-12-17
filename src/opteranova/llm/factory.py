from .clients import GoogleGeminiClient, OpenAICompatibleClient
from .config import LLMSettings

def create_llm_client(settings: LLMSettings):
    provider = settings.provider.casefold()
    if provider in {"openai", "openrouter", "ollama"}:
        default = {"openrouter": "https://openrouter.ai/api/v1", "ollama": "http://localhost:11434/v1"}.get(provider, "https://api.openai.com/v1")
        return OpenAICompatibleClient(api_key=settings.api_key or "ollama", model=settings.model, base_url=settings.base_url or default, timeout=settings.timeout, temperature=settings.temperature, max_retries=settings.max_retries, retry_backoff_seconds=settings.retry_backoff_seconds)
    if provider in {"google", "gemini"}:
        return GoogleGeminiClient(api_key=settings.api_key, model=settings.model, base_url=settings.base_url or "https://generativelanguage.googleapis.com/v1beta", timeout=settings.timeout, temperature=settings.temperature, max_retries=settings.max_retries, retry_backoff_seconds=settings.retry_backoff_seconds)
    raise ValueError(f"Unsupported LLM provider: {settings.provider}")
