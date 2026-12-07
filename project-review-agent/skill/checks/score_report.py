# -*- coding: utf-8 -*-
"""Derived total score (visual reference, NOT a course grade).

Course rule (P-02/J-05): an evaluator must not produce an automatic course grade.
This script therefore computes a *derived, auditable reference score* from the
five labels, with a fixed mapping, equal/documented weights, and a Blocking gate.
It never replaces the teacher's score and never hides Blocking findings.

Mapping (fixed):
  符合=100, 部分符合=60, 不符合=0, 证据不足=0, 不适用=excluded
Total = sum(weight*points)/sum(weight) over applicable criteria (0..100).
Judgeable rate = weight of {符合,部分符合,不符合} / applicable weight.
Badges: Blocking>0 -> NOT READY (score shown, gate applies); judgeable<0.5 -> LOW EVIDENCE.

Usage:
  python checks/score_report.py --report <report.json> [--report ...] [--json]
                                [--html <out.html>] [--weights <weights.json>]
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import add_common_args, main_guard, read_text

POINTS = {"符合": 100.0, "部分符合": 60.0, "不符合": 0.0, "证据不足": 0.0}
JUDGEABLE = {"符合", "部分符合", "不符合"}
ALIAS = {
    "PASS": "符合", "FAIL": "不符合",
    "INSUFFICIENT_EVIDENCE": "证据不足", "NOT_APPLICABLE": "不适用",
}
DISCLAIMER = ("派生参照分：由五档标签按固定映射折算，仅供可视化比对；"
              "非课程成绩，不替代教师复评，Blocking 未清零时不得据此判断可交付。")


def load(path: str) -> dict:
    return json.loads(read_text(Path(path)))


def conclusions(report: dict) -> list[dict]:
    for key in ("conclusions", "verdicts", "items"):
        if isinstance(report.get(key), list):
            return report[key]
    return []


def findings(report: dict) -> list[dict]:
    return report.get("findings") or []


def score_report(report: dict, weights: dict, label: str) -> dict:
    rows = []
    applicable = earned = judgeable = 0.0
    excluded = 0
    for c in conclusions(report):
        cid = str(c.get("criterion_id") or c.get("id") or "?")
        raw = c.get("status")
        st = ALIAS.get(str(raw), str(raw))
        if st == "不适用":
            excluded += 1
            continue
        if st not in POINTS:
            continue
        w = float(weights.get(cid, weights.get("*", 1.0)))
        pts = POINTS[st]
        applicable += w
        earned += w * pts
        if st in JUDGEABLE:
            judgeable += w
        rows.append({"criterion_id": cid, "status": st, "weight": w, "points": pts})
    blocking = sum(1 for f in findings(report) if str(f.get("severity", "")).lower() == "blocking")
    score = round(earned / applicable, 1) if applicable else 0.0
    judge_rate = round(judgeable / applicable, 3) if applicable else 0.0
    badges = []
    if blocking:
        badges.append("NOT READY")
    if judge_rate < 0.5:
        badges.append("LOW EVIDENCE")
    if not badges:
        badges.append("参照通过" if score >= 60 else "未达标")
    return {"label": label, "score": score, "judgeable_rate": judge_rate,
            "blocking": blocking, "applicable": round(applicable, 1),
            "excluded_na": excluded, "badges": badges, "rows": rows,
            "disclaimer": DISCLAIMER}


def render_html(results: list[dict], out: Path) -> None:
    def bar(v: float) -> str:
        width = max(0.0, min(100.0, v))
        color = "#2e7d32" if v >= 80 else "#f9a825" if v >= 60 else "#c62828"
        return (f'<div style="background:#eee;border-radius:4px;height:14px;width:220px">'
                f'<div style="background:{color};height:14px;border-radius:4px;width:{width}%"></div></div>')

    parts = ["<html><meta charset='utf-8'><body style='font-family:Segoe UI,sans-serif;max-width:960px;margin:24px'>",
             "<h2>项目总分（可视化参照）</h2>",
             "<p style='color:#666;font-size:13px'>由五档标签按固定映射折算；非课程成绩；Blocking 未清零时不得据此判断可交付。</p>"]
    for r in results:
        badge_color = "#c62828" if "NOT READY" in r["badges"] else "#2e7d32"
        parts.append(f"<h3>{html.escape(r['label'])} <span style='color:{badge_color};font-size:13px'>"
                     f"[{' / '.join(r['badges'])}]</span></h3>")
        parts.append(f"<p><b>总分 {r['score']}</b> ｜ 可判定率 {r['judgeable_rate']:.0%} ｜ "
                     f"Blocking {r['blocking']} ｜ 不适用 {r['excluded_na']}</p>")
        parts.append("<table cellspacing='0' cellpadding='4' style='font-size:12px;border-collapse:collapse'>")
        for row in r["rows"]:
            parts.append(f"<tr><td style='padding-right:12px'>{html.escape(row['criterion_id'])}</td>"
                         f"<td style='padding-right:12px'>{html.escape(row['status'])}</td>"
                         f"<td>{bar(row['points'])}</td><td style='padding-left:8px'>{row['points']:.0f}</td></tr>")
        parts.append("</table>")
    if len(results) > 1:
        parts.append("<h3>横向比对</h3><table border='1' cellpadding='6' style='border-collapse:collapse;font-size:13px'>")
        parts.append("<tr><th>项目</th><th>总分</th><th>可判定率</th><th>Blocking</th><th>标记</th></tr>")
        for r in results:
            parts.append(f"<tr><td>{html.escape(r['label'])}</td><td>{r['score']}</td>"
                         f"<td>{r['judgeable_rate']:.0%}</td><td>{r['blocking']}</td>"
                         f"<td>{' / '.join(r['badges'])}</td></tr>")
        parts.append("</table>")
    parts.append(f"<p style='color:#999;font-size:12px'>{html.escape(DISCLAIMER)}</p></body></html>")
    out.write_text("\n".join(parts), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Derived total score (visual reference)")
    add_common_args(ap)
    ap.add_argument("--report", action="append", default=[])
    ap.add_argument("--label", action="append", default=[])
    ap.add_argument("--weights", default=None)
    ap.add_argument("--html", default=None)
    args = ap.parse_args()

    if not args.report:
        print("[error] --report required (one or more)")
        return 2
    weights = {}
    if args.weights and Path(args.weights).is_file():
        weights = load(args.weights)
    results = []
    for i, rp in enumerate(args.report):
        p = Path(rp)
        if not p.is_file():
            print(f"[error] report not found: {rp}")
            return 2
        label = args.label[i] if i < len(args.label) else p.stem
        results.append(score_report(load(rp), weights, label))

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"== {r['label']} == total={r['score']} judgeable={r['judgeable_rate']:.0%} "
                  f"blocking={r['blocking']} badges={' / '.join(r['badges'])}")
        if len(results) > 1:
            print("-- compare --")
            for r in results:
                print(f"{r['label']}: {r['score']} | {r['judgeable_rate']:.0%} | "
                      f"blocking {r['blocking']} | {' / '.join(r['badges'])}")
        print(DISCLAIMER)
    if args.html:
        render_html(results, Path(args.html))
        print(f"html -> {args.html}")
    return 0


if __name__ == "__main__":
    main_guard(main)
