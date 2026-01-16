"""Ollama API client for local LLM interaction."""

import ollama
from typing import Generator


class OllamaClient:
    """Client for interacting with Ollama API."""

    def __init__(self, model: str = "deepseek-coder:6.7b"):
        self.model = model
        self.client = ollama.Client()

    def chat(self, messages: list[dict], stream: bool = True) -> Generator[str, None, None] | str:
        """Send chat messages and get response."""
        if stream:
            return self._stream_chat(messages)
        else:
            response = self.client.chat(model=self.model, messages=messages)
            return response["message"]["content"]

    def _stream_chat(self, messages: list[dict]) -> Generator[str, None, None]:
        """Stream chat response token by token."""
        stream = self.client.chat(model=self.model, messages=messages, stream=True)
        for chunk in stream:
            if "message" in chunk and "content" in chunk["message"]:
                yield chunk["message"]["content"]

    def list_models(self) -> list[str]:
        """List available models."""
        response = self.client.list()
        # Handle both dict and object responses
        if hasattr(response, "models"):
            models = response.models
        elif isinstance(response, dict):
            models = response.get("models", [])
        else:
            models = []

        result = []
        for m in models:
            if hasattr(m, "model"):
                result.append(m.model)
            elif isinstance(m, dict):
                result.append(m.get("name", m.get("model", "")))
        return result

    def check_model_available(self) -> bool:
        """Check if the configured model is available."""
        available = self.list_models()
        return any(self.model in m for m in available)
