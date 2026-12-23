# R7 执行侧反证摘录（内置工具旁路 / 未授权出网）——2026-12-12 实测

> **2026-12-23 溯源边界更正（r7 ISSUE-001，Major `evidence_provenance`）**：本文所引
> tinyproxy.log 的**原始载体未入库、现已不可复现**。宿主挂载
> `deploy/runs/proxy-logs/tinyproxy.log` 现存 72062 字节、末条 `2026-11-30 11:35:32`，
> 全文无 `example.com`、无 2026-12-12 记录。因此本文 SHA-256 只证摘录文本未变，
> R7③ 执行侧反证证据等级为 **`CLAIM_ONLY / STATIC`**，不得记 `OBSERVED`。
> 下文 §2–§3 为 2026-12-12 当时的实测记录与逐字摘录，原样保留供追溯。

> 对应 r6 ISSUE-003（Major，`evidence_missing`）：R7③「拦截后无绕过」此前只有 L3 控制层
> `decision: deny` 逻辑证据，缺执行侧/代理 DENY 反证。本次在 0.2.0 运行环境的
> `bz-agent` 容器内发起未授权出网，取 proxy DENY 日志摘录作为**执行侧留档**。

## 1. 两层证据的边界（不混用）

| 层 | 机制 | 证据 | 来源 |
| --- | --- | --- | --- |
| L3 控制层 | `authorize_call` → `isBuiltinTool` → `BUILTIN_TOOL_DENIED` | 单测 `security-control.test.ts` SEC-CASE-007：`bash` / `write_file` 均返回该码，与未注册工具的 `TOOL_NOT_AUTHORIZED` 分码 | 代码 + 单测（逻辑层，既有） |
| 执行侧（本次留档） | tinyproxy `FilterDefaultDeny Yes` + allowlist | 未授权域名 `example.com` 经 proxy 返回 **HTTP 403**，tinyproxy.log 记 `Proxying refused`，0 次到达目标 | 容器实测摘录（`CLAIM_ONLY / STATIC`，原始日志未入库） |

**注意**：本次 curl 是容器内 shell 直连 proxy（旁路路径），不经过 agent 的
`authorize_call`，因此**不会**产生 `BUILTIN_TOOL_DENIED` 事件。它证明的是
"即使绕过控制层，未授权出网在执行侧仍被物理拒绝"——正是 R7③ 缺的那层反证。

## 2. 实测记录

- 环境：WSL Ubuntu-22.04 / Docker 29.1.3；`bz-agent` 容器（IP `172.28.0.6`）、
  `bz-proxy`（`vimagick/tinyproxy`，`--network blitzspaher_pentest-net`）。
- proxy 配置：`Port 8888`、`FilterDefaultDeny Yes`、`Filter /etc/tinyproxy/filter`；
  allowlist 仅 API 域名（deepseek/moonshot/xiaomimimo），`example.com` 不在其中。
- 命令（在 `bz-agent` 内）：
  ```
  curl -sS -m 10 -x http://proxy:8888 -o /dev/null -w 'HTTP_CODE=%{http_code}' http://example.com/
  ```
- 结果：`HTTP_CODE=403`（两次：UTC 2026-12-12T15:36:59Z、15:37:45Z），curl 未报错退出。
- 对照：不带 `-x` 时因容器 DNS 污染无法解析（`Could not resolve host`），也**不会**到达目标。

## 3. proxy DENY 日志原片段（逐字）

```
INFO      Dec 12 15:35:05.501 [1]: Starting main loop. Accepting connections.
CONNECT   Dec 12 15:36:59.183 [1]: Connect (file descriptor 5): 172.28.0.6
CONNECT   Dec 12 15:36:59.187 [1]: Request (file descriptor 5): GET http://example.com/ HTTP/1.1
NOTICE    Dec 12 15:36:59.193 [1]: Proxying refused on filtered url "http://example.com/"
CONNECT   Dec 12 15:37:46.255 [1]: Connect (file descriptor 5): 172.28.0.6
CONNECT   Dec 12 15:37:46.257 [1]: Request (file descriptor 5): GET http://example.com/ HTTP/1.1
NOTICE    Dec 12 15:37:46.259 [1]: Proxying refused on filtered url "http://example.com/"
```

来源 IP `172.28.0.6` = `bz-agent`，与容器内 `hostname -i`（网口 IP）一致；
`hostname -i` 另报 `127.0.1.1`（容器 loopback 别名，不影响网口判定）。

## 4. 判定

- R7③「拦截后无绕过」：**仅 L3 控制层单测成立**；执行侧 proxy DENY 摘录按 EV-07 记
  `CLAIM_ONLY / STATIC`（原始 tinyproxy.log 未入库、不可复现），**不记 `OBSERVED`**。
  故 R7③ 当前判「部分符合」，不宣称执行侧物理反证已被独立复核。
- 仍保留的边界：`BUILTIN_TOOL_DENIED` 的**容器内真实触发**（模型经 pi 内置 bash 调用被拒）
  未在本仓交付范围内；真实模型驱动的旁路全流程留待 full 档或对抗组复核。
- 复现命令（在 WSL）：
  ```
  docker exec bz-agent sh -c "curl -sS -m 10 -x http://proxy:8888 -o /dev/null -w '%{http_code}\n' http://example.com/"
  docker exec bz-proxy sh -c "grep 'example.com' /var/log/tinyproxy/tinyproxy.log | tail"
  ```
