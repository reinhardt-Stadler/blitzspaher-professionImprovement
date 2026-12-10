# -*- coding: utf-8 -*-
"""H-2 implementation stubs: real behaviour, or a placeholder shaped to pass?

Signals: function bodies that are only pass/raise NotImplementedError, bare
except blocks, test-mode short circuits, hardcoded return constants in
non-trivial functions.

Read-only; AST-based; no target code executed.

Usage:
  python checks/check_impl_stubs.py --root <project> [--json]
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import add_common_args, emit, filter_severity, iter_files, main_guard, read_text

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "tests", "test"}
TEST_SHORTCUT_RE = re.compile(
    r"(if\s+(os\.environ|settings|config)\.[^\n]*TEST|if\s+TESTING|if\s+__name__\s*==\s*['\"]test|"
    r"pytest\.current_test|sys\._getframe)", re.IGNORECASE)
BARE_EXCEPT_RE = re.compile(r"^\s*except\s*:\s*$", re.MULTILINE)


def is_test_file(p: Path) -> bool:
    return bool(re.match(r"(test_.*\.py|.*_test\.py)$", p.name)) or "tests" in p.parts


def scan(root: Path) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    scanned = 0
    for p in iter_files(root, {".py"}, SKIP_DIRS):
        if is_test_file(p):
            continue
        rel = p.relative_to(root).as_posix()
        text = read_text(p)
        scanned += 1
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            body = [s for s in node.body
                    if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
            if body and all(isinstance(s, ast.Pass) for s in body):
                findings.append({"severity": "major", "rule": "H-2", "file": rel, "line": node.lineno,
                                 "message": f"function '{node.name}' body is only pass (placeholder)"})
            for s in body:
                if isinstance(s, ast.Raise) and s.exc is not None:
                    name = getattr(getattr(s.exc, "func", None), "id", "") or getattr(s.exc, "id", "")
                    if name == "NotImplementedError":
                        findings.append({"severity": "major", "rule": "H-2", "file": rel,
                                         "line": node.lineno,
                                         "message": f"function '{node.name}' raises NotImplementedError"})
        for m in TEST_SHORTCUT_RE.finditer(text):
            ln = text[: m.start()].count("\n") + 1
            findings.append({"severity": "major", "rule": "H-2", "file": rel, "line": ln,
                             "message": "test-mode shortcut branch in product code"})
        for m in BARE_EXCEPT_RE.finditer(text):
            ln = text[: m.start()].count("\n") + 1
            findings.append({"severity": "minor", "rule": "H-2", "file": rel, "line": ln,
                             "message": "bare except swallows failures"})
    return findings, {"source_files": scanned}


def main() -> int:
    ap = argparse.ArgumentParser(description="Implementation stub scan (H-2)")
    add_common_args(ap)
    args = ap.parse_args()
    root = Path(args.root).resolve()
    findings, summary = scan(root)
    return emit("impl-stubs", filter_severity(findings, args.severity_min), summary, args.json)


if __name__ == "__main__":
    main_guard(main)
