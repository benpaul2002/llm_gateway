from anthropic import AsyncAnthropic
from .base import BaseProvider, ChatRequest, ChatStreamChunk, Usage
from typing import AsyncIterator
import os

class AnthropicProvider(BaseProvider):
    def __init__(self, default_model: str, api_key: str = os.getenv("ANTHROPIC_API_KEY")):
        super().__init__(default_model)
        self.anthropic_client = AsyncAnthropic(api_key=api_key)

    async def chat(self, request: ChatRequest) -> AsyncIterator[ChatStreamChunk]:
        model = self.resolve_model(request)
        system = next((m.content for m in request.messages if m.role == "system"), None)
        messages = [{"role": m.role, "content": m.content} for m in request.messages if m.role != "system"]
        input_tokens: int | None = None
        async with self.anthropic_client.messages.stream(
            model=model,
            messages=messages,
            system=system,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        ) as stream:
            async for event in stream:
                if event.type == "message_start":
                    input_tokens = event.message.usage.input_tokens
                elif event.type == "content_block_delta" and event.delta.type == "text_delta":
                    yield ChatStreamChunk(delta=event.delta.text)
                elif event.type == "message_delta" and event.delta.stop_reason:
                    yield ChatStreamChunk(delta="", finish_reason="stop", usage=Usage(input_tokens=input_tokens, output_tokens=event.usage.output_tokens))
