from __future__ import annotations

import json
from typing import TypeVar
import httpx
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

class OpenAICompatibleClient:
    def __init__(self, *, api_key: str, model: str, base_url: str = "https://api.openai.com/v1", timeout: float = 60.0, temperature: float = 0.0, transport: httpx.BaseTransport | None = None) -> None:
        self.api_key, self.model, self.base_url = api_key, model, base_url.rstrip("/")
        self.timeout, self.temperature, self._transport = timeout, temperature, transport

    def generate(self, *, system_instruction: str, input_text: str, output_schema: type[T]) -> T:
        schema = output_schema.model_json_schema()
        payload = {"model": self.model, "temperature": self.temperature, "messages": [{"role": "system", "content": system_instruction}, {"role": "user", "content": input_text}], "response_format": {"type": "json_schema", "json_schema": {"name": output_schema.__name__, "strict": True, "schema": schema}}}
        with httpx.Client(timeout=self.timeout, transport=self._transport) as client:
            response = client.post(f"{self.base_url}/chat/completions", headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}, json=payload)
        self._raise_for_status(response)
        data = response.json()
        try:
            content = data["choices"][0]["message"]["content"]
            return output_schema.model_validate_json(content)
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise ValueError("LLM returned an invalid structured response") from exc

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        if response.is_error:
            raise RuntimeError(f"LLM request failed ({response.status_code}): {response.text[:500]}")

class GoogleGeminiClient:
    def __init__(self, *, api_key: str, model: str, base_url: str = "https://generativelanguage.googleapis.com/v1beta", timeout: float = 60.0, temperature: float = 0.0, transport: httpx.BaseTransport | None = None) -> None:
        self.api_key, self.model, self.base_url = api_key, model, base_url.rstrip("/")
        self.timeout, self.temperature, self._transport = timeout, temperature, transport

    def generate(self, *, system_instruction: str, input_text: str, output_schema: type[T]) -> T:
        payload = {"system_instruction": {"parts": [{"text": system_instruction}]}, "contents": [{"role": "user", "parts": [{"text": input_text}]}], "generationConfig": {"temperature": self.temperature, "responseMimeType": "application/json", "responseSchema": output_schema.model_json_schema()}}
        with httpx.Client(timeout=self.timeout, transport=self._transport) as client:
            response = client.post(f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}", headers={"Content-Type": "application/json"}, json=payload)
        if response.is_error:
            raise RuntimeError(f"LLM request failed ({response.status_code}): {response.text[:500]}")
        try:
            content = response.json()["candidates"][0]["content"]["parts"][0]["text"]
            return output_schema.model_validate_json(content)
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise ValueError("LLM returned an invalid structured response") from exc
