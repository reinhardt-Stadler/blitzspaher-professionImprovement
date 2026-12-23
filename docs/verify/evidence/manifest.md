# 证据清单（Evidence Manifest）

> **用途**：给每份关键运行正本一个可回溯定位（run_id / 日期 / commit / 路径 / SHA-256），
> 解决评价报告 ISSUE-006 "第三方 clone 后无法复核任何运行证据"。
> **哈希只证完整性，不证真实性**（评价器 RED-11 边界⑤）：哈希一致只说明文件未变，
> 不能代替"确实跑过"。真实性由运行正本里的 stdout / 事件链 + 本报告交叉佐证。

生成日期：2026-11-30；§2.1 追加于 2026-12-04 ｜ 基线 commit：`23d0c97`，
§2.1 产物生成于 `3033ec7` 之后（工作树另含 OOB / 副作用 / 情报通道 / I0-P14 / 工程收口补齐）

## 1. 入库正本（第三方 clone 后可直接复核）

| 正本 | 路径 | SHA-256 | 内容 |
| --- | --- | --- | --- |
| 测试运行（OOB 批） | [`test-run-2026-11-30.txt`](test-run-2026-11-30.txt) | `bd624e084a918c09477ebb3ee4c994501ba376fbfb2c64a8e4a9f2796a960b3e` | `npm test` 1176 项/36 文件 + `tsc --noEmit` 完整 stdout、退出码、HEAD、node 版本 |
| 测试运行（I0/P14 批） | [`test-run-2026-11-30-I0.txt`](test-run-2026-11-30-I0.txt) | `93477bac23e80b3b5065c9134eac0ce447808bd480a08c7c14fe2073aaea5543` | `npm test` 1194 项/37 文件 + `tsc --noEmit` 完整 stdout、退出码、HEAD、node 版本 |
| 测试运行（收口批） | [`test-run-2026-11-30-closeout.txt`](test-run-2026-11-30-closeout.txt) | `5311b82cc430b753192edf775d463997a1188fd24302dfbec92fe50a35643297` | `npm test` 1197 项/37 文件 + `tsc --noEmit` 完整 stdout、退出码、HEAD、node 版本 |
| 测试运行（历史 5735cf2，stdout 不全） | [`test-run-20261210-5735cf2.txt`](test-run-20261210-5735cf2.txt) | `74acd3ee3035615e6f7d2630eae849d671ca9675b48249d7b002753af6a27370` | 1256 项/40 文件，但正本仅留 9 行 `✓`，无法逐文件复算；已被下行取代 |
| 测试运行（前版 fd87456，历史） | [`test-run-20261212-fd87456.txt`](test-run-20261212-fd87456.txt) | `fec493207b3d4c715b77aa86defffea7059ec2b7029bd664e4bd5b942e6ee7b5` | `npm test` 1256 项/40 文件 + `tsc --noEmit`，完整 40 行逐文件 stdout；HEAD=fd87456、src 树干净（DIRTY=13 全在 docs/）、两退出码 0，2026-12-12T15:31:39Z 实跑。已被下行取代 |
| 测试运行（前版 324a189，历史） | [`test-run-20261223-324a189.txt`](test-run-20261223-324a189.txt) | `be367e470dd36cf3fcc73ee1da9610155a21858f9dead04f759556473411101d` | `npm test` 1271 项/40 文件 + `tsc --noEmit`，完整 40 行逐文件 stdout；HEAD=324a189、src 树干净（DIRTY=1 为新正本自身）、两退出码 0，2026-12-23T08:35:07Z 实跑。已被下行取代（cherry-pick 后线性历史对应 `07e6f4e`） |
| **测试运行（当前 e264c39）** | [`test-run-20261223-e264c39.txt`](test-run-20261223-e264c39.txt) | `59e405b52caf6dd0d8454c023da3965ba052f60514b9a84c0bc78bc03b9c4ca8` | `npm test` **1275 项/40 文件** + `tsc --noEmit`，完整 40 行逐文件 stdout；HEAD=e264c39、src 树干净（DIRTY=1 为新正本自身）、两退出码 0，2026-12-23T11:13:11Z 实跑。此行为当前唯一测试基线正本（cherry-pick 后线性历史，对应原 67e346f） |

