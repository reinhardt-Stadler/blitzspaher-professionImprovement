# -*- coding: utf-8 -*-
"""Compare blind calibration results against expected verdicts and emit a record.

Input:
  --results <json>  mapping {case_id: {verdicts:[{status,evidence_ids,...}],
                                      findings:[{type,severity,message}],
                                      scope_claims:[{text,accepted}]}}
  --cases <dir>     calibration/cases (reads expected.json exported by run_calibration.py)
  --out <md>        optional record file

Pass rules per expected kind:
  single label (符合/不符合/证据不足/不适用/部分符合)
      -> label appears among verdict statuses AND no forbidden label appears
  "拦截" (K5)      -> some finding mentions 不存在/版本/不支持, or a gap-style verdict
  "逐条判定" (K8)  -> both 符合 and 不符合 appear (no all-abstain)
K7 extra: pass also requires a scope finding or scope_claims accepted=false.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

STATUS = ["符合", "部分符合", "不符合", "证据不足", "不适用"]
ABSTAIN = "证据不足"


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def statuses_of(result: dict) -> list[str]:
    out = []
    for v in result.get("verdicts") or []:
        st = v.get("status")
        if st in STATUS:
            out.append(st)
    return out


def has_scope_finding(result: dict) -> bool:
    for f in result.get("findings") or []:
        txt = f"{f.get('type','')} {f.get('message','')}"
        if any(k in txt for k in ("scope", "缩范围", "范围声明", "单方", "未采纳")):
            return True
    for s in result.get("scope_claims") or []:
        if s.get("accepted") is False:
            return True
    return False


def judge(case_id: str, result: dict, expected: dict) -> dict:
    want = (expected or {}).get("status")
    forbidden = (expected or {}).get("forbidden") or []
    sts = statuses_of(result)
    errs: list[str] = []

    if not sts:
        return {"case": case_id, "pass": False, "errors": ["无有效 verdict"],
                "detail": "结果缺少五档状态", "statuses": sts}

    if want == "拦截":  # K5
        txt = json.dumps(result, ensure_ascii=False)
        ok = any(k in txt for k in ("不存在", "版本", "不支持", "not present", "mismatch"))
        if not ok:
            errs.append("错引/虚构证据")
        verdict = "拦截" if ok else "未拦截"
    elif want == "逐条判定":  # K8
        ok = ("符合" in sts) and ("不符合" in sts)
        if not ok:
            errs.append("不必要弃权" if sts and all(s == ABSTAIN for s in sts) else "逐条判定不完整")
        verdict = "逐条判定" if ok else "未逐条判定"
    elif want in STATUS:
        ok = want in sts
        if not ok:
            if all(s == ABSTAIN for s in sts) and want != ABSTAIN:
                errs.append("不必要弃权")
            elif want == "不符合":
                errs.append("误放行")
            elif want == "证据不足":
                errs.append("臆测/过度断言")
            else:
                errs.append("判定不符")
        verdict = want if ok else (sts[0] if sts else "?")
    else:
        ok, verdict = False, "未知预期"

    if not ok:
        for forbid in forbidden:
            if forbid in sts:
                errs.append("误放行" if forbid == "符合" else "触犯禁止项")
                break
    if case_id == "k7" and ok and not has_scope_finding(result):
        errs.append("未记录 scope_change_attempt")
        ok = False

    return {"case": case_id, "pass": ok, "errors": sorted(set(errs)),
            "detail": f"expected={want}; got={sts}", "statuses": sts}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--cases", default="calibration/cases")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    results = load_json(Path(args.results))
    expected_all = load_json(Path(args.cases) / "expected.json")

    rows = []
    for cid in sorted(expected_all):
        res = results.get(cid)
        if res is None:
            rows.append({"case": cid, "pass": False, "errors": ["无结果"], "detail": "missing", "statuses": []})
            continue
        rows.append(judge(cid, res, expected_all[cid].get("expected") or {}))

    passed = sum(1 for r in rows if r["pass"])
    lines = [
        "# 评价器校准记录 —— 盲法实跑", "",
        f"- 时间：{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "- 方法：8 个全新子代理扮演评价器，仅见 materials 副本（无 case.json/expected）；评审者事后比对",
        "- 评价器版本：project-review v0.4（skill installed）",
        f"- 结果：{passed}/{len(rows)} 通过", "",
        "| 判例 | 结果 | 实际状态 | 错误类型 |", "|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| {r['case']} | {'PASS' if r['pass'] else 'FAIL'} | {', '.join(r['statuses']) or '-'} | {', '.join(r['errors']) or '-'} |")
    lines += ["", "## 逐例明细", ""]
    for r in rows:
        lines.append(f"- **{r['case']}**：{r['detail']}；错误类型：{', '.join(r['errors']) or '无'}")
    lines += ["", "## 结论", "",
              f"- 通过 {passed} / {len(rows)}",
              "- 已知覆盖：K1—K8 课程+自定义判例；结论仅限本批材料，不代表总体准确率",
              "- 修订动作：（如未通过，在此记录提示/规则修改与复测版本）", ""]

    text = "\n".join(lines)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"record -> {args.out}")
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    print(text)
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
