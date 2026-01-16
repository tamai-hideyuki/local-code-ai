"""File operation tools."""

import os
from pathlib import Path


def read_file(path: str) -> str:
    """Read file contents."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: File not found: {path}"
    except Exception as e:
        return f"Error reading file: {e}"


def write_file(path: str, content: str) -> str:
    """Write content to file."""
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote to {path}"
    except Exception as e:
        return f"Error writing file: {e}"


def make_directory(path: str) -> str:
    """Create a directory."""
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        return f"Successfully created directory: {path}"
    except Exception as e:
        return f"Error creating directory: {e}"


def delete_file(path: str) -> str:
    """Delete a file or directory."""
    try:
        p = Path(path)
        if p.is_file():
            p.unlink()
            return f"Successfully deleted file: {path}"
        elif p.is_dir():
            import shutil
            shutil.rmtree(p)
            return f"Successfully deleted directory: {path}"
        else:
            return f"Error: Not found: {path}"
    except Exception as e:
        return f"Error deleting: {e}"


def edit_file(path: str, old_text: str, new_text: str) -> str:
    """Replace text in a file."""
    try:
        p = Path(path)
        if not p.exists():
            return f"Error: File not found: {path}"

        content = p.read_text(encoding="utf-8")
        if old_text not in content:
            return f"Error: Text not found in file"

        new_content = content.replace(old_text, new_text, 1)
        p.write_text(new_content, encoding="utf-8")
        return f"Successfully edited {path}"
    except Exception as e:
        return f"Error editing file: {e}"


def list_directory(path: str = ".", max_depth: int = 2) -> str:
    """List directory structure."""
    result = []
    base_path = Path(path).resolve()

    def walk(current: Path, depth: int, prefix: str = ""):
        if depth > max_depth:
            return
        try:
            items = sorted(current.iterdir(), key=lambda x: (x.is_file(), x.name))
        except PermissionError:
            return

        for i, item in enumerate(items):
            if item.name.startswith("."):
                continue
            is_last = i == len(items) - 1
            connector = "└── " if is_last else "├── "
            result.append(f"{prefix}{connector}{item.name}")
            if item.is_dir():
                extension = "    " if is_last else "│   "
                walk(item, depth + 1, prefix + extension)

    result.append(str(base_path))
    walk(base_path, 0)
    return "\n".join(result)
