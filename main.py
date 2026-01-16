#!/usr/bin/env python3
"""Local Code AI - A local coding assistant powered by Ollama."""

import argparse
import sys

from config import DEFAULT_MODEL, MODELS
from src.ui import CLI
from src.llm import OllamaClient


def check_ollama():
    """Check if Ollama is available and model is installed."""
    try:
        client = OllamaClient()
        models = client.list_models()
        if not models:
            print("Warning: No models found. Run: ollama pull deepseek-coder:6.7b")
            return False
        return True
    except Exception as e:
        print(f"Error connecting to Ollama: {e}")
        print("Make sure Ollama is running: ollama serve")
        return False


def main():
    parser = argparse.ArgumentParser(description="Local Code AI Assistant")
    parser.add_argument(
        "-m", "--model",
        default=DEFAULT_MODEL,
        help=f"Model to use (default: {DEFAULT_MODEL})"
    )
    parser.add_argument(
        "--list-models",
        action="store_true",
        help="List available models"
    )
    parser.add_argument(
        "-q", "--query",
        help="Single query mode (non-interactive)"
    )
    parser.add_argument(
        "-d", "--directory",
        default=".",
        help="Target directory to work with (default: current directory)"
    )

    args = parser.parse_args()

    # Check Ollama connection
    if not check_ollama():
        sys.exit(1)

    # List models
    if args.list_models:
        client = OllamaClient()
        print("Available models:")
        for model in client.list_models():
            print(f"  - {model}")
        return

    # Single query mode
    if args.query:
        from src.chat import ChatSession
        session = ChatSession(model=args.model, working_dir=args.directory)
        response, tools = session.chat_sync(args.query)
        print(response)
        for tool_result in tools:
            print(f"\n{tool_result}")
        return

    # Interactive mode
    cli = CLI(model=args.model, working_dir=args.directory)
    cli.run()


if __name__ == "__main__":
    main()
