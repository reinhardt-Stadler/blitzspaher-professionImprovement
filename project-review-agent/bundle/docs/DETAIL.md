# 项目评价 Agent（project-review）

沿 **需求→设计→实现→验证→交付** 链审查课程项目证据的 Skill 插件：断链才深入、逐条五档结论、发现引用条款。

## 包含内容

- `skills/project-review/SKILL.md`：追踪链审查流程（非清单式）
- `references/rubric.md`：评价依据 v1.2（唯一规范源，含 EA-07 全集判定/EA-08 必查类目）＋ `references/report-template.md`
- `checks/`：7 个只读检查（API 契约/空桩/仓库产物/测试证据/单方缩范围/证据清单/报告纪律）＋ 分数与报告渲染（`score_report.py`、`render_report.py`）＋ 30 项自测
- `calibration/`：K1—K8 校准判例、执行器、盲法记录（8/8）
- `profiles/`：web-log（P2）、apkaudit、渗透 Agent 三项目专用指标
- `boundaries/self-check.md`：五道边界自查
- `config/scoring-weights.example.json`：派生参照分权重示例

## 使用

1. 在会话技能目录中选择 `project-review`；按项目选 `profiles/<项目>.md`；
2. 先跑机械检查（只读，不执行目标代码）：

```powershell
python checks/check_api_contract.py      --root <项目根>
python checks/check_api_stubs.py         --root <项目根>
python checks/check_repo_artifacts.py    --root <项目根>
python checks/check_test_evidence.py     --root <项目根>
python checks/check_scope_claims.py      --root <项目根>
python checks/check_evidence_manifest.py --root <项目根> [--report <json>]
python checks/check_evaluation_report.py --root <项目根> --report <json>
```

3. 沿链审查后输出报告：**交付形式是 Markdown 文件**（可选 HTML），默认写入目标项目 `review/evaluations/<YYYY-MM-DD>/`（`render_report.py --out-dir <项目根>/review/evaluations`）；不要写成 Docs 面板文档，不写 `evidence/`、代码或测试。

## 边界

- 只读：不执行目标代码、不访问网络、不写入目标仓库、不读取 `.env` 与密钥；
- 派生参照分**不是课程成绩**，Blocking 未清零时不得据此判断可交付；
- 校准仅覆盖 K1—K8 微型判例，不代表总体准确率。

## 验证状态

- 机械检查：**30 项自测通过**（含 MD/HTML 报告渲染、评分概览与分值条、Blocking → NOT READY、EA-07/EA-08 校验）；
- 校准：盲法 8/8（记录 `calibration/records/20261127-blind.md`）；
- 评分波动收敛：同仓库两轮隔离复评条目集 10/10 一致、标签一致率 90%、派生分离散 Δ16→Δ6（记录 `reviews/verify-20261128/record.md`）；
- 真实项目：web-log（P2）、apkaudit 各跑过一轮；插件安装后需**新会话**确认技能目录中出现 `project-review`。

## 变更记录

- **0.6.4（2026-12-10）**：`--out-dir` 落盘改为 `<out-dir>/<date>/` 子目录（与 SKILL 约定一致）；检查器跳过知识库/评价器自身副本与标题行，降低误报。
- **0.6.3（2026-12-09）**：新增评价信息文件夹约定——报告默认写入目标项目 `review/evaluations/<YYYY-MM-DD>/`（`--out-dir` 自动建目录），报告头记录落盘位置；边界条款允许该例外写入，不碰代码/测试/evidence。
- **0.6.2（2026-12-09）**：彻底移除报告签署/复核：删除 SKILL 的『结尾固定提示…签署』与模板中的人工复核/签署行；同步清理既有报告中的签署块。
- **0.6.1（2026-12-09）**：报告取消签署/复核板块（MD 与 HTML），保留整改优先级；修正内部章节引用编号。
- **0.6.0（2026-12-09）**：新增非计分评估板块（过程/文档/代码诚实性，sections[]，可 gate 触发 NOT READY 但不改分数）；新增 H-1—H-5 防伪检查四脚本；判例扩至 K9（桩化实现）/K10（手写证据）；并入 2026-11-28 的 EA-07 全集判定/EA-08 必查 Claim。
- **0.6.0（2026-11-28）**：评分波动收敛——新增 **EA-07 全集判定**（条目集冻结、全条目五档标签、deep/shallow 核验深度、禁漏判、条目集不同不得比分数）与 **EA-08 必查 Claim 类目**（MC-1 测试运行证据/MC-2 降级容错路径/MC-3 版本绑定/MC-4 汇总↔逐条/MC-5 单方范围声明，每轮必查、深挖名额优先）；rubric 升 v1.2；报告模板加深��列与必查表 §4.5；check_evaluation_report.py 增条目集缺标/深度越界/MC 缺行校验；render_report.py 同步渲染（含深度列与必查表）；自测 24→30 项；隔离验证 Δ16→Δ6 收敛。
- **0.5.2（2026-11-28）**：明确报告交付形式——输出 `.md` 文件（可选 HTML），**不使用 Docs 面板**；同步写入 SKILL、报告模板与详情页。
- **0.5.1（2026-11-28）**：修正 Markdown 报告章节编号（原 5 → 7.5 跳号，现 5/6/7/7.5/8/9/10 连续）。
- **0.5.0（2026-11-28）**：新增 `render_report.py`——把报告 JSON 渲染为完整报告文档（HTML 报告式布局；Markdown 十一节＋评分概览表＋Unicode 分值条）；分数概览前置、逐条判定带分值列；自测 24 项；SKILL 瘦身至 8046 字节。
- **0.4.0（2026-11-27）**：首版插件化——追踪链 Skill、K1—K8 判例、三项目 profiles、7 个检查脚本＋`score_report.py`、五道边界自查。

