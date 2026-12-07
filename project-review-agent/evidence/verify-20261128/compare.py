# -*- coding: utf-8 -*-
"""Compare two isolated verification runs of the same target.

Reads run-a/report.json and run-b/report.json, then reports:
  - criterion_set equality (EA-07 frozen set)
  - per-item label agreement / divergence
  - must_check (MC-1..MC-5) row agreement (EA-08)
  - derived reference score via checks/score_report.py (both runs)

Read-only. Usage: python compare.py
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKS = HERE.parent.parent / "project-review-skill" / "checks"

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def labels(rep):
    return {c["criterion_id"]: (c.get("status"), c.get("depth")) for c in rep.get("conclusions", [])}

def musts(rep):
    return {r.get("id"): r.get("result") for r in rep.get("must_check", []) if isinstance(r, dict)}

def main():
    a = load(HERE / "run-a" / "report.json")
    b = load(HERE / "run-b" / "report.json")

    print("== EA-07 criterion_set ==")
    sa, sb = set(a.get("criterion_set", [])), set(b.get("criterion_set", []))
    print(f"run-a: {len(sa)} items | run-b: {len(sb)} items | identical: {sa == sb}")
    if sa != sb:
        print(f"  only-a: {sorted(sa - sb)} | only-b: {sorted(sb - sa)}")

    print("\n== labels per criterion ==")
    la, lb = labels(a), labels(b)
    agree = diverge = 0
    for cid in sorted(sa | sb):
        va, vb = la.get(cid), lb.get(cid)
        if va is None or vb is None:
            print(f"  {cid}: MISSING in {'b' if va else 'a'}")
            diverge += 1
            continue
        tag = "AGREE" if va[0] == vb[0] else "DIVERGE"
        if va[0] == vb[0]:
            agree += 1
        else:
            diverge += 1
        print(f"  {cid}: a={va[0]}({va[1]}) | b={vb[0]}({vb[1]}) -> {tag}")
    n = agree + diverge
    print(f"  label agreement: {agree}/{n} ({(100*agree/n if n else 0):.0f}%)")

    print("\n== EA-08 must_check ==")
    ma, mb = musts(a), musts(b)
    for k in sorted(set(ma) | set(mb)):
        va, vb = ma.get(k), mb.get(k)
        print(f"  {k}: a={va} | b={vb} -> {'AGREE' if va == vb else 'DIVERGE'}")

    print("\n== derived reference score (checks/score_report.py) ==")
    for name in ("run-a", "report.json"), ("run-b", "report.json"):
        p = HERE / name[0] / name[1]
        out = subprocess.run([sys.executable, str(CHECKS / "score_report.py"),
                              "--report", str(p)], capture_output=True, text=True,
                             encoding="utf-8", errors="replace")
        for line in out.stdout.splitlines():
            if line.startswith("=="):
                print(f"  {name[0]}: {line}")

    print("\n== check_evaluation_report.py gate ==")
    for run in ("run-a", "run-b"):
        out = subprocess.run([sys.executable, str(CHECKS / "check_evaluation_report.py"),
                              "--root", str(HERE), "--report", str(HERE / run / "report.json")],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        tail = [l for l in out.stdout.splitlines() if l.startswith(("[ok]", "[summary] reports", "[minor]", "[major]", "[blocking]"))]
        print(f"  {run}: exit={out.returncode} | " + " ; ".join(tail[:4]))

if __name__ == "__main__":
    main()
