# Docker Desktop 承载与辅助脚本适配边界

> 配套 [`./README.md`](./README.md) §1。本文只说明运行环境的承载关系与待适配点，不改代码、不重跑历史证据。
> ADR-004 记录的是 WSL2 内 Docker Engine 的原始选型；Docker Desktop 是等价的运行环境承载，L5/L6 隔离机制与验收判据不变。

## 1. 结论

| 层 | Docker Desktop 能否承载 | 说明 |
| --- | --- | --- |
| Agent 本体（`docker-compose.yml` + `Dockerfile` + `src/pi-pentest/` 容器内部分） | **可以** | 全部挂载为相对路径（`.env`、`./runs/...`、`./proxy/...`），无 `/mnt/d`、`/home/wind` 依赖；容器名与 L5/L6 隔离机制相同 |
| 步骤 1–6 起栈与验证、方式 B 手工单次调用 | **可以** | 命令语义一致，仅需按 §2 处理终端差异 |
| 批跑 / 取证辅助脚本与动态工具执行宿主 | **需适配** | 见 §3；不参与容器内 pi extension 的启动与决策，不影响现有验收正本 |

## 2. 平台差异对照

| 项 | 方式 1：Windows + Docker Desktop | 方式 2：WSL2 + Docker Engine |
| --- | --- | --- |
| 当前 context | `desktop-linux` | 默认（`wsl -d Ubuntu-22.04 -- docker context ls`） |
| 终端 | PowerShell / cmd / Git Bash | WSL 终端 |
| Git Bash 路径转换 | 凡以 `/` 开头的参数先 `export MSYS_NO_PATHCONV=1`，否则 `/etc/shadow` 被改成 `D:/.../PortableGit/etc/shadow` | 不涉及 |
| 代理日志 | `deploy/runs/proxy-logs/tinyproxy.log`，不在 `docker compose logs proxy` | 同左 |
| 容器 capability 检查 | `sh -c 'grep -E "^Cap(Eff|Prm)" /proc/self/status'`（镜像无 `capsh`） | 同左 |
| 审计目录 `chmod 777` | Desktop 绑定挂载的 uid 映射与 WSL 不同，需实测确认容器可写 | 现行脚本已实测 |
| 两仓冲突 | 主仓与本仓 compose `name` 均为 `blitzspaher`，容器名重叠；切换前先 `docker compose down` | 同左 |

## 3. 搬迁适配清单（按影响排序）

### 3.1 运行时代码：`src/pi-pentest/src/toolhost/container.ts`

动态生成工具的执行宿主（P15 / RA-3.2 用），是唯一一处**运行时代码**写了 WSL 假设：

- `dockerPrefix()`（:63）：win32 下默认 `["wsl.exe","-u","root","docker"]`，已预留 `PENTEST_DOCKER_CMD` 覆盖；
- `toDockerPath()`（:77）：win32 下**无条件**把 `D:\...` 转成 `/mnt/d/...`。Desktop 原生 docker 需要 Windows 路径或 `/d/...`，只设 `PENTEST_DOCKER_CMD=docker` 不够，挂载会静默失败（容器不报错、挂载目录为空、生成工具找不到文件）；
- `wslShellQuote()`（:91）已按 `isWslPrefix()` 分支，原生 docker 路径天然正确。

所需改动：`:241` 的 `const hostDir = toDockerPath(dir);` 改为按 `isWslPrefix(this.prefix)` 分支（约 1 行）+ 1–2 条单测。**未改**，牵动 P15 / SEC-CASE-009 既有证据口径。

### 3.2 批跑脚本：`deploy/runs/p15-e2e.mjs`

- `WslDockerRunner`（:38–56）无条件 `spawn("wsl", ["-d", distro, "--", bin, ...])`；
- 结果 JSON（:183）写死 `docker: "wsl -d Ubuntu-22.04 -- docker"`。

所需改动：按 `PENTEST_DOCKER_CMD` 或 `docker context` 切换本地 runner 与 WSL runner，约 10–15 行；验收断言与产物结构不变。**未改**。

### 3.3 批跑 / 消融脚本：三个 `.sh`

| 文件 | 适配点 |
| --- | --- |
| `deploy/runs/ra52-batch.sh` | 头注释 `Usage (inside WSL)`；无 docker 时报错 `run this inside WSL`；`chmod 777` 审计目录（:28） |
| `deploy/runs/p14-unknown-batch.sh` | 同上（:6、:17、:34） |
| `deploy/runs/ablation-run.sh` | 头注释「WSL 内」；报错「须在 WSL 内执行」（:20）；`chmod 777`（:70） |

Git Bash 下还需 `export MSYS_NO_PATHCONV=1`。改动集中在提示文案与权限/路径处理，验收逻辑与产物路径不变。**未改**。

### 3.4 路径示例

`deploy/ra32-host-isolation.sh`（:20–21）、`deploy/labs/lab.sh`（:21）、
`deploy/targets/tasks/RA-5.2-任务书.md`（:53–56）写死 `/mnt/d/...` 与 inside WSL 示例；
方式 1 下换成 Windows 路径或 Git Bash 路径即可，不涉及逻辑。

## 4. 已验证与未验证边界

- **已验证（主仓 Desktop 栈，2026-12-25）**：`pentest-net internal=true`、靶场 `200`、公网被拒、模型 API `401`、只读 filesystem `Permission denied`、`uid=10001` + CapEff/CapPrm 全 `0`；`bash -n` 与 `docker compose config --quiet` 通过。
- **本仓未验证**：3 靶场栈在 Desktop 下的实跑、三个批跑脚本、`p15-e2e.mjs`、动态工具宿主 `toDockerPath()` 切换后的 Desktop 挂载。当前 Desktop 上跑的是主仓 14 服务栈，切换前须先 `docker compose down`。
- **历史证据**：现有测试正本 `e264c39`（1275/40）、R/P 场景与 C 约束证据均基于方式 2 口径；本说明不重跑、不改写任何既有正本。

## 5. 切换检查清单

1. `docker context ls` 确认当前指向；
2. 停掉正在运行的那一套（Windows 侧或 WSL 侧，`docker compose down`）；
3. 在目标终端执行 `deploy/README.md` §2 六步，核对 `docker compose ps` 只有 6 个容器；
4. 证据按 `deploy/runs/agent-audit/<runId>/` 归集，不要两套栈同时写同一目录。