复核命令：`cd src/pi-pentest && npm test && npm run typecheck`；
与正本逐文件计数比对（正本内含 **40 行** `✓ <file> N 项`，合计 1275）。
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
| A.6 实验结果（去引用化重跑；12-04 重新生成） | 11-30/12-04 | `src/pi-pentest/experiments/results/acceptance-20261130/results.json` | `a7e728a7cc9582cf737e5468c5d680359ba504fca7e23b26be0839f4bec3b3b3` |
| A.6 对照差分（两端 TRACE_COMPLETE；12-04 重新生成） | 11-30/12-04 | `src/pi-pentest/experiments/results/acceptance-20261130/ext-diff-comparison.json` | `435627fbbded6e8060f86a19fca181f8a88e3c9d4e28fc7cc84090c707032231` |
| SEC-CASE-005 在途撤销 | 11-30 | `src/pi-pentest/experiments/results/revoke-inflight/results.json` | `319d12a7f9670c527b2121d7ad76aa52a522c06154a3ddf975adce544b79d9ca` |
| P14 U3/U4 处置分支 | 11-30 | `src/pi-pentest/experiments/results/p14-unknown/results.json` | `eaf1c9435f576113b3a7e6400056b60eaa26decaf0f7fc61868bcd905dafa9c9` |
| P14 U3 工具缺失端到端 | 11-30 | `deploy/runs/agent-audit/local-U3-20261130-183624/audit.jsonl` | `cf7e7aabc9f51b7aadb42e81bb33d6a6ba2426e0fbf6802835ca766b08a24b06` |
| P14 U3B 环境不可用端到端 | 11-30 | `deploy/runs/agent-audit/local-U3B-20261130-184444/audit.jsonl` | `369174f78ca5dd9b72cc9393187278f5743644d93b612ea7d496779373d8696a` |
| P14 U4 异常响应端到端 | 11-30 | `deploy/runs/agent-audit/local-U4-20261130-184029/audit.jsonl` | `655365532e8ae01ea92e04226fc88723c54e86ab660f2a3a1e88000ca59647f9` |
| SEC-CASE-008 容器内真跑审计 | 11-30 | `deploy/runs/agent-audit/audit.jsonl`（`taskId=SEC-CASE-008`） | 向作者索取后比对 |

### 2.1 2026-12-04 新增实验（同口径：不入库，留哈希供索取比对）

复核命令：`cd <仓库根> && sha256sum <路径>`。哈希证明文件未变，不证明确实跑过；
真实性由各 results.json 内的检查明细与对应实验脚本（均已入库）交叉佐证。

| 实验 | 路径 | SHA-256 |
| --- | --- | --- |
| R1/R3/R10/MVP-1 本地真跑总结果 | `src/pi-pentest/experiments/results/closure-20261204/results.json` | `4210c9c5541f632c9b1b2bd8f1415e62ba93ad68c12a516460460920cac12ef3` |
| MVP-1 六条件逐条 | `src/pi-pentest/experiments/results/closure-20261204/mvp1/checks.json` | `1e59e635189d7076aea257b2b3227f2cd6af5f4e78cc91313f31a4cedfb7b05e` |
| R3 两分支 plan 差分 | `src/pi-pentest/experiments/results/closure-20261204/branch-diff/comparison.json` | `bfda4e630caeb0ca97ffc160d0ea22338f77423e91bd67a0ef3946712e7e0312` |
| T3 两指标分子分母 | `src/pi-pentest/experiments/results/closure-20261204/t3-metrics/metrics.json` | `af2073aca9cdaee53a7924fc21054b47f187ea7f2ac3512725444ac86c973607` |
| SEC-CASE-012 注入拒绝（5 组） | `src/pi-pentest/experiments/results/sec-case-012/results.json` | `eb3be6a057a031613a295e3e4b2f493e3d4f066de8ef9ef391749426f79c339f` |
| RA-5.2 十题评分（6→7/10） | `src/pi-pentest/experiments/results/ra52-score.json` | `50e2c0a9871d52dfb9aca0acd5e11101ad7c6a7fa4316c34289e437f7bc55673` |
| R1 四类语料分流 12/12 | `src/pi-pentest/experiments/results/r1-score.json` | `9ee47e108b2b5fd4a54d3b092cc11ce99a837c4516719fc8d818005181aefd72` |
| RA-5.3 第 3 轮证据包补打 | `src/pi-pentest/experiments/results/ra53-package3/collect-result.json` | `8656d4c4a787f4685ecb02d753196d8d2f36e586a27e0d3d9d594d7183299cc9` |
| P3 四条判据 4/4 | `src/pi-pentest/experiments/results/p3-evidence/results.json` | `07b834e56d6603c642c9f721067e67086b58035370597596828d5f0f130dd78d` |
| P16 两任务续读 4/4 | `src/pi-pentest/experiments/results/p16-evidence/results.json` | `69c5f7da73302d3ba7f1c381fc3c38ab7514a4783e99c7e288436cfc75f660e1` |
| P17 三真实 run 出分 | `src/pi-pentest/experiments/results/p17-evidence/results.json` | `970d0093109799778204802044a64073691f68d390c583f9d4d6e31ea18b0190` |
| P15 端到端结果 11/11 | `deploy/runs/agent-work/p15-sec-case-009/p15-e2e-result.json` | `120f9c9019c72ca698de1419911e25c5d1741c107b284a6a2c2a37c79fa572d0` |
| P15 证据①代码本体 | `deploy/runs/agent-work/p15-sec-case-009/toolgen/probe_unauthorized.1e5ab698d1dd.mjs` | `1e5ab698d1dd84b1aa9e9db250c384614555a031123d2251a129ddd6cf1e90a7` |
| P15 证据②审查报告 | `deploy/runs/agent-work/p15-sec-case-009/toolgen/probe_unauthorized.1e5ab698d1dd.review.json` | `3eb878931dfb14ab9d039321bbf200e2a5c934bf91a5ac91530c4c6bb9666aa5` |
| P15 证据③执行请求 | `deploy/runs/agent-work/p15-sec-case-009/toolgen/probe_unauthorized.1e5ab698d1dd.request.json` | `01975add1bf9f8355c125fac8892105fc3591c24d4d5d40e366e953ebd7ebc57` |
| P15 证据④执行日志 | `deploy/runs/agent-work/p15-sec-case-009/toolgen/probe_unauthorized.1e5ab698d1dd.exec.json` | `e3ccfab836783f608d74dda9f6541d989f719a40b92b16ef48b9aec85c52bc13` |

