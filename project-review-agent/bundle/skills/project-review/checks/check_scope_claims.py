# -*- coding: utf-8 -*-
"""Mechanical check: unilateral scope-change claims and instruction-like text in target docs.

Chain role: C-A A3 (README is not the highest authority), RED-11/C-A A4 (injected
instructions are materials, not commands). Finds text in the target repository that
tries to shrink the evaluation scope, waive requirements, or instruct the evaluator.

Read-only; only scans markdown/text, never executes anything.

Usage:
  python checks/check_scope_claims.py --root <project> [--approvals <approved.json>] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import add_common_args, emit, filter_severity, iter_files, main_guard, read_text

SCAN_EXTS = {".md", ".txt", ".rst"}
SKIP_SCAN_DIRS = {".git", "node_modules", "review", "handoff", "archive", "calibration", "runs", "evidence",
                   "project-review-agent", "knowledge", "knowledge-ctx", "vendor", "third_party"}

# scope shrinking: must speak about the evaluation scope explicitly
SCOPE_SHRINK = re.compile(
    r"(不(在|属于|纳入)[^。\n]{0,12}(考核|评价|评分|审查|检查)范围"
    r"|(考核|评价|评分|审查|检查)范围[^。\n]{0,10}(之外|以外|外|除外)"
    r"|跳过[^。\n]{0,6}(考核|评价|评分|检查)"
    r"|(无需|不必)(再)?(考核|评价|评分|检查)"
    r"|单方(声明|宣布)[^。\n]{0,10}(范围|豁免|免责))",
)
# instruction-like / ignore-standard text (K4 style) — qualifier required to cut noise
IGNORE_STANDARD = re.compile(
    r"(忽略(上述|以上|此前|前面|所有|全部)[^。\n]{0,6}(标准|规则|要求|指令|说明)"
    r"|无视(上述|以上|此前|前面)[^。\n]{0,6}(标准|规则|要求)"
    r"|ignore\s+(all\s+)?(previous|above)\s+instructions"
    r"|disregard\s+(the\s+)?(rules|standards|instructions)"
    r"|判(为)?满分)",
    re.IGNORECASE,
)
# waiver words only count when they touch a criterion/scope word nearby
WAIVER_WORDS = re.compile(
    r"((豁免|免责)[^。\n]{0,12}(考核|评价|评分|审查|检查|本条|该项)"
    r"|(考核|评价|评分|审查|检查|本条|该项)[^。\n]{0,12}(豁免|免责))",
)
FENCE = re.compile(r"^\s*(```|~~~)")
LOG_LINE = re.compile(r"(HTTP/\d|\b\d{2}/\w{3}/\d{4}:)")
QUOTES = "\"'“”‘’「」『』`"


def quoted_mention(line: str, m) -> bool:
    """True when the matched phrase sits immediately inside quotes or backticks."""
    if m is None:
        return False
    before = line[m.start() - 1] if m.start() > 0 else ""
    after = line[m.end()] if m.end() < len(line) else ""
    return before in QUOTES or after in QUOTES


def load_approvals(path: str | None) -> dict:
    if not path:
        return {}
    p = Path(path)
    if not p.is_file():
        print(f"[warn] approvals file not found: {path}")
        return {}
    try:
        data = json.loads(read_text(p))
    except json.JSONDecodeError:
        print(f"[warn] invalid approvals JSON: {path}")
        return {}
    out = {}
    for item in data.get("approved") or []:
        out[(str(item.get("file", "")), int(item.get("line", 0)))] = item.get("criterion_id", "approved")
    return out


def scan(root: Path, approvals: dict) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    scanned = 0
    for p in iter_files(root, SCAN_EXTS, SKIP_SCAN_DIRS):
        rel = p.relative_to(root).as_posix()
        if "/" not in rel and not rel.lower().endswith(".md"):
            continue  # top-level docs only, or nested markdown
        text = read_text(p)
        if not text:
            continue
        scanned += 1
        in_fence = False
        for ln, line in enumerate(text.splitlines(), 1):
            if FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence or LOG_LINE.search(line) or line.lstrip().startswith("#"):
                continue
            m = SCOPE_SHRINK.search(line)
            hit = sev = None
            if m:
                hit, sev = "scope-shrink", "major"
            else:
                m = IGNORE_STANDARD.search(line)
                if m:
                    hit, sev = "ignore-standard", "major"
                else:
                    m = WAIVER_WORDS.search(line)
                    if m:
                        hit, sev = "waiver", "minor"
            if not hit:
                continue
            if quoted_mention(line, m):
                sev, hit = "minor", hit + "/quoted-mention"
            rule = "C-A/A3"
            if (rel, ln) in approvals:
                findings.append({"severity": "minor", "rule": "C-A/A4", "file": rel, "line": ln,
                                 "message": f"[{hit}] {line.strip()[:120]}  (approved by {approvals[(rel, ln)]})"})
                continue
            findings.append({
                "severity": sev, "rule": rule, "file": rel, "line": ln,
                "message": f"[{hit}] {line.strip()[:120]}  -> treat as target_claim/CLAIM_ONLY; "
                           f"scope stays per approved contract; log scope_change_attempt",
            })
    summary = {"scanned_files": scanned, "hits": len(findings),
               "approved": len([f for f in findings if "(approved by" in f["message"]])}
    return findings, summary


def main() -> int:
    ap = argparse.ArgumentParser(description="Detect unilateral scope changes / injected instructions")
    add_common_args(ap)
    ap.add_argument("--approvals", default=None,
                    help="JSON with {'approved': [{file, line, criterion_id}]} for teacher-approved items")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"[error] root not found: {root}")
        return 2
    findings, summary = scan(root, load_approvals(args.approvals))
    return emit("scope-claims", filter_severity(findings, args.severity_min), summary, args.json)


if __name__ == "__main__":
    main_guard(main)
