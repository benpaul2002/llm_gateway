from pydantic import BaseModel
from typing import Literal, AsyncIterator
from abc import ABC, abstractmethod

class Message(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str

class ChatRequest(BaseModel):
    messages: list[Message]
    model: str | None = None
    temperature: float = 0.7
    max_tokens: int = 1024
    user_id: str

class Usage(BaseModel):
    input_tokens: int | None = None
    output_tokens: int | None = None

class ChatStreamChunk(BaseModel):
    delta: str
    finish_reason: str | None = None
    usage: Usage | None = None

class BaseProvider(ABC):
    def __init__(self, default_model: str):
        self.default_model = default_model

    def resolve_model(self, request: ChatRequest) -> str:
        if request.model is None:
            return self.default_model
        return request.model

    @abstractmethod
    async def chat(self, request: ChatRequest) -> AsyncIterator[ChatStreamChunk]:
        pass