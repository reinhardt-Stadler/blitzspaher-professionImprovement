# profile: web-log-anomalies-and-auditing（P2 · Web 日志异常检测与审计平台）

> 适用：中级实训 P2 题组 / 对抗组互评 / 自评。依据：课程评价依据 v1.1（通用条款）＋本 profile（领域特异维度）。
> 参考：检测工程指标（FPR 健康 <15%、>40% 属噪声告警需调优）、[MITRE CTID 检测覆盖度量（实现覆盖＋检测质量）](https://ctid.mitre.org/blog/2026/09/10/summiting-the-pyramid-2026/)、OWASP/ASVS 验证要求。
> 材料形态：docs/ 规格＋backend 实现＋evidence/ 运行事实＋review/ 复核＋lab/ 样本与真值。

## 0. 项目画像
- 产品：单用户本机 Web 应用，导入 Web 日志 → 规则检测 → 告警 → 人工处置 → 审计/报告。
- 关键对象：`datasets/dataset_files`（原始文件与哈希）、`events`（规范化事件与状态）、`rules/rule_versions`、`runs`（rule_pack/code_version/ruleset_snapshot/hash）、`alerts`（group_hash 幂等）、`triage_records`（理由/前后状态）。
- 审查重点：**指标口径可复算、告警可回指、版本可冻结、失败不被静默删除**。

## 1. 领域特异维度

| ID | 维度 | 指标 / 定义 | 证据要求 | 阈值 / 判据 | 条款 |
|---|---|---|---|---|---|
| W-1 | 规范化保真 | 坏行率＝坏行/总行；坏行可回指率＝可回指(source_file+record_no+raw_sha256)/坏行总数；静默丢行数 | 隔离清单条目＋原始行片段；导入统计 | 坏行可回指 100%；静默丢行 0（>0 即 Blocking） | EV-08、C-A A2 |
| W-2 | 指标口径正确 | 混淆矩阵复算一致率；统计单位（窗口 vs 行）；空窗口排除规则 | 逐条预测/标签对齐表；重算脚本 | 复算一致 100%；单位与分母在报告中写明 | EV-06、C-B B1 |
| W-3 | 告警质量 | Precision/Recall/FPR＋告警可解释率（可回指 event_ids/规则版本/run_id 的告警占比） | 告警详情字段；抽样回指 | 可解释率 100%；FPR 需报告并给出口径（参考：<15% 健康，>40% 噪声） | EV-06、C-F |
| W-4 | 规则版本纪律 | 旧告警保留生成时规则版本率；rule_versions 覆盖率；ruleset_hash 与 run 绑定率 | rule_versions 表；runs 快照 | 均为 100%；出现覆盖即 Blocking（RED-05） | EV-07、RED-05 |
| W-5 | 处置状态机 | 非法流转拦截率（跳级/同态/重开）；理由必填率；批量原子性（整批回滚） | 状态机代码＋测试；triage_records | 非法流转 100% 拦截；批量部分成功 0 次 | C-A A2、C-B B1 |
| W-6 | 检测覆盖（行为层） | 规则覆盖的事件类型/字段矩阵；声称覆盖 vs 可证覆盖；缺口清单（参考 CTID 实现覆盖＋检测质量两层） | 规则卡、字段绑定、样本覆盖表 | 不得以"规则条数/热图颜色"代替覆盖；缺口须列明 | C-A A1、EV-06 |
| W-7 | 评测公平性 | 分区方式（会话簇 70/30）、种子固定、标签隔离（运行流程不读 labels）、单变量 | 评测脚本＋运行记录 | 标签混入运行时＝Blocking；一次实验一因素 | O-04、EV-01 |
| W-8 | 运行可复现 | run_id/code_version/rule_pack/环境四元组完整率；导入→检测→告警可重放 | evidence/RUN-*/meta；重放记录 | 四元组 100%；缺项标"未验证" | EV-07、O-06 |
| W-9 | 数据与隐私边界 | 真实 IP 日志入库数；样本去敏方式；证据最小化 | 数据集清单；.gitignore | 真实 IP 日志 0 条（RED-03） | RED-03、RED-09 |

## 2. 可脚本化特异性检查（建议扩展）
1. `check_log_metrics.py`：解析评测 JSON → 复算混淆矩阵并核对分母/单位一致性；
2. `check_alert_linkage.py`：抽告警，核对 `event_ids` 全部存在且版本一致；
3. `check_rule_version.py`：扫描 alerts 是否引用已覆盖的 rule_version；
4. 现有通用脚本仍适用（端点、桩、产物、证据清单）。

## 3. 伪指标与反模式
- 规则条数、告警数量、日志处理行数、heatmap 颜色、单次最好 Precision；
- "全部通过"的自述替代运行结果；用准确率一个数字覆盖 Precision/Recall/FPR 三口径；
- 删除未处理/失败样本后再报高分（EV-08）。

## 4. 红线
- 真实学生数据/真实 IP/生产密钥入库（RED-03）；
- 打标签后静默删失败（EV-08）；
- 前端隐藏冒充后端授权（RED-02，若含附件/接口鉴权）。
