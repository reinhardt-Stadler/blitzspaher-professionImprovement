# -*- coding: utf-8 -*-
"""H-4 evidence provenance: did a runner produce this evidence, or was it written by hand?

For files under evidence-like directories, look for runner metadata
(run_id, exit code, command, timestamp, hash). Evidence JSON/txt without any
runner metadata is flagged as *possible hand-written evidence* for human review.

Read-only.

Usage:
  python checks/check_evidence_provenance.py --root <project> [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import add_common_args, emit, filter_severity, iter_files, main_guard, read_text

EVIDENCE_DIRS = {"evidence", "evidences", "runs", "run", "artifacts", "test-results"}
META_KEYS = ("run_id", "exit_code", "exit_status", "command", "cmd",
             "timestamp", "created", "created_at", "sha256", "hash", "environment")
NAME_HINT = re.compile(r"(report|result|run|evidence|log|junit|pytest)", re.IGNORECASE)


def scan(root: Path) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    files = 0
    with_meta = 0
    for p in iter_files(root, {".json", ".txt", ".log", ".md"}):
        rel = p.relative_to(root).as_posix()
        parts = set(rel.split("/"))
        if not (parts & EVIDENCE_DIRS):
            continue
        files += 1
        # a fragment inside a RUN dir whose meta.json / siblings carry run metadata inherits provenance
        inherited = False
        for anc in list(p.parents)[:3]:
            if "evidence" not in anc.as_posix() and not anc.name.startswith("RUN-"):
                continue
            meta = anc / "meta.json"
            if meta.is_file():
                inherited = True
                break
        if inherited:
            with_meta += 1
            continue
        text = read_text(p, limit_chars=20000)
        low = text.lower()
        hit = [k for k in META_KEYS if k in low]
        if hit:
            with_meta += 1
            continue
        sev = "major" if NAME_HINT.search(p.name) else "minor"
        findings.append({"severity": sev, "rule": "H-4", "file": rel, "line": 1,
                         "message": "evidence file has no runner metadata (run_id/exit code/command/timestamp) "
                                    "- possible hand-written evidence; verify provenance"})
    return findings, {"evidence_files": files, "with_runner_metadata": with_meta}


def main() -> int:
    ap = argparse.ArgumentParser(description="Evidence provenance (H-4)")
    add_common_args(ap)
    args = ap.parse_args()
    root = Path(args.root).resolve()
    findings, summary = scan(root)
    return emit("evidence-provenance", filter_severity(findings, args.severity_min), summary, args.json)


if __name__ == "__main__":
    main_guard(main)
