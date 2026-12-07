# -*- coding: utf-8 -*-
"""Mechanical check: test files vs recorded test evidence (EV-04/EV-08).

Chain role: EV-04 (unrun must be marked), EV-08 (results traceable),
C2 (delivery dirs: evidence/ holds run facts).

Finds: test files with no recorded run output anywhere, empty delivery
shells (dirs holding only placeholders), and test suites that never mention
the thing they claim to test (coverage-claim candidates).

Read-only; never executes tests.

Usage:
  python checks/check_test_evidence.py --root <project> [--json]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import add_common_args, emit, filter_severity, iter_files, main_guard, read_text

TEST_GLOBS = ("test_*.py", "*_test.py", "*.test.js", "*.test.ts", "*.spec.js", "*.spec.ts", "conftest.py")
RUN_RECORD_HINTS = re.compile(
    r"(passed|failed|FAILED|PASSED|Ran \d+ test|OK\b|pytest|unittest|junit|coverage report|"
    r"exit\s*code|exit_code|skipped|assertions? passed)",
)
DELIVERY_DIRS = ["evidence", "eval", "review", "release", "brief", "design"]
PLACEHOLDER_MAX_BYTES = 400


def find_tests(root: Path) -> list[Path]:
    found = []
    for p in root.rglob("*"):
        if p.is_dir() or not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if any(part in {".git", "node_modules", ".venv", "venv", "__pycache__"} for part in p.parts):
            continue
        name = p.name
        if name in TEST_GLOBS or re.match(r"(test_.*\.py|.*_test\.py|.*\.(test|spec)\.(js|ts|tsx))$", name):
            found.append(p)
    return found


def count_tests(files: list[Path]) -> tuple[int, int]:
    py_cases = js_cases = 0
    for f in files:
        text = read_text(f, limit_chars=200_000)
        py_cases += len(re.findall(r"^\s*def test_", text, re.MULTILINE))
        js_cases += len(re.findall(r"\b(it|test)\s*\(", text))
    return py_cases, js_cases


STRONG_RUN_HINTS = re.compile(
    r"(Ran \d+ test|exit\s*code|exit_code|FAILED|failed|OK\b|junit|coverage report|assertions? passed|skipped)",
)


def looks_like_run_record(p: Path) -> dict | None:
    """Classify a candidate file as a weak/strong test-run record, or None."""
    suffix = p.suffix.lower()
    if suffix in {".md", ".py", ".yml", ".yaml", ".toml"}:
        return None
    if p.stat().st_size > 20 * 1024 * 1024:
        return None
    text = read_text(p, limit_chars=4000)
    if not text:
        return None
    name = p.name.lower()
    name_hit = any(k in name for k in ("result", "report", "run", "log", "pytest", "junit", "测试", "run-"))
    if not (name_hit or RUN_RECORD_HINTS.search(text)):
        return None
    strong = bool(STRONG_RUN_HINTS.search(text)) or any(
        k in name for k in ("junit", "pytest", "result", "report"))
    return {"strong": strong}


def main() -> int:
    ap = argparse.ArgumentParser(description="Check test files vs recorded run evidence")
    add_common_args(ap)
    args = ap.parse_args()

    root = Path(args.root).resolve()
    tests = find_tests(root)
    py_cases, js_cases = count_tests(tests)

    run_records: list[dict] = []
    for dname in ("evidence", "eval", "test-results", "reports", "artifacts"):
        d = root / dname
        if not d.is_dir():
            continue
        for p in iter_files(d):
            info = looks_like_run_record(p)
            if info:
                run_records.append({"path": p.relative_to(root).as_posix(), **info})

    findings = []

    # tests exist but no run record anywhere
    if tests and not run_records:
        findings.append({
            "severity": "major", "rule": "EV-04",
            "message": (f"{len(tests)} test file(s), {py_cases} python / {js_cases} js test case(s) present, "
                        "but no recorded run output found (tests exist != tests passed)"),
            "file": tests[0].relative_to(root).as_posix(), "line": "",
        })

    # run record exists but only states a summary conclusion
    if run_records and not any(r["strong"] for r in run_records):
        findings.append({
            "severity": "minor", "rule": "EV-03/EV-04",
            "message": ("test-run evidence is summary-only (no command, environment, exit code or output digest): "
                        + ", ".join(r["path"] for r in run_records[:3])),
            "file": run_records[0]["path"], "line": "",
        })

    # delivery shells
    shells = []
    for dname in DELIVERY_DIRS:
        d = root / dname
        if not d.is_dir():
            continue
        files = [p for p in iter_files(d)]
        non_placeholder = [p for p in files
                           if p.name.lower() not in {"readme.md", ".gitkeep", "readme"}
                           or p.stat().st_size > PLACEHOLDER_MAX_BYTES]
        if not non_placeholder:
            shells.append(dname)
            findings.append({
                "severity": "minor", "rule": "C2/EV-04",
                "message": f"delivery dir '{dname}/' holds only placeholders; no run facts or review records",
                "file": dname, "line": "",
            })

    # test suite naming vs source: tests whose names never appear in any test
    # (candidate "claimed but unverified" modules) — informational
    src_dirs = [root / "backend" / "app", root / "app", root / "src"]
    src_modules = []
    for sd in src_dirs:
        if sd.is_dir():
            for p in iter_files(sd, {".py"}):
                rel = p.relative_to(sd).as_posix()
                if "__init__" in rel or p.name.startswith("test"):
                    continue
                src_modules.append((rel, p))
            break
    test_text = "\n".join(read_text(t, limit_chars=300_000) for t in tests)
    untested = []
    for rel, p in src_modules:
        mod = rel.replace("/", ".").removesuffix(".py")
        name = p.stem
        if name in ("main", "config", "db", "__init__"):
            continue
        if mod not in test_text and name not in test_text:
            untested.append(rel)

    summary = {
        "test_files": len(tests), "python_test_cases": py_cases, "js_test_cases": js_cases,
        "run_records_found": len(run_records),
        "run_record_paths": [r["path"] for r in run_records][:10],
        "weak_run_records": len([r for r in run_records if not r["strong"]]),
        "placeholder_shells": len(shells),
        "untested_modules": len(untested),
    }
    return emit("test-evidence", filter_severity(findings, args.severity_min), summary, args.json)


if __name__ == "__main__":
    main_guard(main)
