import httpx
import pytest
from pydantic import BaseModel

from opteranova.llm import GoogleGeminiClient, LLMSettings, OpenAICompatibleClient, create_llm_client

class Output(BaseModel):
    answer: str

def test_openai_compatible_client_parses_structured_output():
    def handler(request):
        assert request.url.path == "/v1/chat/completions"
        assert request.headers["Authorization"] == "Bearer secret"
        return httpx.Response(200, json={"choices": [{"message": {"content": '{"answer":"ok"}'}}]})
    result = OpenAICompatibleClient(api_key="secret", model="test-model", base_url="https://provider.test/v1", transport=httpx.MockTransport(handler)).generate(system_instruction="system", input_text="hello", output_schema=Output)
    assert result.answer == "ok"

def test_google_client_parses_structured_output():
    def handler(request):
        assert ":generateContent" in str(request.url)
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": '{"answer":"gemini"}'}]}}]})
    result = GoogleGeminiClient(api_key="secret", model="gemini-test", base_url="https://google.test/v1beta", transport=httpx.MockTransport(handler)).generate(system_instruction="system", input_text="hello", output_schema=Output)
    assert result.answer == "gemini"

def test_settings_and_factory_support_openrouter(monkeypatch):
    monkeypatch.setenv("TEST_LLM_API_KEY", "secret")
    monkeypatch.setenv("TEST_LLM_MODEL", "openai/test")
    settings = LLMSettings.from_env("TEST_LLM_")
    client = create_llm_client(settings.model_copy(update={"provider": "openrouter"}))
    assert client.base_url == "https://openrouter.ai/api/v1"

def test_unknown_provider_is_rejected():
    with pytest.raises(ValueError, match="Unsupported"):
        create_llm_client(LLMSettings(provider="unknown", api_key="x", model="y"))
