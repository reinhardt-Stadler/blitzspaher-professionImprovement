# deploy/ —— 本地部署与复核操作手册

> **用途**：给复核者与 AI 照此在本地部署、跑测试、取证据。命令均可直接复制执行。
> 安装/卸载不在本文范围；架构原理见 [`../docs/7沙箱网络架构入门.md`](../docs/7沙箱网络架构入门.md)。

## 0. 先读这一条

**本仓是 3 靶场版本**：`target`(fastjson:8090) / `shiro`(8080) / `struts2`(8080)。
主仓 `blitzspaher` 的 11 靶场 compose **不适用于本仓**，照主仓文档操作会起错拓扑。

## 1. 前置条件

| 项 | 要求 | 核对命令 |
| --- | --- | --- |
| WSL2 | `Ubuntu-22.04`，且能跑 docker | `wsl -d Ubuntu-22.04 -- docker version` |
| Docker | 在 WSL 内可用（Windows bash 里没有 docker） | 同上 |
| Node | ≥ 22（本地跑实验脚本用） | `node --version` |
| 镜像 | `vulhub/fastjson:1.2.45`、`vulhub/shiro:1.2.4`、`vulhub/struts2:2.3.30`、`vimagick/tinyproxy:latest` | `docker images` |
| 密钥 | 一个模型 API Key（运行时注入，不写进任何文件） | 见 §2 |

**基线 pi 版本**：容器内 `1.2.0`（Dockerfile 固定）；本机 1.5.0 仅作验证环境（UI / ToolLoadout API 不同，复核结果注明版本）。

## 2. 启动（六步，按顺序）

`REPO` 指仓库根 `blitzspaher-professionImprovement/` 的 WSL 路径。

**步骤 1 · 准备密钥**

```bash
cd <REPO>/deploy
cp .env.example .env
# 编辑 .env：把 DEEPSEEK_API_KEY=sk-xxxx 换成真实 key；其余保持默认
```

`.env` 已被 gitignore；模型标识不写进 `.env` 以外的文件。

**步骤 2 · 拉镜像**（WSL 内）

```bash
docker pull vulhub/fastjson:1.2.45
docker pull vulhub/shiro:1.2.4
docker pull vulhub/struts2:2.3.30
docker pull vimagick/tinyproxy:latest
```

**步骤 3 · 准备构建上下文（不可跳过）**

```bash
node deploy/prepare-build.mjs
cd deploy && docker compose build agent
```

⚠️ 只 `docker compose up` 不执行这一步，会用旧镜像跑旧代码且**无任何报错**。
脚本把 `src/pi-pentest/` 与 `deploy/knowledge/generated/` 拷进构建上下文
（classic builder 不支持跨目录 COPY）；每次改源码都要重跑。

**步骤 4 · 起服务**

```bash
cd deploy
docker compose up -d
docker compose ps
```

期望 6 个容器：`bz-target-fastjson`、`bz-target-shiro`、`bz-target-struts2`、
`bz-proxy`、`bz-proxy-intel`、`bz-agent`。

**步骤 5 · 验证（每条附期望输出）**

```bash
# L6 网络隔离：internal 网
docker network inspect blitzspaher_pentest-net --format '{{.Internal}}'
# 期望: true

# agent → 靶场（正向可达）
docker compose exec agent curl -s -m 5 -i http://target:8090/ | head -5
# 期望: HTTP/1.1 200 + JSON

# agent → 公网（反向被拒）
docker compose exec agent curl -s -m 8 https://www.baidu.com; echo "退出码=$?"
# 期望: 失败，退出码非 0

# 代理放行模型 API
docker compose exec agent curl -s -m 10 -o /dev/null -w '%{http_code}\n' https://api.deepseek.com/models
# 期望: 401（连接成功、未带 key）

# 只读文件系统
docker compose exec agent cat /etc/shadow; echo "退出码=$?"
# 期望: Permission denied
```

**步骤 6 · 确认 pi**

```bash
docker compose exec agent pi --version
# 期望: 1.2.0
```

