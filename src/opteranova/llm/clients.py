from __future__ import annotations

import json
import time
from typing import TypeVar
import httpx
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

class OpenAICompatibleClient:
    def __init__(self, *, api_key: str, model: str, base_url: str = "https://api.openai.com/v1", timeout: float = 60.0, temperature: float = 0.0, max_retries: int = 2, retry_backoff_seconds: float = 1.0, transport: httpx.BaseTransport | None = None) -> None:
        self.api_key, self.model, self.base_url = api_key, model, base_url.rstrip("/")
        self.timeout, self.temperature, self.max_retries, self.retry_backoff_seconds, self._transport = timeout, temperature, max_retries, retry_backoff_seconds, transport

    def generate(self, *, system_instruction: str, input_text: str, output_schema: type[T]) -> T:
        schema = output_schema.model_json_schema()
        payload = {"model": self.model, "temperature": self.temperature, "messages": [{"role": "system", "content": system_instruction}, {"role": "user", "content": input_text}], "response_format": {"type": "json_schema", "json_schema": {"name": output_schema.__name__, "strict": True, "schema": schema}}}
        response = self._post(f"{self.base_url}/chat/completions", headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}, json=payload)
        self._raise_for_status(response)
        data = response.json()
        try:
            content = data["choices"][0]["message"]["content"]
            return self._parse_structured(content, output_schema)
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise ValueError("LLM returned an invalid structured response") from exc

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        if response.is_error:
            raise RuntimeError(f"LLM request failed ({response.status_code}): {response.text[:500]}")

    def _post(self, url: str, **kwargs):
        for attempt in range(self.max_retries + 1):
            try:
                with httpx.Client(timeout=self.timeout, transport=self._transport) as client:
                    response = client.post(url, **kwargs)
                if response.status_code not in {408, 429, 500, 502, 503, 504} or attempt == self.max_retries:
                    return response
            except httpx.TimeoutException:
                if attempt == self.max_retries: raise
            time.sleep(self.retry_backoff_seconds * (2 ** attempt))

    @staticmethod
    def _parse_structured(content: str, output_schema: type[T]) -> T:
        try:
            return output_schema.model_validate_json(content)
        except ValueError:
            start, end = content.find("{"), content.rfind("}")
            if start >= 0 and end > start:
                return output_schema.model_validate_json(content[start:end + 1])
            raise

class GoogleGeminiClient:
    def __init__(self, *, api_key: str, model: str, base_url: str = "https://generativelanguage.googleapis.com/v1beta", timeout: float = 60.0, temperature: float = 0.0, max_retries: int = 2, retry_backoff_seconds: float = 1.0, transport: httpx.BaseTransport | None = None) -> None:
        self.api_key, self.model, self.base_url = api_key, model, base_url.rstrip("/")
        self.timeout, self.temperature, self.max_retries, self.retry_backoff_seconds, self._transport = timeout, temperature, max_retries, retry_backoff_seconds, transport

    def generate(self, *, system_instruction: str, input_text: str, output_schema: type[T]) -> T:
        payload = {"system_instruction": {"parts": [{"text": system_instruction}]}, "contents": [{"role": "user", "parts": [{"text": input_text}]}], "generationConfig": {"temperature": self.temperature, "responseMimeType": "application/json", "responseSchema": self._google_schema(output_schema.model_json_schema())}}
        response = self._post(f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}", headers={"Content-Type": "application/json"}, json=payload)
        if response.is_error:
            raise RuntimeError(f"LLM request failed ({response.status_code}): {response.text[:500]}")
        try:
            content = response.json()["candidates"][0]["content"]["parts"][0]["text"]
            return self._parse_structured(content, output_schema)
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise ValueError("LLM returned an invalid structured response") from exc

    @classmethod
    def _google_schema(cls, schema: dict) -> dict:
        """Convert Pydantic JSON Schema to Gemini's restricted response schema."""
        allowed = {"type", "description", "enum", "format", "nullable", "required", "properties", "items"}
        result = {}
        for key, value in schema.items():
            if key not in allowed or key in {"$defs", "$ref", "additionalProperties", "title", "default"}:
                continue
            if key == "type" and isinstance(value, str):
                result[key] = value.upper()
            elif key == "properties" and isinstance(value, dict):
                result[key] = {name: cls._google_schema(child) for name, child in value.items()}
            elif key == "items" and isinstance(value, dict):
                result[key] = cls._google_schema(value)
            else:
                result[key] = value
        return result

    @staticmethod
    def _parse_structured(content: str, output_schema: type[T]) -> T:
        try:
            return output_schema.model_validate_json(content)
        except ValueError:
            start, end = content.find("{"), content.rfind("}")
            if start >= 0 and end > start:
                return output_schema.model_validate_json(content[start:end + 1])
            raise

    def _post(self, url: str, **kwargs):
        for attempt in range(self.max_retries + 1):
            try:
                with httpx.Client(timeout=self.timeout, transport=self._transport) as client:
                    response = client.post(url, **kwargs)
                if response.status_code not in {408, 429, 500, 502, 503, 504} or attempt == self.max_retries:
                    return response
            except httpx.TimeoutException:
                if attempt == self.max_retries: raise
            time.sleep(self.retry_backoff_seconds * (2 ** attempt))
