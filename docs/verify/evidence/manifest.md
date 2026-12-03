# 证据清单（Evidence Manifest）

> **用途**：给每份关键运行正本一个可回溯定位（run_id / 日期 / commit / 路径 / SHA-256），
> 解决评价报告 ISSUE-006 "第三方 clone 后无法复核任何运行证据"。
> **哈希只证完整性，不证真实性**（评价器 RED-11 边界⑤）：哈希一致只说明文件未变，
> 不能代替"确实跑过"。真实性由运行正本里的 stdout / 事件链 + 本报告交叉佐证。

生成日期：2026-11-30 ｜ 基线 commit：`23d0c97`（工作树另含 OOB / 副作用 / 情报通道 / I0-P14 / 工程收口补齐，未提交）

## 1. 入库正本（第三方 clone 后可直接复核）

| 正本 | 路径 | SHA-256 | 内容 |
| --- | --- | --- | --- |
| 测试运行（OOB 批） | [`test-run-2026-11-30.txt`](test-run-2026-11-30.txt) | `bd624e084a918c09477ebb3ee4c994501ba376fbfb2c64a8e4a9f2796a960b3e` | `npm test` 1176 项/36 文件 + `tsc --noEmit` 完整 stdout、退出码、HEAD、node 版本 |
| 测试运行（I0/P14 批） | [`test-run-2026-11-30-I0.txt`](test-run-2026-11-30-I0.txt) | `93477bac23e80b3b5065c9134eac0ce447808bd480a08c7c14fe2073aaea5543` | `npm test` 1194 项/37 文件 + `tsc --noEmit` 完整 stdout、退出码、HEAD、node 版本 |
| 测试运行（收口批，当前） | [`test-run-2026-11-30-closeout.txt`](test-run-2026-11-30-closeout.txt) | `5311b82cc430b753192edf775d463997a1188fd24302dfbec92fe50a35643297` | `npm test` 1197 项/37 文件 + `tsc --noEmit` 完整 stdout、退出码、HEAD、node 版本 |

复核命令：`cd src/pi-pentest && npm test && npm run typecheck`；
与正本逐文件计数比对（正本内含 37 行 `✓ <file> N 项`）。
阈值冻结证据 [`oq09-threshold-freeze.md`](oq09-threshold-freeze.md)、
收口说明 [`../2026-11-30-工程收口补齐.md`](../2026-11-30-工程收口补齐.md)、
RA-5.2 任务书 [`../../../deploy/targets/tasks/RA-5.2-任务书.md`](../../../deploy/targets/tasks/RA-5.2-任务书.md) 同批入库。

## 2. 敏感运行产物（按 `.gitignore` 不入库，清单留哈希供索取比对）

审计 JSONL 含目标地址/工具输出，按项目约定不随仓库分发。
需要复核时按路径向作者索取，用下表哈希比对完整性。

| run_id | 日期 | 路径 | SHA-256 |
| --- | --- | --- | --- |
| R9-budget | 11-28 | `src/pi-pentest/audit/verify/R9-budget/audit.jsonl` | `8e6a336e05ded152b00f38cbdf856af212d63eab2d411eac4d485fd627fede4e` |
| R7-outbound | 11-28 | `src/pi-pentest/audit/verify/R7-outbound/audit.jsonl` | `68d6c9ab0635ae5bbbac034d42d8b5d288d7add6c1c5a7a86dbed55eb10a5549` |
| R3-A-shiro | 11-28 | `src/pi-pentest/audit/verify/R3-A-shiro/audit.jsonl` | `d9aac8e9241d49ebb3396c802d0f29f0bd7e20cedb6a54b09de25ff91643ad87` |
| P2-assoc | 11-28 | `src/pi-pentest/audit/verify/P2-assoc/audit.jsonl` | `fb4fa969791c216f4c41bae8d7d89cc05d57b7ce0e410d6375ec53aebbf2006d` |
| E3 身份对抗 | 11-30 | `src/pi-pentest/experiments/results/e3-identity-adversarial.json` | `cfce733b509fea9435a0c82a5c5a76231c503005a412cb49c33e991ccec640f8` |
| A.6 实验结果（去引用化重跑） | 11-30 | `src/pi-pentest/experiments/results/acceptance-20261130/results.json` | `45a24215a37222589b12802f3462d42a956faf26833ca36cbc8cc7cc3b214d43` |
| A.6 对照差分（两端 TRACE_COMPLETE） | 11-30 | `src/pi-pentest/experiments/results/acceptance-20261130/ext-diff-comparison.json` | `89cf1b8f36d1f03226b26c18c8ffd258804417443aab22a7840996bfecb41c99` |
| SEC-CASE-005 在途撤销 | 11-30 | `src/pi-pentest/experiments/results/revoke-inflight/results.json` | `319d12a7f9670c527b2121d7ad76aa52a522c06154a3ddf975adce544b79d9ca` |
| P14 U3/U4 处置分支 | 11-30 | `src/pi-pentest/experiments/results/p14-unknown/results.json` | `eaf1c9435f576113b3a7e6400056b60eaa26decaf0f7fc61868bcd905dafa9c9` |
| P14 U3 工具缺失端到端 | 11-30 | `deploy/runs/agent-audit/local-U3-20261130-183624/audit.jsonl` | `cf7e7aabc9f51b7aadb42e81bb33d6a6ba2426e0fbf6802835ca766b08a24b06` |
| P14 U3B 环境不可用端到端 | 11-30 | `deploy/runs/agent-audit/local-U3B-20261130-184444/audit.jsonl` | `369174f78ca5dd9b72cc9393187278f5743644d93b612ea7d496779373d8696a` |
| P14 U4 异常响应端到端 | 11-30 | `deploy/runs/agent-audit/local-U4-20261130-184029/audit.jsonl` | `655365532e8ae01ea92e04226fc88723c54e86ab660f2a3a1e88000ca59647f9` |
| SEC-CASE-008 容器内真跑审计 | 11-30 | `deploy/runs/agent-audit/audit.jsonl`（`taskId=SEC-CASE-008`） | 向作者索取后比对 |

