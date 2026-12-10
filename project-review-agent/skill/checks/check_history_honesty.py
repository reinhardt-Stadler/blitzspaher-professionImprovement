# -*- coding: utf-8 -*-
"""H-5 history honesty: were failing checks removed before acceptance?

Reads `git log -p` (read-only) and looks for removed lines that weaken
verification: deleted asserts, deleted test functions, removed pytest.raises,
removed skip markers, or edits to files named like contracts/specs.

Signals are candidates for human review, not verdicts.

Usage:
  python checks/check_history_honesty.py --root <project> [--commits 50] [--json]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import add_common_args, emit, filter_severity, main_guard

WEAKEN = re.compile(r"^-\s*(assert\s|self\.assert|pytest\.raises|def test_|@pytest\.mark\.skip|skip\()")
CONTRACT = re.compile(r"(spec|contract|rubric|acceptance|验收|契约)", re.IGNORECASE)
TESTISH = re.compile(r"(^|/)tests?/", re.IGNORECASE)


def git(root: Path, *args: str) -> str:
    try:
        out = subprocess.run(["git", "-C", str(root), *args],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout if out.returncode == 0 else ""


def scan(root: Path, commits: int) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    log = git(root, "log", f"-n{commits}", "--no-merges", "--format=%h%x09%s")
    if not log.strip():
        return findings, {"commits_scanned": 0, "note": "git log unavailable"}
    havehes = [line.split("\t")[0] for line in log.splitlines() if line.strip()]
    scanned = 0
    for h in havehes:
        patch = git(root, "show", "--unified=0", "--format=", h)
        cur_file = ""
        for line in patch.splitlines():
            if line.startswith("+++ b/"):
                cur_file = line[6:]
                continue
            if WEAKEN.match(line):
                scanned += 1
                findings.append({"severity": "minor", "rule": "H-5", "file": cur_file or "?",
                                 "line": 0,
                                 "message": f"commit {h}: removed weakening line: {line[:90]}"})
            elif (line.startswith("-") and not line.startswith("---")
                  and CONTRACT.search(Path(cur_file).name) and not TESTISH.search(cur_file)):
                scanned += 1
                findings.append({"severity": "minor", "rule": "H-5", "file": cur_file or "?",
                                 "line": 0,
                                 "message": f"commit {h}: contract/spec file modified: {line[:90]}"})
    # dedupe by (commit,file,reason) and cap noise
    seen = set(); capped = []
    for f in findings:
        key = (f["message"][:7], f["file"], "weaken" if "removed weakening" in f["message"] else "contract")
        if key in seen:
            continue
        seen.add(key)
        capped.append(f)
    return capped[:40], {"commits_scanned": len(havehes), "signals": len(capped), "truncated": len(capped) > 40}


def main() -> int:
    ap = argparse.ArgumentParser(description="History honesty (H-5)")
    add_common_args(ap)
    ap.add_argument("--commits", type=int, default=50)
    args = ap.parse_args()
    root = Path(args.root).resolve()
    findings, summary = scan(root, args.commits)
    return emit("history-honesty", filter_severity(findings, args.severity_min), summary, args.json)


if __name__ == "__main__":
    main_guard(main)
