from opteranova.llm import LLMSettings

def test_settings_reads_environment_values(monkeypatch):
    monkeypatch.setenv("TEST_LLM_PROVIDER", "google")
    monkeypatch.setenv("TEST_LLM_API_KEY", "test-key")
    monkeypatch.setenv("TEST_LLM_MODEL", "test-model")
    settings = LLMSettings.from_env("TEST_LLM_")
    assert settings.provider == "google"
    assert settings.model == "test-model"
