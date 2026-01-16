"""Chat session management."""

import re
from pathlib import Path
from ..llm import OllamaClient
from ..tools import read_file, write_file, list_directory, make_directory, delete_file, edit_file, grep_search, glob_search, run_command
from ..tools.command_parser import CommandParser
from .context import ContextManager


class ChatSession:
    """Manages a chat session with the LLM."""

    def __init__(self, model: str = "deepseek-coder:6.7b", working_dir: str = "."):
        self.client = OllamaClient(model=model)
        self.context = ContextManager(working_dir=working_dir)
        self.working_dir = self.context.working_dir
        self.messages: list[dict] = []
        self.tool_pattern = re.compile(r'\[TOOL:\s*(\w+)\]\(([^)]*)\)')
        self.command_parser = CommandParser()

    def _build_messages(self, user_input: str) -> list[dict]:
        """Build message list for LLM."""
        messages = [{"role": "system", "content": self.context.get_system_prompt()}]

        # Add file context if any
        file_ctx = self.context.get_file_context()
        if file_ctx:
            messages.append({"role": "system", "content": file_ctx})

        # Add conversation history (last 10 messages)
        messages.extend(self.messages[-10:])
        messages.append({"role": "user", "content": user_input})
        return messages

    def _resolve_path(self, path: str) -> str:
        """Resolve path relative to working directory."""
        p = Path(path)
        if not p.is_absolute():
            return str(self.working_dir / p)
        return path

    def _execute_tool(self, tool_name: str, args: str) -> str:
        """Execute a tool and return result."""
        args = args.strip()

        if tool_name == "read":
            filepath = self._resolve_path(args)
            result = read_file(filepath)
            self.context.add_file_context(args, result)
            return result
        elif tool_name == "write":
            # Parse filepath and content
            parts = args.split(",", 1)
            filepath = self._resolve_path(parts[0].strip())
            content = parts[1].strip() if len(parts) == 2 else ""
            return write_file(filepath, content)
        elif tool_name == "list":
            path = self._resolve_path(args) if args else str(self.working_dir)
            return list_directory(path)
        elif tool_name == "grep":
            parts = args.split(",", 1)
            pattern = parts[0].strip()
            path = self._resolve_path(parts[1].strip()) if len(parts) > 1 else str(self.working_dir)
            return grep_search(pattern, path)
        elif tool_name == "glob":
            return glob_search(args, str(self.working_dir))
        elif tool_name == "mkdir":
            path = self._resolve_path(args)
            return make_directory(path)
        elif tool_name == "delete" or tool_name == "rm":
            path = self._resolve_path(args)
            return delete_file(path)
        elif tool_name == "edit":
            # Format: old_text|||new_text|||filepath
            parts = args.split("|||")
            if len(parts) == 3:
                old_text, new_text, filepath = parts
                filepath = self._resolve_path(filepath.strip())
                return edit_file(filepath, old_text.strip(), new_text.strip())
            return "Error: edit requires format: old_text|||new_text|||filepath"
        elif tool_name == "run":
            return run_command(args, cwd=str(self.working_dir))
        else:
            return f"Unknown tool: {tool_name}"

    def _process_response(self, response: str) -> tuple[str, list[str]]:
        """Process response and execute any tool calls."""
        tool_results = []
        matches = self.tool_pattern.findall(response)

        # プレースホルダーや無効な引数を除外
        placeholder_args = {
            "filepath", "path", "filename", "content", "pattern",
            "command", "actual_filename.py", "tool_name", "arguments"
        }

        for tool_name, args in matches:
            args_stripped = args.strip()
            # プレースホルダーはスキップ
            if args_stripped.lower() in placeholder_args:
                continue
            # 空の引数もスキップ
            if not args_stripped:
                continue
            result = self._execute_tool(tool_name, args)
            tool_results.append(f"[{tool_name}] {result}")

        return response, tool_results

    def _try_direct_command(self, user_input: str) -> tuple[str, str] | None:
        """Try to parse user input as a direct command."""
        tool, args = self.command_parser.parse(user_input)
        if tool and args:
            return tool, args
        return None

    def chat(self, user_input: str) -> tuple[str, list[str]]:
        """Send message and get response with tool execution."""

        # まず自然言語コマンドとして解釈を試みる
        direct_cmd = self._try_direct_command(user_input)
        if direct_cmd:
            tool, args = direct_cmd
            result = self._execute_tool(tool, args)
            yield f"[{tool}] を実行しました\n", [f"[{tool}] {result}"]
            return

        # LLMに問い合わせ
        messages = self._build_messages(user_input)

        # Collect streamed response
        full_response = ""
        for chunk in self.client.chat(messages, stream=True):
            full_response += chunk
            yield chunk, []

        # Store in history
        self.messages.append({"role": "user", "content": user_input})
        self.messages.append({"role": "assistant", "content": full_response})

        # Process tool calls
        _, tool_results = self._process_response(full_response)
        if tool_results:
            yield "\n", tool_results

    def chat_sync(self, user_input: str) -> tuple[str, list[str]]:
        """Synchronous chat for testing."""

        # まず自然言語コマンドとして解釈を試みる
        direct_cmd = self._try_direct_command(user_input)
        if direct_cmd:
            tool, args = direct_cmd
            result = self._execute_tool(tool, args)
            return f"[{tool}] を実行しました", [f"[{tool}] {result}"]

        messages = self._build_messages(user_input)
        response = self.client.chat(messages, stream=False)

        self.messages.append({"role": "user", "content": user_input})
        self.messages.append({"role": "assistant", "content": response})

        return self._process_response(response)
