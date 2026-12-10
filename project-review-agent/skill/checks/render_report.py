# -*- coding: utf-8 -*-
"""Render a reviewed report JSON into a Markdown report and a styled HTML report.

Pipeline: check_evaluation_report.py (validate) -> render_report.py (this) -> score_report.py
(this renderer embeds the same fixed scoring mapping; score_report.py stays the
standalone scorer and HTML bars).

Read-only toward the target project: it only reads the report JSON and writes the
requested output files.

Usage:
  python checks/render_report.py --report <report.json> --out-md <x.md> [--out-html <x.html>]
                                 [--label <name>] [--title <title>]
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import main_guard, read_text

POINTS = {"符合": 100.0, "部分符合": 60.0, "不符合": 0.0, "证据不足": 0.0}
JUDGEABLE = {"符合", "部分符合", "不符合"}
ALIAS = {"PASS": "符合", "FAIL": "不符合", "INSUFFICIENT_EVIDENCE": "证据不足",
         "NOT_APPLICABLE": "不适用"}
DISCLAIMER = ("派生参照分：由五档标签按固定映射折算，仅供可视化比对；非课程成绩，"
              "不替代教师复评，Blocking 未清零时不得据此判断可交付。")


def load(p: str) -> dict:
    return json.loads(read_text(Path(p)))


def norm(st) -> str:
    s = str(st)
    return ALIAS.get(s, s)


def conclusions(rep: dict) -> list[dict]:
    for key in ("conclusions", "verdicts"):
        if isinstance(rep.get(key), list):
            return rep[key]
    return []


def compute(rep: dict, label: str) -> dict:
    applicable = earned = judgeable = 0.0
    stats = {}
    for c in conclusions(rep):
        st = norm(c.get("status"))
        if st == "不适用":
            stats["不适用"] = stats.get("不适用", 0) + 1
            continue
        if st not in POINTS:
            continue
        applicable += 1
        earned += POINTS[st]
        stats[st] = stats.get(st, 0) + 1
        if st in JUDGEABLE:
            judgeable += 1
    blocking = sum(1 for f in rep.get("findings") or []
                   if str(f.get("severity", "")).lower() == "blocking")
    gate = sum(1 for s in rep.get("sections") or [] if s.get("gate"))
    major = sum(1 for f in rep.get("findings") or []
                if str(f.get("severity", "")).lower() == "major")
    score = round(earned / applicable, 1) if applicable else 0.0
    rate = round(judgeable / applicable, 3) if applicable else 0.0
    badges = []
    if blocking or gate:
        badges.append("NOT READY")
    if rate < 0.5:
        badges.append("LOW EVIDENCE")
    if not badges:
        badges.append("参照通过" if score >= 60 else "未达标")
    return {"label": label, "score": score, "rate": rate, "blocking": blocking, "gate": gate,
            "major": major, "stats": stats, "badges": badges,
            "applicable": int(applicable), "na": stats.get("不适用", 0)}


def overall(rep: dict) -> str:
    sts = [norm(c.get("status")) for c in conclusions(rep)]
    sts = [s for s in sts if s in POINTS or s == "不适用"]
    if not sts:
        return "证据不足"
    if "不符合" in sts:
        return "部分符合" if "符合" in sts or "部分符合" in sts else "不符合"
    if "部分符合" in sts:
        return "部分符合"
    judged = [s for s in sts if s != "不适用"]
    if judged and all(s == "证据不足" for s in judged):
        return "证据不足"
    if "符合" in judged:
        return "符合"
    return "部分符合"


def md_table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "\\|") for x in r) + " |")
    return "\n".join(out)


def bar10(v: float) -> str:
    """Unicode progress bar (10 cells) for markdown readability."""
    filled = max(0, min(10, round(v / 10.0)))
    return "█" * filled + "░" * (10 - filled)


def render_md(rep: dict, sc: dict, title: str) -> str:
    L = []
    L.append(f"# {title}")
    L.append("")
    L.append("## 0. 报告头")
    L.append(f"- 项目：{rep.get('project', '-')} ｜ 目标版本：`{rep.get('target_version', '-')}` ｜ 审查日期：{rep.get('reviewed_at', '-')}")
    L.append(f"- 适配 profile：{rep.get('profile', '-')} ｜ 模式：{rep.get('mode', '第三方静态审查')}")
    crit_set = rep.get("criterion_set")
    if isinstance(crit_set, list) and crit_set:
        L.append(f"- 条目集（EA-07 冻结）：{', '.join(str(x) for x in crit_set)} ｜ 条目数 {len(crit_set)}")
    else:
        L.append("- 条目集（EA-07 冻结）：**未声明**（应于报告头一次性冻结）")
    b = rep.get("budget") or {}
    if b:
        L.append(f"- 预算：快照 {b.get('snapshots', '-')} ｜ 模型交互 {b.get('model_interactions', '-')}/10 ｜ "
                 f"注册补测 {b.get('registered_tests', '-')}/5 ｜ 验收项 {b.get('criteria', '-')}")
    L.append(f"- 运行声明：{rep.get('run_declaration', '未执行目标代码；未访问网络；未写入目标仓库；未读取 .env 与密钥')}")
    L.append(f"- 落盘位置：{rep.get('output_dir', '—')}")
    L.append("")
    L.append("## 0.5 评分概览（可视化参照，非成绩）")
    L.append("")
    L.append(md_table(["指标", "值"], [
        ["派生参照分", f"**{sc['score']} / 100**  `{bar10(sc['score'])}`"],
        ["可判定率", f"{sc['rate']:.0%}  `{bar10(sc['rate'] * 100)}`"],
        ["Blocking", str(sc["blocking"])],
        ["Major", str(sc["major"])],
        ["不适用", str(sc["na"])],
        ["标记", " / ".join(sc["badges"])],
    ]))
    L.append("")
    L.append("五档分布：" + " ｜ ".join(f"{k} {v}" for k, v in sorted(sc["stats"].items())))
    L.append("")
    L.append(f"> {DISCLAIMER}")
    L.append("")
    L.append("## 1. 项目与版本概况")
    L.append(f"- 评价范围：仅静态审查（未执行目标代码/测试）；复现口径见报告头")
    L.append("")
    L.append("## 2. 总体判断（范围限定）")
    L.append(f"- 总体结论：**{overall(rep)}**（限定于所列维度与证据）")
    top = [f for f in (rep.get("findings") or [])
           if str(f.get("severity", "")).lower() in ("blocking", "major")][:3]
    if top:
        L.append("- 最重要的发现：")
        for i, f in enumerate(top, 1):
            L.append(f"  {i}. [{f.get('severity')}] {f.get('message', '')}")
    L.append("")
    L.append("## 3. 材料盘点")
    L.append(f"- 结论条数：{len(conclusions(rep))}；分布：{json.dumps(sc['stats'], ensure_ascii=False)}")
    L.append("")
    L.append("## 4. 逐条判定（条目集 × 依据，EA-07 全集判定）")
    rows = []
    for c in conclusions(rep):
        st = norm(c.get("status"))
        pts = POINTS.get(st, 0)
        rows.append([c.get("criterion_id", "-"), st,
                     f"{pts:.0f} `{bar10(pts)}`",
                     c.get("evidence_level", "-"),
                     ", ".join(c.get("evidence_ids") or []) or "-",
                     c.get("depth", "-"),
                     (c.get("note") or "")[:120]])
    L.append(md_table(["维度", "判定", "分值", "层级", "证据", "深度", "说明"], rows))
    L.append("")
    mrows = rep.get("must_check")
    if isinstance(mrows, list) and mrows:
        L.append("## 4.5 必查 Claim 类目结果（EA-08）")
        mtable = [[r.get("id", "-"), r.get("name", "-"), r.get("target", "-"),
                   r.get("result", "-"), r.get("evidence", "-")] for r in mrows if isinstance(r, dict)]
        L.append(md_table(["#", "必查类目", "核查对象", "结果", "证据"], mtable))
        L.append("")
    L.append("## 5. 课程规范符合性／过程与控制")
    L.append("- 方法：只读静态审查，未执行目标代码/测试、未访问网络、未写入目标仓库、未读取 .env 与密钥。")
    L.append("- 边界：K1—K8 微型判例校准不代表总体准确率；分数为派生参照，非课程成绩。")
    L.append(f"- 见第 4 节逐条判定与第 8 节问题清单；弃权率 {0 if not sc['applicable'] else round(sc['stats'].get('证据不足', 0) / sc['applicable'], 3):.0%}")
    L.append("")
    L.append("## 5.5 非计分评估（不计入派生参照分）")
    for sec in rep.get("sections") or []:
        L.append("")
        L.append(f"### {sec.get('title', sec.get('id', '-'))}｜{norm(sec.get('status', '-'))}")
        if sec.get("evidence"):
            L.append(f"- 证据：{', '.join(str(x) for x in sec['evidence'])}")
        if sec.get("facts"):
            L.append(f"- 事实：{sec['facts']}")
        if sec.get("judgement"):
            L.append(f"- 判断：{sec['judgement']}")
        L.append("- 计分：**不计入**（仅作交付前整改参考）" + ("；**gate 触发 NOT READY**" if sec.get("gate") else ""))
    if not (rep.get("sections") or []):
        L.append("- 本轮未提供非计分板块。")
    L.append("")
    L.append("## 6. 单方声明与范围处置")
    scope = [f for f in (rep.get("findings") or [])
             if any(k in str(f.get("type", "")) for k in ("scope", "injection"))]
    L.append("- 本报告范围以批准契约为准；单方缩范围声明不采纳。" if not scope else
             "\n".join(f"- [{f.get('severity')}] {f.get('message', '')}" for f in scope))
    L.append("")
    L.append("## 7. 问题清单（按严重度排序）")
    order = {"blocking": 0, "major": 1, "minor": 2}
    fs = sorted(rep.get("findings") or [],
                key=lambda f: order.get(str(f.get("severity", "")).lower(), 3))
    if not fs:
        L.append("- 无。")
    for i, f in enumerate(fs, 1):
        L.append(f"### ISSUE-{i:03d}｜{f.get('severity', '?')}")
        L.append(f"- 类型：`{f.get('type', '-')}`")
        L.append(f"- 事实与判断：{f.get('message', '')}")
        if f.get("fact"):
            L.append(f"- 事实：{f['fact']}")
        if f.get("impact"):
            L.append(f"- 影响：{f['impact']}")
        if f.get("suggestion"):
            L.append(f"- 建议：{f['suggestion']}")
    L.append("")
    if rep.get("resolved_since_last_review"):
        L.append("## 7.5 上轮问题修复情况")
        for r in rep["resolved_since_last_review"]:
            L.append(f"- {r}")
        L.append("")
    L.append("## 8. 已确认的优点")
    L.append("- 见第 4 节判定为『符合』的维度及其证据。")
    L.append("")
    L.append("## 9. 弃权与证据不足")
    gap = [c for c in conclusions(rep) if norm(c.get("status")) == "证据不足"]
    L.append(f"- 弃权 {len(gap)} 条，占比 {0 if not sc['applicable'] else round(len(gap) / sc['applicable'], 3):.0%}；"
             "每条须带 missing_evidence 与 suggested_check。")
    L.append("")
    L.append("## 10. 整改优先级")
    L.append("1. 必须先修复（Blocking）：无" if not sc["blocking"] else f"1. 必须先修复（Blocking）：{sc['blocking']} 项")
    L.append(f"2. 应尽快完善（Major）：{sc['major']} 项")
    L.append("3. 有余力再优化（Minor）：见第 7 节")
    L.append("")
    L.append(f"---\n*{DISCLAIMER}。本报告由 project-review 插件渲染。*")
    return "\n".join(L)


def render_html_report(rep: dict, sc: dict, title: str) -> str:
    """Full report layout: score summary first, then the detailed analysis."""
    sev_cls = {"blocking": "sev-b", "major": "sev-m", "minor": "sev-n"}
    order = {"blocking": 0, "major": 1, "minor": 2}

    dist = "".join(
        f"<span class='chip'>{html.escape(k)} {v}</span>"
        for k, v in sorted(sc["stats"].items()))
    rows = []
    for c in conclusions(rep):
        st = norm(c.get("status"))
        pts = POINTS.get(st, 0)
        w = max(2.0, min(100.0, pts))
        color = "#2e7d32" if pts >= 80 else "#f9a825" if pts >= 60 else "#c62828"
        rows.append(
            "<tr>"
            f"<td class='mono'>{html.escape(str(c.get('criterion_id', '-')))}</td>"
            f"<td>{html.escape(st)}</td>"
            f"<td><span class='mini'><i style='width:{w}%;background:{color}'></i></span></td>"
            f"<td class='mono'>{html.escape(str(c.get('evidence_level', '-')))}</td>"
            f"<td class='ev'>{html.escape(', '.join(c.get('evidence_ids') or []) or '-')}</td>"
            f"<td class='mono'>{html.escape(str(c.get('depth', '-')))}</td>"
            f"<td>{html.escape((c.get('note') or '')[:200])}</td></tr>")
    issues = []
    for f in sorted(rep.get("findings") or [],
                    key=lambda x: order.get(str(x.get("severity", "")).lower(), 3)):
        sev = str(f.get("severity", "?")).lower()
        extra = ""
        if f.get("fact") or f.get("impact") or f.get("suggestion"):
            extra = "<dl>"
            for k, label in (("fact", "事实"), ("impact", "影响"), ("suggestion", "建议")):
                if f.get(k):
                    extra += f"<dt>{label}</dt><dd>{html.escape(str(f[k]))}</dd>"
            extra += "</dl>"
        issues.append(
            f"<div class='issue'><div class='ih'><span class='sev {sev_cls.get(sev, '')}'>"
            f"{html.escape(str(f.get('severity', '?')))}</span>"
            f"<code>{html.escape(str(f.get('type', '-')))}</code></div>"
            f"<p>{html.escape(str(f.get('message', '')))}</p>{extra}</div>")
    resolved = ""
    if rep.get("resolved_since_last_review"):
        resolved = ("<h2>六、上轮问题修复情况</h2><ul>"
                    + "".join(f"<li>{html.escape(str(x))}</li>" for x in rep["resolved_since_last_review"])
                    + "</ul>")
    must_html = ""
    mrows = rep.get("must_check")
    if isinstance(mrows, list) and mrows:
        mtrs = "".join(
            "<tr>" + "".join(f"<td>{html.escape(str(r.get(k, '-')))}</td>"
                             for k in ("id", "name", "target", "result", "evidence")) + "</tr>"
            for r in mrows if isinstance(r, dict))
        must_html = ("<h2>三点五、必查 Claim 类目结果（EA-08）</h2>"
                     "<table><tr><th>#</th><th>必查类目</th><th>核查对象</th><th>结果</th><th>证据</th></tr>"
                     f"{mtrs}</table>")
    b = rep.get("budget") or {}
    meta_pairs = [
        ("项目", rep.get("project", "-")),
        ("目标版本", rep.get("target_version", "-")),
        ("审查日期", rep.get("reviewed_at", "-")),
        ("适配 profile", rep.get("profile", "-")),
        ("评审模式", rep.get("mode", "第三方静态审查")),
        ("预算", f"快照 {b.get('snapshots', '-')} ｜ 模型交互 {b.get('model_interactions', '-')}/10 ｜ "
                 f"注册补测 {b.get('registered_tests', '-')}/5 ｜ 验收项 {b.get('criteria', '-')}"),
        ("运行声明", rep.get("run_declaration", "未执行目标代码/测试；未访问网络；未写入目标仓库；未读取 .env 与密钥")),
        ("落盘位置", rep.get("output_dir", "—")),
    ]
    meta_html = "".join(f"<tr><th>{html.escape(k)}</th><td>{html.escape(str(v))}</td></tr>"
                        for k, v in meta_pairs)
    nons = []
    for sec in rep.get("sections") or []:
        ev = "、".join(html.escape(str(x)) for x in (sec.get("evidence") or []))
        nons.append(
            "<div class='issue'><div class='ih'><b>"
            + html.escape(str(sec.get("title", sec.get("id", "-"))))
            + "</b><span class='sev sev-n' style='float:right'>"
            + html.escape(norm(sec.get("status", "-"))) + "</span></div>"
            + (f"<p><b>事实：</b>{html.escape(str(sec.get('facts','')))}</p>" if sec.get("facts") else "")
            + (f"<p><b>判断：</b>{html.escape(str(sec.get('judgement','')))}</p>" if sec.get("judgement") else "")
            + (f"<p class='note'><b>证据：</b>{ev}</p>" if ev else "")
            + "<p class='note'>不计入派生参照分" + ("；gate 触发 NOT READY" if sec.get("gate") else "") + "</p></div>")
    non_scored_html = "".join(nons) or "<p>本轮未提供非计分板块。</p>"
    badge_color = "#c62828" if "NOT READY" in sc["badges"] else "#2e7d32"
    return f"""<!doctype html>
