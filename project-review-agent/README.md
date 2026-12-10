# 项目评价 Agent（project-review）

> 课程项目的"追踪链"评价器。本文件夹是**独立的评价工具交付物**，不属于 blitzspaher-professionImprovement 主项目代码，不影响主项目构建与测试。
>
> 版本 **0.6.3** ｜ 评价依据 **v1.2**（SSOT：`skill/references/rubric.md`）

## 这是什么

沿 `需求/宣称 → 设计落点 → 实现 → 验证 → 交付陈述` 逐环追踪的评价 Agent：只在断链/矛盾处深入，对批准契约的每一条验收项给出五档标签（`符合 / 部分符合 / 不符合 / 证据不足 / 不适用`），输出可复核的 Markdown 报告。

- 非计分评估板块（过程控制／文档诚实／代码与证据诚实）独立成段、**不计入分数**；`gate` 可触发 NOT READY。
- 防伪检查 H-1—H-5：测试真实性、实现桩化、证据来源、历史删证据。
- **不输出课程分数**，只给派生参照分（可复算、非成绩）。
- 默认**只读**；仅向被评价仓库的 `review/evaluations/<日期>/` 写评价产出，不改代码/测试/evidence。

## 目录结构

| 路径 | 内容 |
| --- | --- |
| `skill/` | 技能正本：SKILL.md、rubric、报告模板、`checks/`（11 检查＋打分/渲染）、`calibration/`（K1—K10 判例）、`profiles/`、`boundaries/`、`config/` |
| `bundle/` | DSH 插件安装包（`package.json`＋`cordis.patch.yml`＋locale/icon/docs＋skills） |
| `evidence/` | 质量证据（盲测记录、验证记录、差距清单） |
| `archive/` | 历史版本 |
| `scripts/sync-bundle.ps1` | 把 `skill/` 同步进 `bundle/skills/project-review/` |

## 怎么用

1. 选项目适配：`skill/profiles/<项目>.md`（没有就用默认 rubric）。
2. 跑机械检查（只读，结果直接引用）：

```powershell
python skill/checks/check_scope_claims.py      --root <项目根>
python skill/checks/check_repo_artifacts.py    --root <项目根>
python skill/checks/check_test_evidence.py     --root <项目根>
python skill/checks/check_test_integrity.py    --root <项目根>
python skill/checks/check_impl_stubs.py        --root <项目根>
python skill/checks/check_evidence_provenance.py --root <项目根>
python skill/checks/check_history_honesty.py   --root <项目根>
```

3. 出报告（默认落 `review/evaluations/<日期>/`）：

```powershell
python skill/checks/render_report.py --report <json> --out-dir <项目根>/review/evaluations
python skill/checks/score_report.py  --report <json> [--html <概览.html>]
```

4. 自测：`python skill/checks/tests/test_checks.py`（34 项）。

## 安装为 DSH 插件

以 `bundle/` 为插件目录安装。安装到其他机器前，把 `bundle/cordis.patch.yml` 里的 `<DSH-PROFILE>` 改为实际 DSH profile 目录；本仓库不回填本机绝对路径。
