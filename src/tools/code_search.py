"""Code search tools."""

import os
import re
from pathlib import Path
from fnmatch import fnmatch


def grep_search(pattern: str, path: str = ".", file_pattern: str = "*") -> str:
    """Search for pattern in files."""
    results = []
    regex = re.compile(pattern, re.IGNORECASE)
    base_path = Path(path).resolve()

    for root, dirs, files in os.walk(base_path):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for filename in files:
            if not fnmatch(filename, file_pattern):
                continue
            filepath = Path(root) / filename
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    for line_num, line in enumerate(f, 1):
                        if regex.search(line):
                            rel_path = filepath.relative_to(base_path)
                            results.append(f"{rel_path}:{line_num}: {line.rstrip()}")
            except Exception:
                continue

    if not results:
        return f"No matches found for pattern: {pattern}"
    return "\n".join(results[:50])  # Limit results


def glob_search(pattern: str, path: str = ".") -> str:
    """Find files matching glob pattern."""
    results = []
    base_path = Path(path).resolve()

    for root, dirs, files in os.walk(base_path):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for filename in files:
            if fnmatch(filename, pattern):
                filepath = Path(root) / filename
                rel_path = filepath.relative_to(base_path)
                results.append(str(rel_path))

    if not results:
        return f"No files found matching: {pattern}"
    return "\n".join(sorted(results)[:50])
