from openai import AsyncOpenAI
from .base import BaseProvider, ChatRequest, ChatStreamChunk, Usage
from typing import AsyncIterator
import os

class OpenAIProvider(BaseProvider):
    def __init__(self, default_model: str, api_key: str = os.getenv("OPENAI_API_KEY")):
        super().__init__(default_model)
        self.openai_client = AsyncOpenAI(api_key=api_key)

    async def chat(self, request: ChatRequest) -> AsyncIterator[ChatStreamChunk]:
        model = self.resolve_model(request)
        messages = [{"role": message.role, "content": message.content} for message in request.messages]
        response = await self.openai_client.chat.completions.create(
            model=model,
            messages=messages,
            stream=True,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            stream_options={
                "include_usage": True,
            }
        )
        async for chunk in response:
            if not chunk.choices:
                # usage-only chunk (sent last when include_usage=True)
                yield ChatStreamChunk(delta="", usage=Usage(input_tokens=chunk.usage.prompt_tokens, output_tokens=chunk.usage.completion_tokens))
            else:
                choice = chunk.choices[0]
                yield ChatStreamChunk(delta=choice.delta.content or "", finish_reason="stop" if choice.finish_reason == "stop" else None)