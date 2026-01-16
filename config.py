"""Configuration for Local Code AI."""

import os

# Default model to use
DEFAULT_MODEL = os.environ.get("LOCAL_AI_MODEL", "deepseek-coder:6.7b")

# Alternative models (smaller/larger)
MODELS = {
    "small": "deepseek-coder:1.3b",
    "medium": "deepseek-coder:6.7b",
    "large": "deepseek-coder:33b",
    "codellama": "codellama:7b",
}

# Ollama settings
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