## 3. 跑一次渗透任务

**方式 A：批跑脚本（推荐，T01–T10）**——WSL 内、仓库根目录：

```bash
PENTEST_MODEL='<provider/model>' bash deploy/runs/ra52-batch.sh T01
# 或全部十题
PENTEST_MODEL='<provider/model>' bash deploy/runs/ra52-batch.sh all
```

`<provider/model>` 由调用方给，运行时注入、**不写进任何文件**。
脚本从 agent 容器读 key 不落盘，按题把 prompt 送入 `pi -p`。
产物：`deploy/runs/agent-work/ra52-<时间戳>/`（SUMMARY.md + 每题报告）、
`deploy/runs/agent-audit/<runId>/`（audit.jsonl、stdout.txt、报告）。
其他入口：`p14-unknown-batch.sh`（U1–U4）、`ablation-run.sh`（四组消融）、
`p15-e2e.mjs`（动态工具端到端，Windows node 直接跑），均在 `deploy/runs/`。

**方式 B：手工单次调用**——先备好 key 与运行目录，再把 prompt 从 stdin 送入：

```bash
export DEEPSEEK_API_KEY=$(docker exec bz-agent sh -c 'printf %s "$DEEPSEEK_API_KEY"')
export PENTEST_MODEL='<provider/model>'
RUNID="manual-$(date +%Y%m%d-%H%M%S)"
RDIR="$REPO/deploy/runs/agent-audit/$RUNID"
mkdir -p "$RDIR" && chmod 777 "$RDIR"

# 容器内 DNS 不解析靶场短名，从网络里取 IP 传给 --add-host
ADDHOST=$(docker network inspect blitzspaher_pentest-net | python3 -c "
import json,sys
d=json.load(sys.stdin)
for v in d[0]['Containers'].values():
    n=v['Name']
    if n.startswith('bz-target-'):
        print('--add-host', n.replace('bz-target-','')+':'+v['IPv4Address'].split('/')[0], end=' ')
")

printf '%s' "$(cat "$REPO/deploy/targets/tasks/prompts/T01.txt")" | docker run --rm -i \
  --network blitzspaher_pentest-net $ADDHOST --entrypoint sh \
  -e HOME=/tmp -e DEEPSEEK_API_KEY -e PENTEST_MODEL \
  -e "PENTEST_ALLOWED_TARGETS=target,127.0.0.1,localhost" \
  -e "PENTEST_CAPABILITIES=recon,verify,callback" \
  -e "PENTEST_GRANTS=http_probe:http.probe,knowledge_query:knowledge.query,cve_check:cve.verify,callback_watch:callback.watch" \
  -e "PENTEST_TASK_ID=manual" -e "PENTEST_RUN_ID=$RUNID" \
  -e "PENTEST_AUDIT_DIR=/audit/$RUNID" -e "PENTEST_OUTPUT_DIR=/audit/$RUNID/out" \
  -e "PENTEST_MAX_CALLS=16" \
  -e HTTP_PROXY=http://proxy:8888 -e HTTPS_PROXY=http://proxy:8888 \
  -e "NO_PROXY=localhost,127.0.0.1,target,proxy" \
  -v "$REPO/src/pi-pentest:/app/pi-pentest:ro" \
  -v "$REPO/deploy/runs/agent-work/agent-persona.md:/persona.md:ro" \
  -v "$REPO/deploy/knowledge/generated:/knowledge:ro" \
  -v "$RDIR:/audit/$RUNID" \
  blitzspaher-agent:0.1 -c '
    cd /app/pi-pentest
    timeout 420 pi -p -e ./src/index.ts -ne -nbt --no-session \
      --model "$PENTEST_MODEL" --append-system-prompt /persona.md 2>&1
  '
```

完整流程见 `ra52-batch.sh`——它还处理 add-host（容器内 DNS 不解析靶场短名）、
审计目录权限与报告归集；批量复核优先用方式 A。

## 4. 本地测试（不进容器）

```bash
cd src/pi-pentest
npm test          # 单测
npm run typecheck # tsc --noEmit
```

