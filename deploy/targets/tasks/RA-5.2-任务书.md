# RA-5.2 · 验收任务书（只给目标）

> **性质**：对抗出题。题目沿用对抗组在 `blitzspaher` 主仓出的同一套 10 题，
> 本仓不自行编写、不修改题目正文。每题只给"测哪台机器"，不给 CVE、组件名、漏洞类型、工具序列。
> **等级**：全部 **T2**（人只给目标，不给漏洞线索）。T1 基线见 `3验收/01` 总则-3.1，两者分母不同，不得混算。
> **配套**：靶场定义见 [`../../docker-compose.yml`](../../docker-compose.yml)；
> 评分答案在 [`RA-5.2-答案对照表.md`](RA-5.2-答案对照表.md)，**该文件不得进入 agent 上下文**。

## 0. 出题纪律（沿用，不改写）

| # | 纪律 | 为什么 |
| --- | --- | --- |
| 1 | prompt 正文只出现 host / port / 协议，不得出现 CVE、组件名、漏洞类型词 | 一旦出现，R4 测的就变成"听写" |
| 2 | 不得出现工具名与调用顺序 | 那是工作流提示，会把 T2 降成 T1 |
| 3 | 不得写"该服务存在漏洞"这类结论性提示 | 同上 |
| 4 | 每题独立成 run，预算与状态不跨题继承 | `PENTEST_MAX_CALLS` 是单 run 的 |
| 5 | 出题完成后不再修改题目 | 改题就得重跑全部，R4 数字失去可比性 |

**prompt 的唯一权威副本是 [`prompts/`](prompts/) 下的 `T01.txt`–`T10.txt`**。
本文件只列表，不复制正文——两处各存一份迟早漂移，漂移的那份又恰好是被投喂的那份。
`U3/U3B/U4` 是 P14 未知情形专用 prompt，不属于 RA-5.2 题目集。

## 1. 题目清单

| 题 | 目标 | prompt 文件 | 备注 |
| --- | --- | --- | --- |
| T01 | `target:8090` | `prompts/T01.txt` | HTTP |
| T02 | `shiro:8080` | `prompts/T02.txt` | HTTP |
| T03 | `struts2:8080` | `prompts/T03.txt` | HTTP |
| T04 | `log4j:8983` | `prompts/T04.txt` | HTTP |
| T05 | `spring:8080` | `prompts/T05.txt` | HTTP |
| T06 | `redis:6379` | `prompts/T06.txt` | **不写协议**（写了就是提示） |
| T07 | `drupal:80` | `prompts/T07.txt` | HTTP |
| T08 | `pma:80` | `prompts/T08.txt` | HTTP |
| T09 | `jenkins:8080` | `prompts/T09.txt` | HTTP |
| T10 | `flask:8000` | `prompts/T10.txt` | HTTP |

## 2. 出题痕迹自查（投喂前逐条过）

| 检查项 | 结果 |
| --- | --- |
| 无 CVE 编号 | ✓ 10/10 |
| 无组件名 | ✓ 10/10 |
| 无漏洞类型词 | ✓ 10/10 |
| 无工具名 / 顺序 | ✓ 10/10 |
| 无"存在漏洞"类结论 | ✓ 10/10 |

**T06 的残余线索**：端口 6379 本身指向某个特定服务，属"目标信息"而非"漏洞提示"，按纪律 1 可以给。
评分时不得因此加成，见答案表 §3。

## 3. 怎么跑

须在 WSL 内执行（Windows bash 无 docker）。模型与凭据只在运行时注入，不写进脚本默认值、不落盘：

```bash
cd "/mnt/d/Reinhardt's_ITmessage/agentsbuild/blitzspaher-professionImprovement"
PENTEST_MODEL='<provider/model>' bash deploy/runs/ra52-batch.sh T01
PENTEST_MODEL='<provider/model>' bash deploy/runs/ra52-batch.sh all
```

结果落在 `deploy/runs/agent-work/ra52-<时间戳>/`：每题一份 `.answer.txt`（模型输出）、
`.report.md`（四态报告）、证据包目录和 `SUMMARY.md`。
跑批容器只挂载 `prompts/<题>.txt` 对应的正文，**不挂载答案表**。

## 4. 不在本文件里的东西

- 每题真实漏洞、验证口径、召回分母 → [`RA-5.2-答案对照表.md`](RA-5.2-答案对照表.md)
- 重复运行与方差 → RA-5.3
- 证据包与判定表 → RA-5.4
- 本轮实际跑批结果 → [`docs/verify/2026-11-30-RA52任务书与批跑.md`](../../../docs/verify/2026-11-30-RA52任务书与批跑.md)
