from ollama import AsyncClient
from .base import BaseProvider, ChatRequest, ChatStreamChunk, Usage
from typing import AsyncIterator
import os

class OllamaProvider(BaseProvider):
    def __init__(self, default_model: str, base_url: str = os.getenv("OLLAMA_BASE_URL")):
        super().__init__(default_model)
        self.ollama_client = AsyncClient(host=base_url)

    async def chat(self, request: ChatRequest) -> AsyncIterator[ChatStreamChunk]:
        model = self.resolve_model(request)
        messages = [{"role": message.role, "content": message.content} for message in request.messages]
        response = await self.ollama_client.chat(
            model=model,
            messages=messages,
            stream=True,
            options={
                "temperature": request.temperature,
                "num_predict": request.max_tokens,
            }
        )
        async for chunk in response:
            usage = Usage(input_tokens=chunk.get('prompt_eval_count'), output_tokens=chunk.get('eval_count')) if chunk['done'] else None
            yield ChatStreamChunk(delta=chunk['message']['content'] or "", finish_reason="stop" if chunk['done'] else None, usage=usage)