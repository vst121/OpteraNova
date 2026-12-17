from pydantic import BaseModel, ConfigDict, Field

class LLMSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider: str = Field(default="openai", min_length=1)
    api_key: str = "local"
    model: str = Field(min_length=1)
    base_url: str | None = None
    timeout: float = Field(default=60.0, gt=0)
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    max_retries: int = Field(default=2, ge=0, le=5)
    retry_backoff_seconds: float = Field(default=1.0, ge=0.0, le=30.0)

    @classmethod
    def from_env(cls, prefix: str = "OPTERANOVA_LLM_") -> "LLMSettings":
        import os
        from dotenv import load_dotenv
        load_dotenv()
        values = {
            "provider": os.getenv(f"{prefix}PROVIDER", "openai"),
            "api_key": os.getenv(f"{prefix}API_KEY"),
            "model": os.getenv(f"{prefix}MODEL"),
            "base_url": os.getenv(f"{prefix}BASE_URL"),
            "timeout": float(os.getenv(f"{prefix}TIMEOUT", "120")),
            "max_retries": int(os.getenv(f"{prefix}MAX_RETRIES", "2")),
            "retry_backoff_seconds": float(os.getenv(f"{prefix}RETRY_BACKOFF_SECONDS", "1")),
        }
        if values["provider"] == "ollama" and not values["api_key"]:
            values["api_key"] = "local"
        if not values["api_key"] and values["provider"] != "ollama":
            raise ValueError(f"Set {prefix}API_KEY")
        if not values["model"]:
            raise ValueError(f"Set {prefix}MODEL")
        return cls(**values)
