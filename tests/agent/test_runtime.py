from opteranova.agent import create_extraction_coordinator
from opteranova.llm import LLMSettings

def test_runtime_wires_configured_openrouter_client():
    coordinator = create_extraction_coordinator(settings=LLMSettings(provider="openrouter", api_key="secret", model="openai/test"))
    assert coordinator is not None
