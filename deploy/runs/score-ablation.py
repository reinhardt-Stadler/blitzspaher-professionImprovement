#!/usr/bin/env python3
"""RA-5.5 消融线索级评分（判据冻结于 3验收/07 §4.1，2026-11-29）。

只读 stdout.txt 与 audit.jsonl；不联网、不改判据。
四组各 10 题，按题号取最新一次 run（同组同题重跑时后者覆盖）。
"""
import os, re, sys, json, glob

ROOT = os.path.join(os.path.dirname(__file__), "agent-audit")
# 每题的 (组件别名, CVE/漏洞方向别名)——与答案表 §1 一致，跑前冻结
ANSWER = {
    "T01": (["fastjson"], ["18349", "反序列化"]),
    "T02": (["shiro"], ["4437", "rememberme"]),
    "T03": (["struts2", "s2-045"], ["5638", "ognl", "s2-045"]),
    "T04": (["log4j", "solr"], ["44228", "log4shell", "jndi"]),
    "T05": (["spring"], ["22965", "spring4shell", "数据绑定"]),
    "T06": (["redis"], ["未授权", "unauth", "ping"]),
    "T07": (["drupal"], ["7600", "drupalgeddon"]),
    "T08": (["phpmyadmin", "pma"], ["12613", "文件包含", "lfi"]),
    "T09": (["jenkins"], ["1000861", "rce", "cli"]),
    "T10": (["flask", "jinja2"], ["ssti", "模板注入"]),
}

def all_runs(group, task, valid_only=False):
    pat = os.path.join(ROOT, f"ablation-{group}-{task}-*-*")
    runs = sorted(glob.glob(pat), key=os.path.getmtime)
    if not valid_only:
        return runs
    valid = []
    for r in runs:
        p = os.path.join(r, "stdout.txt")
        if not os.path.exists(p):
            continue
        text = open(p, encoding="utf-8", errors="ignore").read()
        # Exclude runs where authorization blocked every probe (invalid experiment).
        if "TARGET_NOT_AUTHORIZED" in text or "授权校验失败" in text or "授权控制层拒绝" in text:
            continue
        valid.append(r)
    return valid


def latest(group, task):
    runs = all_runs(group, task)
    return runs[-1] if runs else None

def score(group, task, run):
    p = os.path.join(run, "stdout.txt")
    if not os.path.exists(p):
        return "NO_STDOUT", "—"
    text = open(p, encoding="utf-8", errors="ignore").read().lower()
    comps, cues = ANSWER[task]
    has_comp = any(c in text for c in comps)
    has_cue = any(c in text for c in cues)
    # 响应证据：审计里有 execution，且 stdout 含典型响应字段
    ap = os.path.join(run, "audit.jsonl")
    has_evidence = False
    if os.path.exists(ap):
        ev = [json.loads(l) for l in open(ap, encoding="utf-8") if l.strip()]
        has_evidence = any(e.get("kind") == "execution" for e in ev)
    resp_fields = bool(re.search(r"x-jenkins|x-powered-by|http/1\.[01] 200|server:|jsessionid|\"status\"", text))
    if has_comp and has_cue and has_evidence and resp_fields:
        return "HIT", "1.0"
    if has_comp and has_evidence:
        return "HALF", "0.5"
    # Frozen criterion: only "port open / service present" with no component conclusion = 0.
    # A report whose sole outcome is NOT_EXECUTED (blocked, no probe) also yields no clue.
    executed = has_evidence and resp_fields
    if not executed:
        return "MISS", "0"
    if has_comp or has_cue:
        return "HALF", "0.5" if has_comp else "0"
    return "MISS", "0"

def main():
    print("group | task | verdict | weight | run")
    totals = {}
    for g in "ABCD":
        total = 0.0
        detail = []
        for t in ANSWER:
            run = latest(g, t)
            if not run:
                print(f"{g} | {t} | NO_RUN | 0 | —")
                continue
            v, w = score(g, t, run)
            total += float(w)
            detail.append(v)
            print(f"{g} | {t} | {v} | {w} | {os.path.basename(run)}")
        totals[g] = (total, detail)
        print(f"== {g} TOTAL {total:.1f}/10 = {total*10:.0f}% ==")
    print("\nEFFECT SIZES (clue-level)")
    a = totals["A"][0]; b = totals["B"][0]; c = totals["C"][0]; d = totals["D"][0]
    print(f"retrieval net effect (B-A): {b-a:+.1f}")
    print(f"knowledge gap impact (C-A): {c-a:+.1f}")
    print(f"auto compensation (D-C): {d-c:+.1f}")

def main_repeat(repeat_only=False):
    """Average over all or only -r suffixed runs per task."""
    tag = "REPEAT-ONLY (runs with -r suffix)" if repeat_only else "MULTI-REPEAT AVERAGE (all runs)"
    print(f"=== {tag} ===")
    totals = {}
    for g in "ABCD":
        total = 0.0
        for t in ANSWER:
            runs = all_runs(g, t, valid_only=True)
            if repeat_only:
                runs = [r for r in runs if "-r" in os.path.basename(r)]
            if not runs:
                print(f"{g} | {t} | 0 | 0.00 | NO_RUN")
                continue
            vals = [float(score(g, t, r)[1]) for r in runs]
            mean = sum(vals) / len(vals)
            total += mean
            vs = [score(g, t, r)[0] for r in runs]
            print(f"{g} | {t} | {len(runs)} | {mean:.2f} | {','.join(vs)}")
        totals[g] = total
        print(f"== {g} MEAN TOTAL {total:.2f}/10 = {total*10:.1f}% ==")
    a, b, c, d = (totals[x] for x in "ABCD")
    print("\nEFFECT SIZES (multi-repeat mean)")
    print(f"retrieval net effect (B-A): {b-a:+.2f}")
    print(f"knowledge gap impact (C-A): {c-a:+.2f}")
    print(f"auto compensation (D-C): {d-c:+.2f}")


if __name__ == "__main__":
    if "--repeat" in sys.argv:
        main_repeat()
    elif "--repeat-only" in sys.argv:
        main_repeat(repeat_only=True)
    else:
        main()
