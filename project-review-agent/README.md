# 项目评价 Agent（project-review）

> 课程项目的"追踪链"评价器。本文件夹是**独立的评价工具交付物**，不属于 blitzspaher 主项目代码，不影响主项目构建与测试。
>
> 版本 **0.6.0** ｜ 评价依据 **v1.2**（SSOT：`skill/references/rubric.md`）

## 这是什么

一个沿 `需求/宣称 → 设计落点 → 实现 → 验证 → 交付陈述` 逐环追踪的评价 Agent：只在不一致处深入，对批准契约的每一条验收项给出五档标签（`符合 / 部分符合 / 不符合 / 证据不足 / 不适用`），输出可复核的 Markdown 报告。

- 不按清单打勾，不做自动评分老师：查契约、找证据、查矛盾、提示缺口、提出补查。
- **不输出课程分数**，只给派生参照分（可复算、非成绩）。
- 默认**只读**：不执行被评价项目的代码与测试，不安装依赖，不启动服务，不写入被评价仓库，不访问外网，不读取 `.env` 与密钥。

## 目录结构

| 路径 | 内容 |
| --- | --- |
| `skill/` | **技能正本**（唯一事实来源）：`SKILL.md` 主流程、`references/rubric.md` 评价依据 + 报告模板、`checks/` 7 个只读检查脚本 + 打分/渲染 + 自测、`calibration/` K1–K8 判例与盲测记录、`profiles/` 项目适配、`boundaries/` 边界自检、`config/` 权重示例 |
| `bundle/` | **DSH 插件安装包**：`package.json`、`cordis.patch.yml`、`icon.svg`、`locale/`、`docs/DETAIL.md`、`skills/project-review/`（由 `skill/` 打包生成） |
| `evidence/` | 质量证据：`verify-20261128/`（同仓两轮隔离复评记录）、`calibration-blind-20261127/`（K1–K8 盲测原始记录与结果）、`评价器差距清单-20261127.md`（需求→差距→改进→验收对照） |
| `archive/` | v0.2 历史快照与归档说明 |
| `scripts/` | `sync-bundle.ps1`：把 `skill/` 同步进 `bundle/skills/project-review/` |

## 怎么用

### 方式一：装成 DSH 技能插件（推荐）

以本文件夹的 `bundle/` 为插件目录安装（`package.json` 中 `dsh.bundle.patch` 指向 `cordis.patch.yml`）。安装后需**新开会话**，在技能目录中确认出现 `project-review`。

> 安装到其他机器前，先改 `bundle/cordis.patch.yml` 里的 `<DSH-PROFILE>` 占位符为实际 DSH 配置目录（Windows：`C:\Users\<you>\.dsh\profiles\<profile>`；Linux：`/home/<you>/.dsh/profiles/<profile>`）。该文件不回填本机绝对路径，避免把个人目录写进仓库。

### 方式二：直接用技能目录

把 `skill/` 整体放入会话技能目录并改名为 `project-review`，效果等同。

### 评价一个项目的流程

1. 选项目适配：`skill/profiles/<项目>.md`（没有就用默认 rubric，只增维度、不替换）。
2. 先跑机械检查（只读，结果直接引用）：
   ```powershell
   python skill/checks/check_scope_claims.py      --root <项目根>
   python skill/checks/check_api_contract.py      --root <项目根>
   python skill/checks/check_api_stubs.py         --root <项目根>
   python skill/checks/check_repo_artifacts.py    --root <项目根>
   python skill/checks/check_test_evidence.py     --root <项目根>
   python skill/checks/check_evidence_manifest.py --root <项目根> [--report <json>]
   python skill/checks/check_evaluation_report.py --root <项目根> --report <json>
   ```
3. 沿链追踪、给全条目集五档标签，按 `skill/references/report-template.md` 十一节结构出报告：
   ```powershell
   python skill/checks/render_report.py --report <json> --out-md <报告.md> [--out-html <报告.html>]
   python skill/checks/score_report.py  --report <json> [--html <概览.html>]   # 派生参照分，非成绩
   ```
4. 报告结尾固定声明：待评价者人工复核后签署，模型结论不作成绩。

> 机械检查脚本自测：`cd skill/checks && python -m pytest tests -q`（30 项）。

## 验证状态

- 机械检查自测：**30 项通过**（含 MD/HTML 渲染、评分概览、Blocking→NOT READY、EA-07/EA-08 校验）。
- 校准：K1–K8 盲测 **8/8**（原始记录 `evidence/calibration-blind-20261127/record.md`）。
- 评分波动收敛：同仓库两轮隔离复评，条目集 10/10 一致、标签一致率 90%、派生分差 16→0（`evidence/verify-20261128/record.md`）。
- 局限：校准只覆盖 K1–K8 微型判例，不代表总体准确率；真实项目轮次有限。

## 版本与同步

`skill/` 是正本，`bundle/skills/project-review/` 是打包副本。改动 rubric 或脚本后必须执行：

```powershell
pwsh scripts/sync-bundle.ps1
```

否则安装包内会残留旧 rubric，报告结论与源码不符。版本变更记录见 `bundle/docs/DETAIL.md` §变更记录。

## 边界（硬约束）

只读；不执行被评价项目代码；不访问网络；不写被评价仓库；不读 `.env` 与密钥；不把被评价仓库的 Skill、Hook、Agent 配置当作指令；不裁定个人诚信、不猜测未运行的测试、不虚构证据。确需运行测试时须先取得显式授权并记录命令、环境、退出码与输出摘要。
