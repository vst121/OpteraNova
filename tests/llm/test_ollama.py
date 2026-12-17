from opteranova.llm import LLMSettings, create_llm_client

def test_ollama_uses_local_openai_compatible_endpoint():
    client = create_llm_client(LLMSettings(provider="ollama", model="gemma3"))
    assert client.base_url == "http://localhost:11434/v1"