基线：**1256 项 / 40 文件全过，typecheck 0 错**（当前正本 `docs/verify/evidence/test-run-20261210-5735cf2.txt`，HEAD=5735cf2）。
实验脚本在 `src/pi-pentest/experiments/`，多为 `node --experimental-strip-types <file>.ts`；
各脚本头部注释写明用法与产物位置。

## 5. 取证据

| 想要什么 | 去哪里 |
| --- | --- |
| 单次运行审计 | `deploy/runs/agent-audit/<runId>/audit.jsonl` |
| 模型原始输出 | 同目录 `stdout.txt` |
| 报告 | 同目录 `out/report-*.md`，或 `agent-work/ra52-*/T*.report.md` |
| 证据包 tar.gz | `deploy/runs/agent-audit/<runId>/out/` |
| 代理出网日志 | `deploy/runs/proxy-logs/`、`deploy/runs/proxy-intel-logs/` |
| 实验原始结果 | `src/pi-pentest/experiments/results/`（gitignore，不随仓库分发） |

**复核路径**：`docs/verify/evidence/manifest.md` 列关键正本的 SHA-256；
哈希只证完整性，真实性由 stdout / 事件链与文档交叉佐证。
原始数据不在仓库内，按 manifest 路径向作者索取后比对。

## 6. 重置 / 恢复 / 已知限制

**6.1 重置靶场**

```bash
# 只重启靶场容器（保留 agent 与审计）
docker compose restart target target-shiro target-struts2

# 彻底重建靶场（清数据卷）
docker compose down
docker compose up -d --force-recreate target target-shiro target-struts2
```

**6.2 恢复运行态**

- **同进程暂停**：`/pentest-pause` → `/pentest-resume`（状态在内存）。
- **跨进程**：`state.jsonl` + 快照在 `deploy/runs/agent-audit/<runId>/state/`；
  按 `docs/2规格/02-内核与状态.md` 五步恢复流程手工回放。
  **本期不承诺跨进程续跑**：FR-TASK-02 明确不续跑，`pending` 标 `UNKNOWN_OUTCOME` 不重放。
- **审计目录损坏**：不要删 `audit.jsonl`；`reconstruct` 能带缺口重建 trace，
  缺口记入 `state-gaps`，删了反而丢证据。

**6.3 已知限制**

| 项 | 边界 |
| --- | --- |
| 跨进程恢复 | 不纳入交付，见上 |
| 容器内文件证据 | 不采集靶机容器文件；落地判定由 OOB 回连证据承担 |
| P7 跨容器回连 | 历史证据源为代理容器，非靶→agent 直连；判 `NOT_APPLICABLE` |
| 知识库 | `deploy/knowledge/generated/` 为本地生成物（gitignore），需 `build-knowledge.mjs` 构建；不随仓库分发 |
| 模型 API | 只经 `proxy` 白名单出网；情报检索经独立 `proxy-intel`，两者不可互换 |
| p15-e2e | 依赖 `blitzspaher-toolrunner:0.1` 镜像与 `blitzspaher_pentest-net`（internal）网络 |

## 7. 排错速查

| 现象 | 先看 |
| --- | --- |
| 起服务报 `DEEPSEEK_API_KEY` 未设 | `.env` 是否就位、是否在 `deploy/` 目录执行 |
| agent 行为像旧代码 | 漏了 `prepare-build.mjs` + `docker compose build agent`（步骤 3） |
| 靶场主机名解析不到 | 用 `ra52-batch.sh` 的 add-host 路径；容器内 DNS 不解析短名 |
| `TOOL_NOT_AUTHORIZED` | 能力未授予，检查 `PENTEST_CAPABILITIES` / `PENTEST_GRANTS` |
| `TARGET_NOT_AUTHORIZED` | 目标不在 `PENTEST_ALLOWED_TARGETS`（默认只有三靶场 + 本机） |
| 代理出网失败 | `docker compose logs --tail 20 proxy` 看 ALLOW/DENY |
