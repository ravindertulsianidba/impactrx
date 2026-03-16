from abc import ABC, abstractmethod
from pydantic import BaseModel

class LLMResponse(BaseModel):
    content: str; model: str; usage: dict = {}

class BaseLLMProvider(ABC):
    @abstractmethod
    async def generate(self, messages: list[dict], model: str, temperature: float = 0.2) -> LLMResponse: ...
    @abstractmethod
    async def generate_structured(self, messages: list[dict], schema: dict, model: str, temperature: float = 0.1) -> dict: ...
