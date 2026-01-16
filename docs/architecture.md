# Local Code AI アーキテクチャ

## 概要

Ollamaをバックエンドに使用したローカル動作のコーディングAIアシスタント。

## 技術スタック

- **言語**: Python 3.11+
- **LLMバックエンド**: Ollama
- **推奨モデル**: deepseek-coder:6.7b
- **CLI**: rich（リッチなターミナル出力）
- **入力**: prompt-toolkit（履歴・補完対応）

## プロジェクト構造

```
local-code-ai/
├── main.py              # エントリーポイント
├── config.py            # 設定管理
├── requirements.txt     # 依存関係
├── docs/
│   ├── usage.md         # 使い方ガイド
│   └── architecture.md  # 本ドキュメント
├── src/
│   ├── __init__.py
│   ├── llm/
│   │   ├── __init__.py
│   │   └── ollama_client.py   # Ollama API連携
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── file_ops.py        # ファイル読み書き
│   │   ├── code_search.py     # コード検索（grep, glob）
│   │   └── shell.py           # コマンド実行
│   ├── chat/
│   │   ├── __init__.py
│   │   ├── session.py         # チャットセッション管理
│   │   └── context.py         # コンテキスト管理
│   └── ui/
│       ├── __init__.py
│       └── cli.py             # CLIインターフェース
└── venv/                # Python仮想環境（gitignore推奨）
```

## コンポーネント説明

### main.py
- CLIの引数解析
- Ollama接続チェック
- 対話モード/単発クエリモードの切り替え

### src/llm/ollama_client.py
- Ollama APIとの通信
- ストリーミング応答対応
- モデル一覧取得

### src/tools/
- **file_ops.py**: ファイル読み込み・書き込み・ディレクトリ一覧
- **code_search.py**: パターン検索（grep）、ファイル検索（glob）
- **shell.py**: シェルコマンド実行

### src/chat/
- **session.py**: チャットセッション管理、ツール呼び出し判定・実行
- **context.py**: システムプロンプト生成、ファイルコンテキスト管理

### src/ui/cli.py
- 対話型REPL
- コマンド解析（/help, /clear, /model, /cd, /pwd）
- リッチな出力表示

## データフロー

```
ユーザー入力
    ↓
CLI (cli.py)
    ↓
ChatSession (session.py)
    ↓
OllamaClient (ollama_client.py) ←→ Ollama API
    ↓
LLM応答（ストリーミング）
    ↓
ツール呼び出し判定
    ↓ （ツールが必要な場合）
Tools (file_ops, code_search, shell)
    ↓
結果をユーザーに表示
```

## ツール呼び出し形式

LLMは以下の形式でツールを呼び出します：

```
[TOOL: tool_name](arguments)
```

例：
- `[TOOL: read](main.py)` - ファイル読み込み
- `[TOOL: grep](def main, .)` - パターン検索
- `[TOOL: run](ls -la)` - コマンド実行

## 制限事項

- ローカルLLM（7B程度）の精度限界
- 長いコードのコンテキスト処理に制約
- マルチファイル編集は苦手
- 複雑なリファクタリングには向かない

## 拡張ポイント

1. **新しいツールの追加**: `src/tools/` に関数を追加し、`session.py` の `_execute_tool` に登録
2. **モデル切り替え**: `/model` コマンドまたは `-m` オプションで対応
3. **API連携追加**: `src/llm/` に新しいクライアントを追加可能