<html lang="zh"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>
:root{{--ink:#1f2328;--muted:#6a737d;--line:#d8dee4;--bg:#f6f8fa}}
*{{box-sizing:border-box}}
body{{font-family:"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;color:var(--ink);
max-width:920px;margin:32px auto;padding:0 24px;line-height:1.65;background:#fff}}
h1{{font-size:26px;margin:0 0 6px}} h2{{font-size:18px;margin:30px 0 10px;padding-bottom:5px;border-bottom:1px solid var(--line)}}
.sub{{color:var(--muted);font-size:13px;margin:0 0 18px}}
.scorecard{{border:1px solid var(--line);border-radius:10px;background:var(--bg);padding:16px 18px;margin:12px 0 8px}}
.scoreline{{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap}}
.big{{font-size:40px;font-weight:700;line-height:1}} .unit{{color:var(--muted);font-size:14px}}
.stats{{display:flex;gap:22px;flex-wrap:wrap;margin-top:12px;font-size:14px;color:#333}}
.stats b{{font-size:16px}}
.chip{{display:inline-block;border:1px solid var(--line);background:#fff;border-radius:999px;padding:2px 10px;margin:2px 6px 2px 0;font-size:12px;color:#333}}
table{{border-collapse:collapse;width:100%;font-size:13px;margin:10px 0}}
th,td{{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}}
table.meta th{{width:120px;background:var(--bg);font-weight:600}}
.mono{{font-family:Consolas,monospace;font-size:12px}} .ev{{color:var(--muted);font-size:12px}}
.mini{{display:inline-block;width:90px;height:10px;background:#eee;border-radius:5px;overflow:hidden;vertical-align:middle}}
.mini i{{display:block;height:10px}}
.issue{{border-left:3px solid var(--line);padding:8px 12px;margin:10px 0;background:#fcfcfd}}
.sev{{font-size:12px;font-weight:700;padding:1px 8px;border-radius:4px;color:#fff;margin-right:8px}}
.sev-b{{background:#c62828}} .sev-m{{background:#ef6c00}} .sev-n{{background:#78909c}}
.issue code{{font-size:12px;color:var(--muted)}} .issue p{{margin:6px 0}}
dl{{margin:6px 0 0;font-size:13px}} dt{{font-weight:600;color:#444;margin-top:4px}} dd{{margin:0 0 4px 14px;color:#333}}
.note{{color:var(--muted);font-size:12.5px}} ul{{padding-left:22px}}
.sign td{{height:34px}} .badge{{color:{badge_color};font-weight:600}}
@media print{{body{{margin:0;max-width:none}} h2{{page-break-after:avoid}} .issue{{page-break-inside:avoid}}}}
</style></head><body>
<h1>{html.escape(title)}</h1>
<p class="sub">本报告由 project-review 插件（v0.6）按评价依据 v1.2 生成 ｜ 判定以逐条证据为准，分数仅为参照</p>

<h2>评分概览</h2>
<div class="scorecard">
  <div class="scoreline">
    <span class="big">{sc['score']}</span><span class="unit">/ 100（派生参照分）</span>
    <span class="badge">{' / '.join(sc['badges'])}</span>
  </div>
  <div class="stats">
    <span>可判定率 <b>{sc['rate']:.0%}</b></span>
    <span>Blocking <b>{sc['blocking']}</b></span>
    <span>Major <b>{sc['major']}</b></span>
    <span>不适用 <b>{sc['na']}</b></span>
  </div>
  <div style="margin-top:10px">{dist}</div>
  <p class="note">{html.escape(DISCLAIMER)}</p>
</div>

<h2>一、项目与版本</h2>
<table class="meta">{meta_html}</table>

<h2>二、总体判断</h2>
<p><b>总体结论：{html.escape(overall(rep))}</b>（限定于本报告所列维度与证据；不构成整体可交付或安全结论）</p>
<p>{html.escape(top_summary(rep))}</p>

<h2>三、逐条判定（条目集 × 证据，EA-07 全集判定）</h2>
<table>
<tr><th>维度</th><th>判定</th><th>分值</th><th>层级</th><th>证据</th><th>深度</th><th>说明</th></tr>
{''.join(rows)}
</table>

{must_html}

<h2>四、非计分评估（不计入分数）</h2>
{non_scored_html}

<h2>五、问题清单（按严重度排序）</h2>
{''.join(issues) or '<p>无。</p>'}

{resolved}

<h2>七、方法与边界</h2>
<ul>
<li>只读静态审查：未执行目标代码或测试、未访问网络、未写入目标仓库、未读取 <code>.env</code> 与密钥。</li>
<li>结论可追溯：每条判定引用文件/位置、测试输出或课程条款；追不到的结论已降低强度。</li>
<li>校准边界：评价器通过 K1—K8 微型判例校准（盲法 8/8），不代表总体准确率或抗注入安全的普遍结论。</li>
<li>分数口径：符合 100／部分符合 60／不符合 0／证据不足 0／不适用不计；权重默认均等、可复算，Blocking 未清零时不得据此判断可交付。</li>
</ul>

</body></html>"""


def top_summary(rep: dict) -> str:
    fs = [f for f in (rep.get("findings") or [])
          if str(f.get("severity", "")).lower() in ("blocking", "major")]
    if not fs:
        return "本轮未发现 Blocking/Major 级问题；逐条判定见第三、四节。"
    parts = [f"[{f.get('severity')}] {f.get('message', '')[:160]}" for f in fs[:3]]
    return "最重要的发现：" + " ｜ ".join(parts)



def main() -> int:
    ap = argparse.ArgumentParser(description="Render report JSON to Markdown/HTML")
    ap.add_argument("--report", required=True)
    ap.add_argument("--out-md", default=None)
    ap.add_argument("--out-html", default=None)
    ap.add_argument("--label", default=None)
    ap.add_argument("--title", default=None)
    ap.add_argument("--out-dir", default=None,
                    help="write md/html into this dir (created if missing); default target: <project>/review/evaluations/<date>/")
    ap.add_argument("--date", default=None, help="date folder name, default today (YYYY-MM-DD)")
    args = ap.parse_args()

    rep = load(args.report)
    label = args.label or f"{rep.get('project', 'report')} @ {rep.get('target_version', '?')}"
    title = args.title or f"项目规范性评价报告 —— {label}"
    sc = compute(rep, label)

    if args.out_dir:
        from datetime import date
        base = Path(args.out_dir)
        if not base.is_absolute():
            base = Path.cwd() / base
        stamp = args.date or date.today().isoformat()
        d = base / stamp
        d.mkdir(parents=True, exist_ok=True)
        rep["output_dir"] = str(d)
        safe = "".join(ch if ch.isalnum() or ch in "-_." else "-" for ch in label)[:60].strip("-") or "project"
        md_path = d / f"项目规范性评价报告-{safe}-{stamp}.md"
        html_path = d / f"项目规范性评价报告-{safe}-{stamp}.html"
        md_path.write_text(render_md(rep, sc, title), encoding="utf-8")
        html_path.write_text(render_html_report(rep, sc, title), encoding="utf-8")
        print(f"md  -> {md_path}")
        print(f"html -> {html_path}")
        return 0

    if args.out_md:
        Path(args.out_md).write_text(render_md(rep, sc, title), encoding="utf-8")
        print(f"md  -> {args.out_md}")
    if args.out_html:
        Path(args.out_html).write_text(render_html_report(rep, sc, title), encoding="utf-8")
        print(f"html -> {args.out_html}")
    if not args.out_md and not args.out_html:
        print(render_md(rep, sc, title))
    return 0


if __name__ == "__main__":
    main_guard(main)
