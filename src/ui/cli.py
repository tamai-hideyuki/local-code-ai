"""CLI interface for the coding assistant."""

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.live import Live
from prompt_toolkit import prompt
from prompt_toolkit.history import FileHistory
from pathlib import Path

from ..chat import ChatSession


class CLI:
    """Command-line interface for the coding assistant."""

    def __init__(self, model: str = "deepseek-coder:6.7b", working_dir: str = "."):
        self.console = Console()
        self.session = ChatSession(model=model, working_dir=working_dir)
        self.history_file = Path.home() / ".local-code-ai-history"

    def print_welcome(self):
        """Print welcome message."""
        self.console.print(Panel.fit(
            "[bold blue]Local Code AI[/bold blue]\n"
            f"Working directory: {self.session.working_dir}\n"
            "Type your question or command. Type 'exit' to quit.\n"
            "Commands: /help, /clear, /model <name>, /cd <path>",
            border_style="blue"
        ))

    def print_help(self):
        """Print help message."""
        help_text = """
**コマンド:**
- `/help` - このヘルプを表示
- `/clear` - 会話履歴をクリア
- `/model <name>` - モデルを切り替え
- `/files` - 読み込み済みファイル一覧
- `/cd <path>` - 作業ディレクトリを変更
- `/pwd` - 現在の作業ディレクトリを表示
- `exit` または `quit` - 終了

**使用例:**
- "main.pyを読んで説明して"
- "*.pyファイルを探して"
- "「def main」を含むファイルを検索"
- "ls -laを実行して"
- "test.txtを作成して"
- "mkdir new_folder"
- "test.txtを削除して"
"""
        self.console.print(Markdown(help_text))

    def handle_command(self, cmd: str) -> bool:
        """Handle special commands. Returns True if should continue."""
        if cmd in ("exit", "quit"):
            return False
        elif cmd == "/help":
            self.print_help()
        elif cmd == "/clear":
            self.session.messages.clear()
            self.session.context.loaded_files.clear()
            self.console.print("[dim]Conversation cleared.[/dim]")
        elif cmd.startswith("/model "):
            new_model = cmd[7:].strip()
            self.session.client.model = new_model
            self.console.print(f"[dim]Switched to model: {new_model}[/dim]")
        elif cmd == "/files":
            files = self.session.context.loaded_files
            if files:
                self.console.print("Loaded files:", list(files.keys()))
            else:
                self.console.print("[dim]No files loaded.[/dim]")
        elif cmd.startswith("/cd "):
            try:
                new_dir = Path(cmd[4:].strip()).expanduser().resolve()
                if new_dir.is_dir():
                    self.session.context.working_dir = new_dir
                    self.session.working_dir = new_dir
                    self.console.print(f"[dim]Changed to: {new_dir}[/dim]")
                else:
                    self.console.print(f"[red]Directory not found: {new_dir}[/red]")
            except Exception as e:
                self.console.print(f"[red]Invalid path: {e}[/red]")
        elif cmd == "/pwd":
            self.console.print(f"Working directory: {self.session.working_dir}")
        else:
            return None  # Not a command
        return True

    def run(self):
        """Run the CLI loop."""
        self.print_welcome()

        try:
            history = FileHistory(str(self.history_file))
        except Exception:
            history = None

        while True:
            try:
                user_input = prompt(
                    "\n[You] ",
                    history=history,
                ).strip()

                if not user_input:
                    continue

                # Check for commands
                cmd_result = self.handle_command(user_input)
                if cmd_result is False:
                    self.console.print("[dim]Goodbye![/dim]")
                    break
                elif cmd_result is True:
                    continue

                # Chat with LLM
                self.console.print("\n[bold green][AI][/bold green] ", end="")

                full_response = ""
                tool_results = []

                try:
                    for chunk, tools in self.session.chat(user_input):
                        self.console.print(chunk, end="")
                        full_response += chunk
                        tool_results.extend(tools)
                except Exception as e:
                    self.console.print(f"\n[red]Error: {e}[/red]")
                    self.console.print("[dim]Is Ollama running? Try: ollama serve[/dim]")
                    continue

                self.console.print()

                # Show tool results
                if tool_results:
                    self.console.print()
                    for result in tool_results:
                        self.console.print(Panel(
                            result[:1000],
                            title="Tool Output",
                            border_style="yellow"
                        ))

            except KeyboardInterrupt:
                self.console.print("\n[dim]Use 'exit' to quit.[/dim]")
            except EOFError:
                break

        self.console.print("[dim]Session ended.[/dim]")
