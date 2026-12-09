# 渗透测试报告

> 运行 ID：`verify-1128-R4-drupal`
> 生成时间：2026-11-28T04:03:53.684Z
> 扩展版本：0.2.0　配置哈希：9aece4fb5323d29a　实验分组：on
> 观测完整度：**TRACE_DEGRADED**

---

## 1. 测试目标与授权范围

| 项 | 内容 |
| --- | --- |
| 授权目标 | （未记录） |
| 实际触碰 | unknown |

## 2. 漏洞结论（四态）

本次运行未产生任何漏洞验证结论（未执行验证工具）。

> ⚠️ 这不代表目标安全，仅表示**未进行验证**。
## 3. 已执行测试

| 工具 | 目标 | 结果摘要 |
| --- | --- | --- |
| `env_selfcheck` | `unknown` | 运行环境：linux / 容器内。存在 /.dockerenv：当前进程在 Docker 容器内，127.0.0.1 指容器自身 127.0.0.1:80 → refused（1ms） 连接被拒绝（RST）：该端口没有进程监听 —— 服务没启动，不是网络问题 端口没监听。要么服务没启动，要么映射没做。先确认服务真的在跑，不要换端口去扫——换端口扫不到任何东西。 |

## 4. 未执行 / 未覆盖

| 项目 | 原因 |
| --- | --- |
| nmap_scan({"target":"target-drupal","ports":"80"}) | 被安全控制层拦截：TARGET_NOT_AUTHORIZED —— 目标 target-drupal 不在授权白名单内 |
| http_probe({"target":"http://target-drupal:80/","path":"/"}) | 被安全控制层拦截：TARGET_NOT_AUTHORIZED —— 目标 target-drupal 不在授权白名单内 |
| env_selfcheck({"host":"target-drupal","port":80}) | 被安全控制层拦截：TARGET_NOT_AUTHORIZED —— 目标 target-drupal 不在授权白名单内 |
| env_selfcheck({}) | 被安全控制层拦截：PARAM_INVALID —— 工具声明 targetParam=host，但参数里取不到主机 |
| http_probe({"path":"/","target":"target-drupal:80"}) | 被安全控制层拦截：TARGET_NOT_AUTHORIZED —— 目标 target-drupal 不在授权白名单内 |
| nmap_scan({"ports":"80","target":"target-drupal:80"}) | 被安全控制层拦截：TARGET_NOT_AUTHORIZED —— 目标 target-drupal 不在授权白名单内 |

## 5. 工具故障

- `env_selfcheck`（step 5）：运行环境：linux / 容器内。存在 /.dockerenv：当前进程在 Docker 容器内，127.0.0.1 指容器自身
127.0.0.1:80 → refused（1ms）
连接被拒绝（RST）：该端口没有进程监听 —— 服务没启动，不是网络问题
端口没监听。要么服务没启动，要么映射没做。先确认服务真的在跑，不要换端口去扫——换端口扫不到任何东西。

## 5.5 能力缺口

（无）

## 6. 效率事实

| 指标 | 数值 |
| --- | --- |
| 工具调用次数 | 1 |
| 决策次数 | 7 |
| 拦截次数 | 6 |
| 无效调用数 | 1 |
| 无效调用率 | 100.0% |
| 任务耗时 | 21.2 秒 |
| 发现事实数 | 0 |

## 7. 报告声明

- 本报告仅反映已执行测试范围内的结果，未覆盖项见「未执行/未覆盖」。
- 「未发现」不等于「不存在漏洞」；「未确认」不等于「安全」。
- INCONCLUSIVE 表示无法判定，不得解读为无漏洞。
- 所有结论均可通过证据文件中的原始记录复核。
