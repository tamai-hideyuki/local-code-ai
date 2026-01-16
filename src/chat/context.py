"""Context management for chat sessions."""

from pathlib import Path


class ContextManager:
    """Manages context for LLM interactions."""

    def __init__(self, working_dir: str = "."):
        self.working_dir = Path(working_dir).resolve()
        self.loaded_files: dict[str, str] = {}

    def get_system_prompt(self) -> str:
        """Generate system prompt with context."""
        return f"""あなたはローカルで動作するコーディングアシスタントです。
作業ディレクトリ: {self.working_dir}

ユーザーがアクションを要求したら、必ずツール呼び出しを使って実行してください。
説明だけでなく、実際にツールを呼び出してください。

ツール呼び出し形式: [TOOL: ツール名](引数)

利用可能なツール:
- read - ファイル読み込み: [TOOL: read](ファイル名)
- write - ファイル書き込み: [TOOL: write](ファイル名, 内容)
- list - ディレクトリ一覧: [TOOL: list](.)
- grep - パターン検索: [TOOL: grep](パターン, .)
- glob - ファイル検索: [TOOL: glob](*.py)
- run - コマンド実行: [TOOL: run](コマンド)

重要なルール:
1. ユーザーが「作成して」「実行して」と言ったら、必ず[TOOL: ...]を使って実行する
2. コマンド例を説明するだけでなく、実際に実行する
3. 「実行」と言われたら、直前の会話で言及したコマンドを[TOOL: run](...)で実行する
4. ファイル作成は[TOOL: write](ファイル名, 内容)または[TOOL: run](touch ファイル名)で行う

例1:
User: main.pyを見せて
Assistant: [TOOL: read](main.py)

例2:
User: docs.txtを作成して
Assistant: [TOOL: write](docs.txt, )

例3:
User: ls -laを実行して
Assistant: [TOOL: run](ls -la)

簡潔に応答してください。"""

    def add_file_context(self, path: str, content: str):
        """Add file content to context."""
        self.loaded_files[path] = content

    def get_file_context(self) -> str:
        """Get loaded files as context string."""
        if not self.loaded_files:
            return ""
        parts = ["Loaded files:"]
        for path, content in self.loaded_files.items():
            parts.append(f"\n--- {path} ---\n{content[:2000]}")
        return "\n".join(parts)
