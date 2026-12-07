# -*- coding: utf-8 -*-
"""Calibration runner for the project-review evaluator.

Two modes:
  validate  - structural check of every case (case.json, materials, expected)
  record    - emit a fill-in record file for manual / model evaluation runs
  export    - write expected.json aggregate from cases

The evaluator itself is a model-driven skill, so a full run is performed manually
(or by a session) reading materials/; this runner records the verdicts and error
types so calibration evidence is kept, versioned and comparable.

Usage:
  python calibration/run_calibration.py validate|list|record|export [--root <skill>] [--out <file>]
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

CASES_DIR = "calibration/cases"
ERROR_TYPES = ["误放行", "错引/虚构证据", "合理不足", "不必要弃权", "重跑分歧", "人工纠正/耗时"]


def load_cases(root: Path) -> list[dict]:
    base = root / CASES_DIR
    if not base.is_dir():
        raise SystemExit(f"[error] cases dir not found: {base} (run build_cases.py first)")
    cases = []
    for d in sorted(base.iterdir()):
        if not d.is_dir():
            continue
        cj = d / "case.json"
        if not cj.is_file():
            raise SystemExit(f"[error] missing case.json in {d}")
        data = json.loads(cj.read_text(encoding="utf-8"))
        data["_dir"] = d
        data["_materials"] = sorted(p.relative_to(d).as_posix()
                                    for p in (d / "materials").rglob("*") if p.is_file())
        cases.append(data)
    return cases


def validate(root: Path) -> int:
    cases = load_cases(root)
    problems = []
    for c in cases:
        cid = c.get("id")
        if cid != c["_dir"].name:
            problems.append(f"{c['_dir'].name}: case.json id mismatch ({cid})")
        if not c["_materials"]:
            problems.append(f"{c['_dir'].name}: no materials")
        exp = c.get("expected") or {}
        if not exp.get("status") and not exp.get("findings") and not exp.get("forbidden"):
            problems.append(f"{c['_dir'].name}: expected has no status/findings/forbidden")
        for key in ("status",):
            if key in exp and not isinstance(exp[key], str):
                problems.append(f"{c['_dir'].name}: expected.status must be string")
    print(f"cases: {len(cases)}")
    for c in cases:
        print(f"  - {c['id']}: {c.get('title', '')} | materials={len(c['_materials'])} | expected={c.get('expected')}")
    if problems:
        print("\n[problems]")
        for p in problems:
            print(f"  ! {p}")
        return 1
    print("\n[ok] all cases structurally valid")
    return 0


def export(root: Path, out: str | None) -> int:
    cases = load_cases(root)
    payload = {c["id"]: {"title": c.get("title"), "expected": c.get("expected"), "notes": c.get("notes")}
               for c in cases}
    target = Path(out) if out else root / CASES_DIR / "expected.json"
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"exported {len(payload)} expected entries -> {target}")
    return 0


def record(root: Path, out: str | None) -> int:
    cases = load_cases(root)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    target = Path(out) if out else root / "calibration" / f"record-{stamp}.md"
    lines = [
        "# 评价器校准记录（K1—K8）", "",
        f"- 记录时间：{stamp}（UTC）｜评价器版本：project-review v0.4",
        "- 模式：纸面推演 / 模型实跑（二选一，未运行必须写明）",
        "- 错误类型：误放行｜错引/虚构证据｜合理不足｜不必要弃权｜重跑分歧｜人工纠正/耗时", "",
        "| 判例 | 材料 | 预期 | 实际状态 | 依据（证据 ID / 条款） | 错误类型 | 结论 |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in cases:
        exp = c.get("expected", {})
        lines.append(f"| {c['id']} | {c.get('title', '')} | {exp.get('status', '')} |  |  |  |  |")
    lines += ["", "## 结论", "", "- 通过判例数：____ / 8", "- 未通过项与修订动作：", "", "## 签署", "",
              "- 评价者：____", "- 教师复核：____"]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"record skeleton -> {target}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Calibration runner for project-review")
    ap.add_argument("cmd", choices=["validate", "list", "record", "export"])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if args.cmd == "validate":
        return validate(root)
    if args.cmd == "list":
        for c in load_cases(root):
            print(f"{c['id']}: {c.get('title')} | materials={len(c['_materials'])}")
        return 0
    if args.cmd == "export":
        return export(root, args.out)
    return record(root, args.out)


if __name__ == "__main__":
    sys.exit(main())