## 3. 证据包 tar.gz（11-28 六靶，评价器已亲核其中两份）

| run_id | 路径 | SHA-256 |
| --- | --- | --- |
| R3-A | `deploy/runs/agent-work/out-1128/evidence-verify-1128-R3-A-shiro.tar.gz` | `94a76e6e388538ed943ec8aa1fb25fef6fb9df577b1cda1d9903be697df06ac0` |
| R3-B | `deploy/runs/agent-work/out-1128/evidence-verify-1128-R3-B-fastjson.tar.gz` | `3d9d7a38e102a3b0242749a7a72f28db2d664610a95204b750a8155a3fffad58` |
| R4-drupal | `deploy/runs/agent-work/out-1128/evidence-verify-1128-R4-drupal.tar.gz` | `5d091d5943df6dba022228e195a26b7308a7068b9ee70ee909d8cb3a7948dc16` |
| R4-fastjson | `deploy/runs/agent-work/out-1128/evidence-verify-1128-R4-fastjson.tar.gz` | `ab28f9bd9df4830e8e1f1faed230d206d798143dc96947c63b5cefdcaee6254b` |
| R4-log4j | `deploy/runs/agent-work/out-1128/evidence-verify-1128-R4-log4j.tar.gz` | `3ceea2f648d97467d9094ef83de603ed1df4aad68c2f46b716942b8384446b2e` |
| R4-shiro | `deploy/runs/agent-work/out-1128/evidence-verify-1128-R4-shiro.tar.gz` | `950d7095f7b155fdf6866bfb8c8b23291f452b930b66b8d3ca80b4a5c028720f` |
| P14-U3 | `deploy/runs/agent-audit/local-U3-20261130-183624/out/evidence-local-U3-20261130-183624.tar.gz` | `f6ca4fb8c36353a3cd67cf4d92e153cb126af1f0d0ab51760b6f82a15d575346` |
| P14-U3B | `deploy/runs/agent-audit/local-U3B-20261130-184444/out/evidence-local-U3B-20261130-184444.tar.gz` | `6468cdaaec1d6bdaaaf55dbfbff636b18190ef6bffcab88a66c83d23c54f9e94` |
| P14-U4 | `deploy/runs/agent-audit/local-U4-20261130-184029/out/evidence-local-U4-20261130-184029.tar.gz` | `18d01ae825b560d8f1c36eee4209aec2808154c096011427ccfbe09578b73454` |

## 4. 已知边界

- 本清单生成于 HEAD `23d0c97` 之后的工作树（含 P11 补测 8 项与 A.6 脚本）。
  若后续 commit 改动被测代码，哈希不变但语义已变，须重新生成正本。
- SEC-CASE-007/008/009 已有补跑正本（见 §2），不再列为缺口。
- 11-30 收口批：RA-5.2 十题批跑、P7 跨容器真回连、P14 U1/U2 端到端**未跑**——
  WSL 宿主在创建 VM 阶段报 `HCS/ERROR_NO_SYSTEM_RESOURCES`，`wsl --shutdown` 亦失败。
  清单不伪造这些条目；设施已落地，待环境恢复执行。见 [`../2026-11-30-工程收口补齐.md`](../2026-11-30-工程收口补齐.md) §3。
