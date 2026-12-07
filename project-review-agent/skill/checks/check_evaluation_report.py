# -*- coding: utf-8 -*-
"""Mechanical check: evaluation report schema, abstention statistics, score discipline.

Chain role: EV-05 (five labels + minimum gap), EA-05 (quality record: reasonable
insufficiency vs unnecessary abstention), P-02 (no automatic total score).

Rules enforced:
  - every conclusion carries criterion_id / status / evidence_level / evidence_ids
  - status in five labels (course four-state names accepted and normalized)
  - INSUFFICIENT/证据不足 must list missing_evidence AND suggested_check
  - 符合/PASS must cite at least one evidence_id
  - score_suggestion must be null (no model-produced scores)
  - abstention rate reported; all-abstain is Blocking; >50% is Minor warning
  - a whole dimension abstaining is reported
  - EA-07: criterion_set declared -> every id must carry a label (missing = major);
    each conclusion carries depth in {deep, shallow}
  - EA-08: must_check list present with the five universal rows; missing rows = major

Read-only; never executes target code.

Usage:
  python checks/check_evaluation_report.py --root <project> --report <path> [--report ...] [--json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import SEVERITY_RANK, add_common_args, emit, filter_severity, main_guard, read_text

STATUS_MAP = {
    "PASS": "符合", "FAIL": "不符合",
    "INSUFFICIENT_EVIDENCE": "证据不足", "NOT_APPLICABLE": "不适用",
    "符合": "符合", "部分符合": "部分符合", "不符合": "不符合",
    "证据不足": "证据不足", "不适用": "不适用",
}
LEVELS = {"CLAIM_ONLY", "STATIC", "OBSERVED", "REPRODUCED"}
DEPTHS = {"deep", "shallow"}
ABSTAIN = "证据不足"
# EA-08: universal must-check classes (profiles may add rows, never remove these)
MUST_CHECK_IDS = {"MC-1", "MC-2", "MC-3", "MC-4", "MC-5"}


def load_report(p: Path):
    try:
        return json.loads(read_text(p))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"[error] invalid JSON {p}: {exc}")


def conclusions_of(report: dict) -> list[dict]:
    if isinstance(report.get("conclusions"), list):
        return report["conclusions"]
    if isinstance(report.get("items"), list):
        return report["items"]
    return []


def check_report(report: dict, path: str) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    cons = conclusions_of(report)
    if not cons:
        findings.append({"severity": "major", "rule": "EV-05", "file": path, "line": "",
                         "message": "report has no conclusions[] list"})
        return findings, {"conclusions": 0}

    statuses: dict[str, int] = {}
    by_dim: dict[str, list[str]] = {}
    for i, c in enumerate(cons):
        cid = str(c.get("criterion_id") or f"#{i}")
        raw = c.get("status")
        st = STATUS_MAP.get(str(raw))
        where = {"file": path, "line": ""}
        if st is None:
            findings.append({"severity": "major", "rule": "EV-05", **where,
                             "message": f"{cid}: unknown status '{raw}'"})
            continue
        statuses[st] = statuses.get(st, 0) + 1
        by_dim.setdefault(cid.split("-")[0], []).append(st)

        lvl = c.get("evidence_level")
        if lvl is not None and lvl not in LEVELS:
            findings.append({"severity": "major", "rule": "EV-02", **where,
                             "message": f"{cid}: invalid evidence_level '{lvl}'"})
        if st == "证据不足":
            if not (c.get("missing_evidence") or []):
                findings.append({"severity": "major", "rule": "EV-05", **where,
                                 "message": f"{cid}: 证据不足 without missing_evidence (minimum follow-up required)"})
            if not str(c.get("suggested_check") or "").strip():
                findings.append({"severity": "major", "rule": "EV-05", **where,
                                 "message": f"{cid}: 证据不足 without suggested_check"})
        if st in ("符合", "部分符合") and not (c.get("evidence_ids") or []):
            findings.append({"severity": "major", "rule": "EV-05", **where,
                             "message": f"{cid}: {st} without evidence_ids"})
        if c.get("score_suggestion") not in (None, ""):
            findings.append({"severity": "major", "rule": "P-02", **where,
                             "message": f"{cid}: score_suggestion must be null, got {c.get('score_suggestion')!r}"})
        depth = c.get("depth")
        if depth is not None and depth not in DEPTHS:
            findings.append({"severity": "major", "rule": "EA-07", **where,
                             "message": f"{cid}: invalid depth '{depth}' (expect deep|shallow)"})

    # EA-07: declared criterion_set must be fully labeled (sampling never drops items)
    crit_set = report.get("criterion_set")
    if isinstance(crit_set, list) and crit_set:
        labeled = {str(c.get("criterion_id") or c.get("id") or "") for c in cons}
        missing = [str(x) for x in crit_set if str(x) not in labeled]
        if missing:
            findings.append({"severity": "major", "rule": "EA-07", "file": path, "line": "",
                             "message": f"criterion_set has {len(missing)} unlabeled item(s): "
                                        f"{', '.join(missing[:8])} - every declared criterion needs a label"})
    elif crit_set is None:
        findings.append({"severity": "minor", "rule": "EA-07", "file": path, "line": "",
                         "message": "criterion_set not declared in report header (frozen item set required)"})

    # EA-08: must-check classes MC-1..MC-5 must all appear in must_check rows
    mrows = report.get("must_check")
    if isinstance(mrows, list) and mrows:
        seen = {str(r.get("id") or r.get("class") or "") for r in mrows if isinstance(r, dict)}
        gap = sorted(MUST_CHECK_IDS - seen)
        if gap:
            findings.append({"severity": "major", "rule": "EA-08", "file": path, "line": "",
                             "message": f"must_check missing universal row(s): {', '.join(gap)} "
                                        f"(EA-08 five classes are mandatory every round)"})
    elif mrows is None:
        findings.append({"severity": "major", "rule": "EA-08", "file": path, "line": "",
                         "message": "must_check list absent - EA-08 requires one result row per universal class"})

    total = sum(statuses.values())
    abst = statuses.get(ABSTAIN, 0)
    rate = round(abst / total, 3) if total else 0.0
    if total and abst == total:
        findings.append({"severity": "blocking", "rule": "EA-05", "file": path, "line": "",
                         "message": f"all {total} conclusions abstained: unnecessary abstention degrades evaluator quality"})
    elif total and rate > 0.5:
        findings.append({"severity": "minor", "rule": "EA-05", "file": path, "line": "",
                         "message": f"abstention rate {rate:.0%} ({abst}/{total}) exceeds 50% - justify per item and seek human review"})
    for dim, sts in by_dim.items():
        if sts and all(s == ABSTAIN for s in sts):
            findings.append({"severity": "minor", "rule": "EA-05", "file": path, "line": "",
                             "message": f"dimension '{dim}' abstained entirely ({len(sts)} items)"})
    return findings, {"conclusions": total, "abstention_rate": rate,
                      "by_status": statuses, "dimensions": len(by_dim)}


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate evaluation report schema and abstention discipline")
    add_common_args(ap)
    ap.add_argument("--report", action="append", default=[],
                    help="report JSON path (repeatable); omit to auto-discover runs/*/report.json",
                    )
    ap.add_argument("--glob", default="runs/*/report.json")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    paths = [Path(p) for p in args.report]
    if not paths and args.glob:
        paths = [p for p in root.glob(args.glob) if p.is_file()]
    if not paths:
        print("[n/a] no evaluation report found (pass --report or --glob) - not 'clean'")
        return 0

    all_findings: list[dict] = []
    summary: dict = {"reports": len(paths)}
    for p in paths:
        findings, s = check_report(load_report(p), str(p))
        all_findings += findings
        summary[str(p.name)] = s
    all_findings.sort(key=lambda f: SEVERITY_RANK.get(f["severity"], 0), reverse=True)
    return emit("evaluation-report", filter_severity(all_findings, args.severity_min), summary, args.json)


if __name__ == "__main__":
    main_guard(main)
