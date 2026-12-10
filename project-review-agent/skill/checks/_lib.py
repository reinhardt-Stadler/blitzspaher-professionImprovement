# -*- coding: utf-8 -*-
"""Shared helpers for project-review mechanical checks.

All checks are read-only: they never execute target code, never write into
the target repository, and never read .env / key files' contents.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

TEXT_EXTS = {
    ".md", ".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".json", ".yml",
    ".yaml", ".toml", ".cfg", ".ini", ".txt", ".sql", ".sh", ".ps1", ".html",
}
SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build",
    ".next", ".cache", "coverage", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    # evaluator's own copy and vendored knowledge corpora are not target code
    "project-review-agent", "knowledge", "knowledge-ctx", "vendor", "third_party",
}


def iter_files(root: Path, exts: set[str] | None = None, skip_dirs: set[str] | None = None):
    exts = exts or TEXT_EXTS
    skip = skip_dirs or SKIP_DIRS
    for p in sorted(root.rglob("*")):
        if p.is_dir():
            continue
        if any(part in skip for part in p.relative_to(root).parts):
            continue
        if exts and p.suffix.lower() not in exts:
            continue
        yield p


def read_text(path: Path, limit_chars: int | None = None) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    if text.startswith("\ufeff"):
        text = text[1:]
    if limit_chars is not None:
        return text[:limit_chars]
    return text


def norm_route(path: str) -> str:
    """Normalize a route path for structural comparison.

    - `{param}` / `<int:id>` / `:id` style params become `{}`
    - trailing slash removed; empty becomes '/'
    """
    p = path.strip().strip('"').strip("'")
    p = re.sub(r"\{[^}]*\}", "{}", p)
    p = re.sub(r"<[^>]*>", "{}", p)
    p = re.sub(r":[A-Za-z_][A-Za-z0-9_]*", "{}", p)
    p = re.sub(r"\{[^}]*\}?", "{}", p)
    if not p.startswith("/"):
        p = "/" + p
    if len(p) > 1 and p.endswith("/"):
        p = p.rstrip("/")
    return p


def git_ls_files(root: Path) -> list[str] | None:
    """Return tracked file paths (posix form) or None when git is unavailable."""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files"],
            capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return [line.strip() for line in out.stdout.splitlines() if line.strip()]


def emit(title: str, findings: list[dict], summary: dict, as_json: bool, max_rows: int | None = None) -> int:
    """Print findings; return exit code 0 (clean) or 1 (findings present)."""
    if as_json:
        print(json.dumps({"check": title, "summary": summary, "findings": findings},
                         ensure_ascii=False, indent=2))
    else:
        print(f"== {title} ==")
        for k, v in summary.items():
            print(f"[summary] {k}: {v}")
        shown = findings if max_rows is None else findings[:max_rows]
        if not findings:
            print("[ok] no findings")
        for f in shown:
            loc = f"{f.get('file', '')}:{f.get('line', '')}".strip(":")
            print(f"[{f['severity']}] {f['rule']} {loc}")
            print(f"    {f['message']}")
        if max_rows is not None and len(findings) > max_rows:
            print(f"[truncated] {len(findings) - max_rows} more finding(s); use --json for the full list")
    return 1 if findings else 0


def add_common_args(parser):
    parser.add_argument("--root", default=".", help="target project root")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--severity-min", default="minor",
                        choices=["minor", "major", "blocking"],
                        help="minimum severity to report")
    return parser


SEVERITY_RANK = {"minor": 0, "major": 1, "blocking": 2}


def filter_severity(findings: list[dict], minimum: str) -> list[dict]:
    rank = SEVERITY_RANK[minimum]
    return [f for f in findings if SEVERITY_RANK.get(f["severity"], 0) >= rank]


def main_guard(fn):
    try:
        sys.exit(fn())
    except KeyboardInterrupt:
        sys.exit(130)