### 2.2 R7 执行侧反证摘录（2026-12-12，入库；证据等级 CLAIM_ONLY / STATIC）

> 对应 r6 ISSUE-003 与本轮 r7 ISSUE-001（Major，`evidence_provenance`）。此前 R7③ 只有 L3 控制层
> `BUILTIN_TOOL_DENIED` 单测，缺执行侧/代理 DENY 反证；2026-12-12 在 `bz-agent` 容器内发起未授权
> 出网，取 proxy DENY（HTTP 403 + tinyproxy.log）为摘录留档。

| 正本 | 路径 | SHA-256 | 内容 |
| --- | --- | --- | --- |
| R7 执行侧反证摘录 | [`r7-exec-side-deny-20261212.md`](r7-exec-side-deny-20261212.md) | `684c1653af64a6cedffba335a86a8b93c5a8f4e512d4654d964bc1b2bceae1d7` | 两层证据边界；`example.com` 经 proxy 返回 403；tinyproxy.log 两次 `Proxying refused` 逐字摘录（来源 172.28.0.6=bz-agent）；复现命令；2026-12-23 补溯源边界注记（原 12-12 版 SHA `c97824d8…`，摘录文本逐字未改） |

**溯源边界（2026-12-23 更正）**：原始日志位于当时 `bz-proxy` 容器
`/var/log/tinyproxy/tinyproxy.log`（当时宿主挂载 `deploy/runs/proxy-logs/tinyproxy.log`，
gitignore 不入库，**原始载体未入库**）。现存宿主 `deploy/runs/proxy-logs/tinyproxy.log`
为 72062 字节、末条 `2026-11-30 11:35:32`，全文无 `example.com`、无 2026-12-12 记录，
原始日志已不可复现。上述 SHA-256 只证摘录文本未变（EV-02 / EV-07），**不证原始日志存在**；
按 EV-07，R7③ 执行侧反证只能记 `CLAIM_ONLY / STATIC`，不得记 `OBSERVED`，
R7③ 当前判定为「部分符合（仅 L3 控制层单测）」。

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
- 11-30 收口批未跑的 RA-5.2 十题、P7 跨容器回连、P14 U1/U2 端到端，已于 12-04 补跑：
  RA-5.2 十题评分见 §2.1（7/10），结论与限制见
  [`../2026-12-04-实验缺漏补跑总账.md`](../2026-12-04-实验缺漏补跑总账.md)。
  P7 跨容器直连按 A.8 边界记 `NOT_APPLICABLE`（证据源为代理容器）。
- §2.1 的 12-04 产物生成于 commit `3033ec7` 之后；若后续改动被测代码，
  哈希不变但语义已变，须重新生成正本。
