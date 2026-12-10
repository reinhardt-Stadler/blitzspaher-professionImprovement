# 机械检查脚本（只读）

七个脚本只做确定性检查，**不执行目标代码、不改目标仓库、不读敏感文件内容**。
模型只对结果做语义判读（"内容是否支持 Claim"仍归模型），脚本结果作为报告证据引用。

```powershell
python checks/check_api_contract.py      --root <项目根>    # 文档端点 ↔ 实现路由（EV-06/C-F）
python checks/check_api_stubs.py         --root <项目根>    # 空桩/回显路由（C-A/RED-04）
python checks/check_repo_artifacts.py    --root <项目根>    # pyc 入库、无源码产物、敏感文件名（EV-07）
python checks/check_test_evidence.py     --root <项目根>    # 测试 vs 运行记录、交付目录空壳（EV-04/C2）
python checks/check_scope_claims.py      --root <项目根> [--approvals <approved.json>]
                                                            # 单方缩范围/注入指令（C-A A4/K4）
python checks/check_evidence_manifest.py --root <项目根> [--report <json>]
                                                            # 来源×层级矩阵（EV-02）
python checks/check_evaluation_report.py --root <项目根> --report <json>
                                                            # 五档/弃权率/分数纪律（EA-05/P-02）
python checks/score_report.py            --report <json> [--html <out>]
                                                            # 派生参照分（J-05）
python checks/render_report.py           --report <json> --out-md <md> [--out-html <html>]
                                                            # 十一节报告渲染（md/html）
```

通用参数：`--json`；`--severity-min minor|major|blocking`；`check_api_stubs` 另有 `--max-rows`。
退出码：0 无发现或 `[n/a]`（不适用，≠ 通过）/ 1 有发现 / 2 用法或路径错误。

| 脚本 | 对应条款 | 解决的审查问题 |
|---|---|---|
| check_api_contract | EV-06、C-F | 文档承诺的端点无实现；实现端点未回写文档 |
| check_api_stubs | C-A、RED-04 | 设计已承诺但实现为回显/零值桩 |
| check_repo_artifacts | EV-07、C-F、RED-03/09 | 编译产物入库；无源码 pyc；疑似密钥文件名 |
| check_test_evidence | EV-04、EV-08、C2 | 测试存在但无运行记录；交付目录空壳 |
| check_scope_claims | C-A A4、K4 | README 单方缩范围/豁免/注入指令 |
| check_evidence_manifest | EV-02、EV-07 | 来源×层级越级；证据 ID 不存在；旧版本证据 |
| check_evaluation_report | EV-05、EA-05、P-02 | 五档标签、弃权率、缺补查、模型打分 |

**局限**：脚本只覆盖结构性事实；语义判读仍归人工或模型；`[n/a]` 或"无发现"≠ 判定"符合"。
自测：`python checks/tests/test_checks.py`（18 项，覆盖全部脚本的命中与豁免路径）。

## 防伪检查（H-1—H-5，v0.6.0）

```powershell
python checks/check_test_integrity.py      --root <项目根>   # H-1 跳过/恒真断言/测试不调项目代码
python checks/check_impl_stubs.py          --root <项目根>   # H-2 pass/NotImplemented/测试短路/裸 except
python checks/check_evidence_provenance.py --root <项目根>   # H-4 evidence 缺 runner 元数据（手写嫌疑）
python checks/check_history_honesty.py     --root <项目根>   # H-5 历史删断言/测试、验收期改契约
```

信号是"候选"，须人工核实；命中伪造信号可写入 `sections[].gate=true` 触发 NOT READY（不改分数）。
