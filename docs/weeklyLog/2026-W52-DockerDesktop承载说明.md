# W52 · Docker Desktop 承载说明与部署文档拆分（2026-12-25）

## 背景与边界

- 本机现已同时存在 WSL Docker Engine 与 Windows Docker Desktop；提升仓部署文档此前把 WSL 写成唯一前提。
- 按裁决：**只补说明、不改代码、不动历史证据**；现有辅助脚本与动态工具宿主的搬迁适配范围写清即可。

## 改动

- `deploy/README.md` 拆为入口页（两种承载方式、前置条件、同一时间只运行一套、启动六步 + 目录索引）；原有 §3–§7 完整移入两份章节文件，内容未删减：
  - `deploy/任务执行与证据.md`：§3 跑渗透任务、§4 本地测试、§5 取证据。
  - `deploy/重置与排错.md`：§6 重置/恢复/已知限制、§7 排错速查。
- 新增 `deploy/DockerDesktop适配说明.md`：
  - 核心栈（compose + Dockerfile + 容器内 extension）两种方式等价，批跑/取证脚本按方式 2 组织；
  - 逐项列明待适配点：`toolhost/container.ts:241` 的 `toDockerPath()` 无条件转 `/mnt/d/...`、`p15-e2e.mjs` 的 `WslDockerRunner`、三个批跑 `.sh` 的 WSL 文案与 `chmod 777`、路径示例；
  - 写明 Git Bash `MSYS_NO_PATHCONV=1`、代理日志位置、capability 命令、两仓 compose `name` 同为 `blitzspaher` 的容器名冲突；
  - 明确已验证（主仓 Desktop 栈 V1–V7）与本仓未验证边界，既有正本 `e264c39` 不重跑、不改写。

## 验证与状态

- 改动文档均 ≤200 行；`git diff --check` 干净；未改任何代码与既有证据正本。
- 全部改动留在工作区，未 `git add` / commit / push。
