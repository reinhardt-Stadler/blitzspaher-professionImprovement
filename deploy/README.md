# deploy/ —— 本地部署与复核操作手册（入口）

> **用途**：给复核者与 AI 照此在本地部署、跑测试、取证据。命令均可直接复制执行。
> 架构原理见 [`../docs/7沙箱网络架构入门.md`](../docs/7沙箱网络架构入门.md)。

## 目录索引

| 文件 | 覆盖什么 | 什么时候看 |
| --- | --- | --- |
| `README.md`（本文） | 两种承载方式、前置条件、启动六步 | 第一次部署或切换引擎时 |
| [`DockerDesktop适配说明.md`](./DockerDesktop适配说明.md) | Desktop 与 WSL 差异、辅助脚本搬迁适配点、未验证边界 | 用 Docker Desktop 或打算搬批跑脚本时 |
| [`任务执行与证据.md`](./任务执行与证据.md) | §3 跑渗透任务、§4 本地测试、§5 取证据 | 起栈后要跑题、跑测试、查产物时 |
| [`重置与排错.md`](./重置与排错.md) | §6 重置/恢复/已知限制、§7 排错速查 | 靶场需重置、状态需回放、报错时 |

## 0. 先读这一条

- **本仓是 3 靶场版本**：`target`(fastjson:8090) / `shiro`(8080) / `struts2`(8080)。主仓 `blitzspaher` 的 14 服务拓扑不适用于本仓，照主仓文档起栈会起错拓扑。
- **容器名冲突**：两仓 compose 的 `name` 都是 `blitzspaher`，`bz-agent`、`bz-proxy`、`bz-target-fastjson` 等容器名重叠。**同一时间只运行一套栈**（无论 WSL/Desktop，还是主仓/本仓）。

## 1. 前置条件与承载方式

| 方式 | Docker 服务所在 | 适用终端 | 核对命令 |
| --- | --- | --- | --- |
| **方式 1：Windows + Docker Desktop** | Windows 宿主机（WSL2 后端），`context=desktop-linux` | PowerShell / cmd / Git Bash | `docker version` 有 Server 段 |
| **方式 2：WSL2 + Docker Engine** | WSL `Ubuntu-22.04` 内 | WSL 终端 | `wsl -d Ubuntu-22.04 -- docker version` |

其余前置：Node ≥ 22（本地跑实验脚本）；`docker images` 备齐 `vulhub/fastjson:1.2.45`、`vulhub/shiro:1.2.4`、`vulhub/struts2:2.3.30`、`vimagick/tinyproxy:latest`；一个模型 API Key（运行时注入，不写进任何文件）。

**基线 pi 版本**：容器内 `1.2.0`（Dockerfile 固定）；本机 1.5.0 仅作验证环境（UI / ToolLoadout API 不同，复核结果注明版本）。

**同一时间只运行一套**（`down` 只删容器与内网，不删镜像，不动 `deploy/runs/` 历史证据）：

```bash
# 看当前 docker 指向哪套（带 * 的是当前 context）
docker context ls
# 停 Windows 侧（切到方式 2 或切到主仓前）：
cd <REPO>/deploy && docker compose down
# 停 WSL 侧（在 Windows 终端里也能调用）：
wsl -d Ubuntu-22.04 -- bash -lc 'cd "/mnt/d/Reinhardt'"'"'s_ITmessage/agentsbuild/blitzspaher-professionImprovement/deploy" && docker compose down'
```

**方式 1 + Git Bash 必做**：`export MSYS_NO_PATHCONV=1`，否则 `/etc/shadow` 这类以 `/` 开头的参数会被改写成 Windows 路径。PowerShell / cmd / WSL 终端无此问题。

## 2. 启动（六步，按顺序）

`REPO` 指仓库根 `blitzspaher-professionImprovement/`：方式 1 用 Windows 路径，方式 2 用 `/mnt/d/...` 路径。以下 `docker` 命令在两种承载方式下语义一致。

**步骤 1 · 准备密钥**

```bash
cd <REPO>/deploy
cp .env.example .env
# 编辑 .env：把 DEEPSEEK_API_KEY=sk-xxxx 换成真实 key；其余保持默认
```

`.env` 已被 gitignore；模型标识不写进 `.env` 以外的文件。

**步骤 2 · 拉镜像**

```bash
docker pull vulhub/fastjson:1.2.45
docker pull vulhub/shiro:1.2.4
docker pull vulhub/struts2:2.3.30
docker pull vimagick/tinyproxy:latest
```

拉镜像超时：WSL 侧给 Docker daemon 配代理或加速器；Desktop 侧用 Settings → Resources → Proxies。Desktop 内存建议 ≥ 8 GB（本仓 3 靶场 + 双代理 + agent 约 2 GB）。

**步骤 3 · 准备构建上下文（不可跳过）**

```bash
node deploy/prepare-build.mjs
cd deploy && docker compose build agent
```

⚠️ 只 `docker compose up` 不执行这一步，会用旧镜像跑旧代码且**无任何报错**。脚本把 `src/pi-pentest/` 与 `deploy/knowledge/generated/` 拷进构建上下文（classic builder 不支持跨目录 COPY）；每次改源码都要重跑。

**步骤 4 · 起服务**

```bash
cd deploy
docker compose up -d
docker compose ps
```

期望 6 个容器：`bz-target-fastjson`、`bz-target-shiro`、`bz-target-struts2`、`bz-proxy`、`bz-proxy-intel`、`bz-agent`。若 `ps` 出现 10 个靶场，说明当前 context 里跑的是主仓那套同名栈，先按 §1 `down` 再起。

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

# 只读文件系统与 capability（Git Bash 先 export MSYS_NO_PATHCONV=1）
docker compose exec agent cat /etc/shadow; echo "退出码=$?"
# 期望: Permission denied
docker compose exec agent sh -c 'grep -E "^Cap(Eff|Prm)" /proc/self/status'
# 期望: 全 0
```

代理 ALLOW/DENY 在 `deploy/runs/proxy-logs/tinyproxy.log` 与 `deploy/runs/proxy-intel-logs/tinyproxy.log`，不在 `docker compose logs proxy`。

**步骤 6 · 确认 pi**

```bash
docker compose exec agent pi --version
# 期望: 1.2.0
```

起栈后继续：[`任务执行与证据.md`](./任务执行与证据.md)（§3–§5）；[`重置与排错.md`](./重置与排错.md)（§6–§7）。
