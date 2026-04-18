import pickle
import os
from providers.base import BaseProvider
from providers.ollama import OllamaProvider
from providers.base import ChatRequest

class Router:
    def __init__(self, model_pkl_path: str, ollama_model_easy: str = "tinyllama", ollama_model_medium: str = "llama3.2:1b", ollama_model_hard: str = "llama3.2:3b"):
        self.providers = {
            "easy": OllamaProvider(ollama_model_easy),
            "medium": OllamaProvider(ollama_model_medium),
            "hard": OllamaProvider(ollama_model_hard),
        }

        if os.path.exists(model_pkl_path):
            with open(model_pkl_path, "rb") as f:
                self.model = pickle.load(f)
        else:
            self.model = None

    def route(self, request: ChatRequest) -> BaseProvider:
        if self.model is None:
            return self.providers["easy"]
        prompt = request.messages[-1].content
        difficulty = self.model.predict([prompt])[0]
        if difficulty in self.providers:
            return self.providers[difficulty]
        else:
            raise ValueError(f"Invalid difficulty: {difficulty}")
