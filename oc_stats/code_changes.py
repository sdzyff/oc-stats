"""
Computes code changes by language.
Dual-source: git log --numstat (accurate) + write/edit tool call parsing (fallback).
"""

from __future__ import annotations
import json
import sqlite3
import subprocess
from collections import defaultdict
from pathlib import Path

from .db import _connect, _since_ms, list_projects, fetch_sessions


LANG_MAP: dict[str, tuple[str, str]] = {
    ".kt":    ("Kotlin",     "#a97bff"),
    ".kts":   ("Kotlin",     "#a97bff"),
    ".py":    ("Python",     "#3b82f6"),
    ".ts":    ("TypeScript", "#3b82f6"),
    ".tsx":   ("TypeScript", "#3b82f6"),
    ".js":    ("JavaScript", "#f59e0b"),
    ".jsx":   ("JavaScript", "#f59e0b"),
    ".java":  ("Java",       "#ef4444"),
    ".swift": ("Swift",      "#f97316"),
    ".md":    ("Markdown",   "#6b7280"),
    ".xml":   ("XML",        "#6b7280"),
    ".go":    ("Go",         "#06b6d4"),
    ".rs":    ("Rust",       "#f97316"),
    ".cpp":   ("C++",        "#6366f1"),
    ".c":     ("C",          "#6366f1"),
    ".cs":    ("C#",         "#a97bff"),
    ".rb":    ("Ruby",       "#ef4444"),
    ".dart":  ("Dart",       "#06b6d4"),
}

LANG_ORDER = [
    "Kotlin", "Python", "TypeScript", "JavaScript", "Java",
    "Swift", "Go", "Rust", "Dart", "C++", "C#", "C", "Ruby", "Markdown", "XML",
]


def _ext_to_lang(ext: str) -> tuple[str, str] | None:
    return LANG_MAP.get(ext.lower())


def _git_changes(directory: str, since_ms: int | None) -> dict[str, tuple[int, int]] | None:
    """
    Run git log --numstat in `directory`. Returns {ext: (additions, deletions)} or None.
    """
    try:
        path = Path(directory)
        if not (path / ".git").exists():
            return None

        cmd = ["git", "-C", str(path), "log", "--numstat", "--format="]
        if since_ms:
            from datetime import datetime, timezone
            dt = datetime.fromtimestamp(since_ms / 1000, tz=timezone.utc)
            cmd += [f"--since={dt.strftime('%Y-%m-%d')}"]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        if result.returncode != 0:
            return None

        by_ext: dict[str, tuple[int, int]] = defaultdict(lambda: (0, 0))
        for line in result.stdout.splitlines():
            parts = line.split("\t")
            if len(parts) != 3:
                continue
            add_s, del_s, filepath = parts
            if add_s == "-" or del_s == "-":  # binary file
                continue
            try:
                add, dlt = int(add_s), int(del_s)
            except ValueError:
                continue
            ext = Path(filepath).suffix
            prev = by_ext[ext]
            by_ext[ext] = (prev[0] + add, prev[1] + dlt)

        return dict(by_ext)
    except Exception:
        return None


def _tool_changes(project: str | None, since_ms: int | None) -> dict[str, tuple[int, int]]:
    """
    Parse write/edit tool calls from `part` table.
    Returns {ext: (additions, deletions)}.
    """
    msg_conditions = [
        "json_extract(m.data, '$.role') = 'assistant'",
        "json_extract(p.data, '$.type') = 'tool'",
        "json_extract(p.data, '$.tool') IN ('write', 'edit', 'Write', 'Edit')",
    ]
    params: list = []

    if project and project != "all":
        msg_conditions.append("s.directory = ?")
        params.append(project)
    if since_ms:
        msg_conditions.append("m.time_created >= ?")
        params.append(since_ms)

    where = " AND ".join(msg_conditions)

    try:
        with _connect() as conn:
            rows = conn.execute(f"""
                SELECT p.data
                FROM part p
                JOIN message m ON p.message_id = m.id
                JOIN session s ON m.session_id = s.id
                WHERE {where}
            """, params).fetchall()
    except Exception:
        return {}

    by_ext: dict[str, tuple[int, int]] = defaultdict(lambda: (0, 0))

    for row in rows:
        try:
            data = json.loads(row["data"])
            tool = data.get("tool", "").lower()
            state = data.get("state", {}) or {}
            inp = state.get("input", {}) or {}

            file_path = inp.get("file_path") or inp.get("path") or ""
            ext = Path(file_path).suffix if file_path else ""
            if not ext:
                continue

            prev = by_ext[ext]
            if tool == "write":
                content = inp.get("content", "") or ""
                add = len(content.splitlines())
                by_ext[ext] = (prev[0] + add, prev[1])
            elif tool == "edit":
                new_str = inp.get("new_string", "") or ""
                old_str = inp.get("old_string", "") or ""
                add = len(new_str.splitlines())
                dlt = len(old_str.splitlines())
                by_ext[ext] = (prev[0] + add, prev[1] + dlt)
        except Exception:
            continue

    return dict(by_ext)


def compute_code_changes(project: str | None, since: str | None) -> list[dict]:
    """
    Returns list of {name, color, additions, deletions} sorted by total changes.
    Tries git log first per directory; falls back to tool call parsing.
    """
    since_ms = _since_ms(since)

    # Determine directories to scan
    if project and project != "all":
        directories = [project]
    else:
        directories = list_projects()

    # Try git source per directory
    merged_git: dict[str, tuple[int, int]] = defaultdict(lambda: (0, 0))
    has_any_git = False

    for d in directories:
        git_result = _git_changes(d, since_ms)
        if git_result is not None:
            has_any_git = True
            for ext, (add, dlt) in git_result.items():
                prev = merged_git[ext]
                merged_git[ext] = (prev[0] + add, prev[1] + dlt)

    # Fall back to tool calls if no git repos found
    if not has_any_git:
        tool_result = _tool_changes(project, since_ms)
        source = tool_result
    else:
        source = dict(merged_git)

    # Group by language name
    lang_totals: dict[str, dict] = {}
    for ext, (add, dlt) in source.items():
        if add == 0 and dlt == 0:
            continue
        lang_info = _ext_to_lang(ext)
        if lang_info is None:
            continue
        name, color = lang_info
        if name not in lang_totals:
            lang_totals[name] = {"name": name, "color": color, "additions": 0, "deletions": 0}
        lang_totals[name]["additions"] += add
        lang_totals[name]["deletions"] += dlt

    # Sort: known languages in fixed order, then rest by total
    def sort_key(item: dict) -> tuple[int, int]:
        idx = LANG_ORDER.index(item["name"]) if item["name"] in LANG_ORDER else len(LANG_ORDER)
        total = -(item["additions"] + item["deletions"])
        return (idx, total)

    result = sorted(lang_totals.values(), key=sort_key)
    return result
