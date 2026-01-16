"""Natural language command parser."""

import re
from pathlib import Path


class CommandParser:
    """Parse natural language input into tool commands."""

    def __init__(self):
        # パターン定義（日本語・英語両対応）
        # 順序が重要：より具体的なパターンを先に
        self.patterns = [
            # ファイル読み込み（明確な動詞が必要）
            (r"^(?:read|cat)\s+([^\s]+)", "read"),
            (r"([^\s]+)\s*(?:を|の中身を?)\s*(?:読んで|見せて|表示して|開いて)$", "read"),
            (r"^(?:読んで|見せて|表示して|開いて)\s*[「『]?([^\s「」『』]+)[」』]?$", "read"),

            # ディレクトリ一覧
            (r"(?:list|ls|一覧|構造)\s*(?:を?)?\s*(?:見せて|表示して|教えて)?", "list"),
            (r"(?:このディレクトリ|フォルダ|ここ).*(?:構造|一覧|中身)", "list"),

            # ファイル検索（glob）
            (r"\*\.(\w+)\s*(?:ファイル)?.*(?:探して|検索して|見つけて)", "glob"),
            (r"(?:find|探して|検索して|見つけて)\s*\*\.(\w+)", "glob"),
            (r"\.(\w+)\s*ファイル.*(?:探して|検索して|見つけて|一覧)", "glob"),

            # パターン検索（grep）
            (r"(?:grep)\s+[「『]?([^「」『』]+)[」』]?", "grep"),
            (r"[「『]([^「」『』]+)[」』]\s*(?:を|が)?\s*(?:含む|ある).*(?:探して|検索)", "grep"),

            # ディレクトリ作成
            (r"^(?:mkdir)\s+(.+)$", "mkdir"),
            (r"([^\s]+)\s*(?:を|に)?\s*(?:ディレクトリ|フォルダ).*(?:作成|作って)", "mkdir"),
            (r"(?:ディレクトリ|フォルダ)\s*[「『]?([^\s「」『』]+)[」』]?\s*(?:を|に)?.*(?:作成|作って)", "mkdir"),

            # ファイル/ディレクトリ削除
            (r"^(?:rm|delete)\s+(.+)$", "delete"),
            (r"([^\s]+)\s*(?:を)?\s*(?:削除して|消して)", "delete"),

            # コマンド実行
            (r"^(?:run|exec)\s+(.+)$", "run"),
            (r"(.+)\s*(?:を|って)\s*(?:実行して|走らせて)$", "run"),
            (r"^(?:実行して?|走らせて)\s+(.+)$", "run"),
        ]

        # 除外パターン（これにマッチしたらパースしない）
        self.exclude_patterns = [
            # ファイル作成・編集はLLMに任せる
            r"書いて",
            r"追加して",
            r"修正して",
            r"変更して",
            r"ファイル.*作成",  # ファイル作成はLLMに任せる
            r"作成.*ファイル",
            r"\.[a-zA-Z0-9]+.*(?:を|に)?.*作成",  # 拡張子付きファイル作成
            r"作成.*\.[a-zA-Z0-9]+",
            r"README",  # READMEファイル作成
        ]

        # 無効なパス（代名詞など）
        self.invalid_paths = {"その", "この", "あの", "どの", "ここ", "そこ", "あそこ"}

    def parse(self, text: str) -> tuple[str | None, str | None]:
        """
        Parse text and return (tool_name, args) or (None, None) if no match.
        """
        text = text.strip()

        # 除外パターンにマッチしたらLLMに任せる
        for exclude in self.exclude_patterns:
            if re.search(exclude, text):
                return None, None

        # コマンド検出
        for pattern, tool in self.patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                args = match.group(1) if match.lastindex else ""
                return self._process_match(tool, args, text)

        return None, None

    def _process_match(self, tool: str, args: str, original: str) -> tuple[str, str]:
        """Process matched pattern and return tool with cleaned args."""

        if tool == "read":
            # ファイルパスを抽出
            args = self._extract_filepath(args, original)
            if not args:
                return None, None
            return "read", args

        elif tool == "list":
            # ディレクトリパス（デフォルトは現在地）
            path = self._extract_path(original) or "."
            return "list", path

        elif tool == "glob":
            # 拡張子からパターン作成
            ext = args.strip(".*")
            return "glob", f"*.{ext}"

        elif tool == "grep":
            # 検索パターン
            if not args:
                return None, None
            return "grep", args

        elif tool == "mkdir":
            # ディレクトリパス
            path = args.strip()
            if not path:
                return None, None
            # 無効なパス（代名詞など）はスキップ
            if path in self.invalid_paths:
                return None, None
            return "mkdir", path

        elif tool == "delete":
            # 削除対象パス
            path = args.strip()
            if not path:
                return None, None
            # 無効なパス（代名詞など）はスキップ
            if path in self.invalid_paths:
                return None, None
            return "delete", path

        elif tool == "run":
            # コマンド
            if not args.strip():
                return None, None
            return "run", args.strip()

        return None, None

    def _extract_filepath(self, args: str, original: str) -> str:
        """Extract file path from text."""
        args = args.strip()

        # 明示的なパスがあればそれを使う
        if args and ("." in args or "/" in args):
            return args

        # テキストからファイル名らしきものを抽出
        file_pattern = r"([a-zA-Z_][a-zA-Z0-9_.-]*\.[a-zA-Z0-9]+)"
        match = re.search(file_pattern, original)
        if match:
            return match.group(1)

        return args if args else ""

    def _extract_path(self, text: str) -> str:
        """Extract directory path from text."""
        # パスらしきものを探す
        path_pattern = r"([./~][^\s]*|[a-zA-Z_][a-zA-Z0-9_/]*)"
        match = re.search(path_pattern, text)
        if match and "/" in match.group(1):
            return match.group(1)
        return ""
