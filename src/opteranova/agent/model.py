from typing import Protocol, TypeVar
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

class StructuredModelClient(Protocol):
    def generate(self, *, system_instruction: str, input_text: str, output_schema: type[T]) -> T: ...

class FakeStructuredModel:
    """Deterministic test double; it never calls a model provider."""
    def __init__(self, response: BaseModel | None = None) -> None:
        self.response = response
        self.calls: list[dict[str, object]] = []

    def generate(self, *, system_instruction: str, input_text: str, output_schema: type[T]) -> T:
        self.calls.append({"system_instruction": system_instruction, "input_text": input_text, "output_schema": output_schema})
        if self.response is None:
            return output_schema.model_validate({})
        return output_schema.model_validate(self.response.model_dump())
