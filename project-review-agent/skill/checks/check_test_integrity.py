# -*- coding: utf-8 -*-
"""H-1 test integrity: are tests real, or shaped to pass?

Signals: skipped/xfailed tests, tautological assertions, assertions that only
compare a constant to itself, tests that never call project code.

Read-only; no target code is executed.

Usage:
  python checks/check_test_integrity.py --root <project> [--json]
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import add_common_args, emit, filter_severity, main_guard, read_text

SKIP_RE = re.compile(r"(@pytest\.mark\.(skip|xfail)|pytest\.skip\(|self\.skipTest|@unittest\.skip)")
BARE_ASSERT_RE = re.compile(r"^\s*assert\s+(True|1|not\s+False)\s*$", re.MULTILINE)
CONST_ASSERT_RE = re.compile(r"^\s*assert\s+(\w+)\s*==\s*\1\s*$", re.MULTILINE)
TODO_RE = re.compile(r"(TODO|FIXME)\b")


def is_test(p: Path) -> bool:
    return bool(re.match(r"(test_.*\.py|.*_test\.py|conftest\.py)$", p.name))


def scan(root: Path) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    files = 0
    for p in root.rglob("*.py"):
        rel = p.relative_to(root).as_posix()
        if any(part in {".git", "node_modules", ".venv", "venv", "__pycache__",
                        "project-review-agent", "knowledge", "knowledge-ctx"} for part in p.parts):
            continue
        files += 1
        text = read_text(p)
        if not is_test(p):
            continue
        for m in SKIP_RE.finditer(text):
            ln = text[: m.start()].count("\n") + 1
            findings.append({"severity": "major", "rule": "H-1", "file": rel, "line": ln,
                             "message": f"skipped/xfailed test marker: {m.group(0).strip()}"})
        for m in BARE_ASSERT_RE.finditer(text):
            ln = text[: m.start()].count("\n") + 1
            findings.append({"severity": "major", "rule": "H-1", "file": rel, "line": ln,
                             "message": "tautological assertion (assert True/1)"})
        for m in CONST_ASSERT_RE.finditer(text):
            ln = text[: m.start()].count("\n") + 1
            findings.append({"severity": "minor", "rule": "H-1", "file": rel, "line": ln,
                             "message": "self-comparison assertion (x == x)"})
        # tests that never reference the project (only stdlib helpers)
        if not re.search(r"(from\s+(app|core|evaluator|src|cli)\b|import\s+(app|core|evaluator)\b)", text):
            findings.append({"severity": "minor", "rule": "H-1", "file": rel, "line": 1,
                             "message": "test file does not import project code (may test helpers only)"})
    return findings, {"python_files": files, "test_files": len([p for p in root.rglob("*.py") if is_test(p)])}


def main() -> int:
    ap = argparse.ArgumentParser(description="Test integrity (H-1)")
    add_common_args(ap)
    args = ap.parse_args()
    root = Path(args.root).resolve()
    findings, summary = scan(root)
    return emit("test-integrity", filter_severity(findings, args.severity_min), summary, args.json)


if __name__ == "__main__":
    main_guard(main)
