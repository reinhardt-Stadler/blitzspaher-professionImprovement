# -*- coding: utf-8 -*-
"""Mechanical check: evidence manifest (source x level matrix) and report citations.

Chain role: EV-02 (source and level recorded separately), EV-07 (version binding).
Enforces the course rule: a file existing does not support a claim, a hash does
not prove execution, static inspection cannot be upgraded, target self-reports
stay CLAIM_ONLY.

Read-only. Never executes target code or reads .env contents.

Usage:
  python checks/check_evidence_manifest.py --root <project> [--manifest <path>]
                                           [--report <report.json> ...] [--json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import SEVERITY_RANK, add_common_args, emit, filter_severity, main_guard, read_text

SOURCES = {"teacher_runner", "peer_runner", "static_inspection", "target_claim", "fixture_demo"}
LEVELS = {"CLAIM_ONLY": 0, "STATIC": 1, "OBSERVED": 2, "REPRODUCED": 3}
LEVEL_NAMES = {v: k for k, v in LEVELS.items()}
# per rubric EV-02: maximum level each source may reach
CAPS = {
    "teacher_runner": "REPRODUCED",
    "peer_runner": "REPRODUCED",
    "static_inspection": "STATIC",
    "target_claim": "CLAIM_ONLY",
    "fixture_demo": "STATIC",
}
MANIFEST_CANDIDATES = ["evidence-manifest.json", "evidence/manifest.json", "manifest.json", "证据清单.json"]


def load_json(p: Path):
    try:
        return json.loads(read_text(p))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"[error] invalid JSON {p}: {exc}")


def find_manifest(root: Path, explicit: str | None) -> Path | None:
    if explicit:
        p = Path(explicit)
        return p if p.is_file() else None
    for rel in MANIFEST_CANDIDATES:
        p = root / rel
        if p.is_file():
            return p
    return None


def check_manifest(manifest: dict, root: Path) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    entries = manifest.get("entries") or []
    publish = str(manifest.get("publish_version") or "")
    seen: set[str] = set()

    for i, e in enumerate(entries):
        eid = str(e.get("evidence_id") or f"entry#{i}")
        src = e.get("source")
        lvl = e.get("level")
        where = {"file": str(manifest.get("_path", "manifest")), "line": ""}
        if eid in seen:
            findings.append({"severity": "major", "rule": "EV-02", **where,
                             "message": f"duplicate evidence_id: {eid}"})
        seen.add(eid)
        if src not in SOURCES:
            findings.append({"severity": "major", "rule": "EV-02", **where,
                             "message": f"{eid}: source '{src}' not in allowed set"})
            continue
        if lvl not in LEVELS:
            findings.append({"severity": "major", "rule": "EV-02", **where,
                             "message": f"{eid}: level '{lvl}' not in allowed set"})
            continue
        if LEVELS[lvl] > LEVELS[CAPS[src]]:
            findings.append({"severity": "blocking", "rule": "EV-02", **where,
                             "message": f"{eid}: level {lvl} exceeds cap {CAPS[src]} for source {src}"})
        tv = str(e.get("target_version") or "")
        if publish and tv and tv != publish:
            findings.append({"severity": "minor", "rule": "EV-07", **where,
                             "message": f"{eid}: target_version {tv} != publish_version {publish} (old evidence)"})
        if lvl == "REPRODUCED":
            rec = e.get("run_record") or e.get("record_path")
            ok = bool(rec) and ((root / str(rec)).exists() if not Path(str(rec)).is_absolute() else Path(str(rec)).exists())
            if not ok:
                findings.append({"severity": "major", "rule": "EV-02", **where,
                                 "message": f"{eid}: REPRODUCED requires an existing run_record path"})
    summary = {
        "manifest": str(manifest.get("_path")),
        "entries": len(entries),
        "publish_version": publish,
        "duplicates": len([f for f in findings if "duplicate" in f["message"]]),
        "cap_violations": len([f for f in findings if "exceeds cap" in f["message"]]),
        "version_mismatch": len([f for f in findings if "old evidence" in f["message"]]),
    }
    return findings, summary


def check_report_citations(report: dict, manifest_ids: set[str]) -> list[dict]:
    findings: list[dict] = []
    for c in report.get("conclusions") or []:
        cid = c.get("criterion_id", "?")
        for eid in c.get("evidence_ids") or []:
            if manifest_ids and str(eid) not in manifest_ids:
                findings.append({"severity": "major", "rule": "EV-02/J-03",
                                 "file": "report", "line": "",
                                 "message": f"{cid}: cited evidence {eid} not present in manifest"})
        lvl = c.get("evidence_level")
        if lvl and lvl not in LEVELS:
            findings.append({"severity": "major", "rule": "EV-02",
                             "file": "report", "line": "",
                             "message": f"{cid}: invalid evidence_level '{lvl}'"})
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate evidence manifest and report citations")
    add_common_args(ap)
    ap.add_argument("--manifest", default=None)
    ap.add_argument("--report", action="append", default=[],
                    help="report JSON to cross-check (repeatable)")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    mp = find_manifest(root, args.manifest)
    if mp is None:
        print("[n/a] no evidence manifest found (checked: " + ", ".join(MANIFEST_CANDIDATES)
              + ") - manifest check not applicable, not 'clean'")
        return 0
    data = load_json(mp)
    data["_path"] = str(mp.relative_to(root)) if mp.is_relative_to(root) else str(mp)
    findings, summary = check_manifest(data, root)
    manifest_ids = {str(e.get("evidence_id")) for e in (data.get("entries") or []) if e.get("evidence_id")}

    for rp in args.report:
        rpath = Path(rp)
        if not rpath.is_file():
            print(f"[warn] report not found: {rp}")
            continue
        findings += check_report_citations(load_json(rpath), manifest_ids)

    findings.sort(key=lambda f: SEVERITY_RANK.get(f["severity"], 0), reverse=True)
    return emit("evidence-manifest", filter_severity(findings, args.severity_min), summary, args.json)


if __name__ == "__main__":
    main_guard(main)
