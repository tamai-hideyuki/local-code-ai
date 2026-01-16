# Local Code AI 使い方ガイド

Ollamaを使用したローカルで動作するCLIベースのコーディングサポートAI

## クイックスタート

```bash
cd local-code-ai

# 仮想環境を作成・有効化
python3 -m venv venv
source venv/bin/activate

# 依存パッケージをインストール
pip install -r requirements.txt

# Ollamaでモデルをダウンロード（別ターミナルで）
ollama pull deepseek-coder:6.7b

# 起動
python main.py
```

## セットアップ（詳細）

### 1. Ollamaのインストール

```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.com/install.sh | sh
```

### 2. Ollamaの起動

```bash
ollama serve
```

> 「address already in use」エラーが出たら、すでに起動済みです。

### 3. モデルのダウンロード

```bash
# 推奨（6.7Bモデル、約4GB）
ollama pull deepseek-coder:6.7b

# 軽量版（1.3Bモデル、約1GB）
ollama pull deepseek-coder:1.3b

# 代替モデル
ollama pull codellama:7b
```

### 4. Python仮想環境のセットアップ

macOS（Homebrew Python）では仮想環境が必須です：

```bash
cd local-code-ai

# 仮想環境を作成
python3 -m venv venv

# 有効化
source venv/bin/activate

# パッケージインストール
pip install -r requirements.txt
```

> 次回以降は `source venv/bin/activate` で有効化してから使用します。

## 起動方法

### 対話モード（通常使用）

```bash
python main.py
```

### モデルを指定して起動

```bash
python main.py -m codellama:7b
python main.py -m deepseek-coder:1.3b
```

### 単発クエリモード

```bash
python main.py -q "Pythonでクイックソートを実装して"
```

### 利用可能なモデル一覧

```bash
python main.py --list-models
```

### 別のリポジトリを対象にする

```bash
# 特定のディレクトリを対象に起動
python main.py -d /path/to/your/project

# 例：別のリポジトリで作業
python main.py -d ~/Projects/my-other-repo

# モデル指定と組み合わせ
python main.py -m codellama:7b -d ~/Projects/my-app
```

## 対話モードのコマンド

| コマンド | 説明 |
|---------|------|
| `/help` | ヘルプを表示 |
| `/clear` | 会話履歴をクリア |
| `/model <name>` | モデルを切り替え |
| `/files` | 読み込み済みファイル一覧 |
| `/cd <path>` | 作業ディレクトリを変更 |
| `/pwd` | 現在の作業ディレクトリを表示 |
| `exit` または `quit` | 終了 |

## 使用例

### ファイルを読む

```
[You] main.pyを読んで説明して
```

### コードを生成

```
[You] Pythonでフィボナッチ数列を計算する関数を書いて
```

### ファイルを検索

```
[You] *.pyファイルを全部見つけて
```

### パターン検索

```
[You] "def main"を含むファイルを探して
```

### シェルコマンド実行

```
[You] ls -laを実行して
```

### ディレクトリ構造

```
[You] このディレクトリの構造を見せて
```

### ファイル作成

```
[You] test.txtを作成して
[You] hello.pyを作成して「Hello World」と出力するコードを書いて
```

### ファイル編集

```
[You] main.pyの「old_text」を「new_text」に変更して
```

### ファイル/ディレクトリ削除

```
[You] test.txtを削除して
[You] rm temp_dir
```

### ディレクトリ作成

```
[You] mkdir new_folder
[You] srcディレクトリを作成して
```

## 既知の制限事項

### パス指定時の注意

フルパスと日本語を混在させると正しく解釈されない場合があります。

**うまくいかない例:**
```
[You] /Users/name/project/README.mdを作成して
```

**推奨される方法:**

1. 先に作業ディレクトリを変更する
```
[You] /cd /Users/name/project
[You] README.mdを作成して
```

2. または起動時に指定
```bash
python main.py -d /Users/name/project
```

### LLMの応答品質

- 使用するモデルによって応答品質が異なります
- 複雑な指示は分割して伝えると成功率が上がります
- 「実行して」だけでは文脈を理解できない場合があります

## 環境変数

| 変数 | 説明 | デフォルト |
|------|------|-----------|
| `LOCAL_AI_MODEL` | 使用するモデル | `deepseek-coder:6.7b` |
| `OLLAMA_HOST` | OllamaのホストURL | `http://localhost:11434` |

## トラブルシューティング

### pip installでエラー（externally-managed-environment）

macOSのHomebrewでインストールしたPythonでは、システム保護のためpip直接インストールが禁止されています。

**解決策:** 仮想環境を使用する

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Ollamaに接続できない

```bash
# Ollamaが起動しているか確認
curl http://localhost:11434/api/tags

# 起動していなければ
ollama serve
```

### モデルが見つからない

```bash
# モデル一覧を確認
ollama list

# モデルをダウンロード
ollama pull deepseek-coder:6.7b
```

### 応答が遅い

- GPUがない場合、7Bモデルは遅いことがあります
- 軽量モデル（1.3B）を試してください

```bash
python main.py -m deepseek-coder:1.3b
```

## 推奨ハードウェア

| モデルサイズ | 必要メモリ | GPU推奨 |
|-------------|-----------|---------|
| 1.3B | 4GB RAM | 不要 |
| 6.7B | 8GB RAM | 推奨 |
| 33B | 32GB RAM | 必須 |

### Apple Silicon Mac向け推奨

| スペック | 推奨モデル |
|----------|-----------|
| M1/M2 (8GB) | deepseek-coder:1.3b |
| M1/M2 Pro (16GB) | deepseek-coder:6.7b |
| M3/M4 Pro (24GB+) | deepseek-coder:6.7b（業務併用OK） |
