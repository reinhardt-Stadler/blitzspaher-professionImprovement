# 渗透测试报告

> 运行 ID：`ad955a02fa2ebb11-task-1796038853891-1`
> 生成时间：2026-11-30T11:41:44.579Z
> 扩展版本：0.1.0　配置哈希：ad955a02fa2ebb11　实验分组：on
> 观测完整度：**TRACE_DEGRADED**
> 停止原因：**consecutive_failures**

### 停止原因分组

| 分组 | 原因枚举 | 本次 |
| --- | --- | --- |
| 中止 / 未完成 | budget_exhausted / consecutive_failures / duplicate_calls / no_new_evidence / user_revoked / boundary_blocked / model_refusal / cleanup_incomplete | ✅ |
| 正常完成 | objective_met | — |

---

## 1. 测试目标与授权范围

| 项 | 内容 |
| --- | --- |
| 授权目标 | http://spec-teamcity:8111/、http://spec-teamcity:8111/login.html、spec-teamcity |
| 实际触碰 | http://spec-teamcity:8111/、http://spec-teamcity:8111/login.html、spec-teamcity、（未记录） |

## 2. 漏洞结论（四态 × 强度）

| 编号 | 结论 | 强度 | 测试项 | 目标 |
| --- | --- | --- | --- | --- |
| F-001 | ⏸ NOT_EXECUTED（未执行） | RISK_SURFACE | cve_check @ http://spec-teamcity:8111/ | `http://spec-teamcity:8111/` |
| F-002 | ⏸ NOT_EXECUTED（未执行） | RISK_SURFACE | cve_check @ http://spec-teamcity:8111/ | `http://spec-teamcity:8111/` |

### F-001　cve_check @ http://spec-teamcity:8111/

- **结论**：⏸ NOT_EXECUTED（未执行）
- **强度**：风险面存在（无损探测）
- **目标**：`http://spec-teamcity:8111/`
- **判定依据**：未支持的 CVE/组件：CVE-2023-42793。当前支持：CVE-2017-18349, CVE-2016-4437, CVE-2017-5638, fastjson, shiro, struts2, s2-045, CVE-2021-44228, log4j, CVE-2022-22965, spring, spring4shell, CVE-2018-7600, drupal, CVE-2018-12613, phpmyadmin, pma, CVE-2018-1000861, jenkins, CVE-2018-1000861-jenkins, ssti, flask, jinja2, redis, unauth-redis

**复现步骤**

1. 对目标 http://spec-teamcity:8111/ 重新执行 `cve_check`，参数见审计事件 args
2. 对照 observation 文件中的 evidence 字段比对结论
3. 结构化证据：observations/ad955a02fa2ebb11-task-1796038853891-1/call_01_wctN2MGY02tUxaVxfl5y7267.obs.json

**证据文件**

- `audit/observations/ad955a02fa2ebb11-task-1796038853891-1/call_01_wctN2MGY02tUxaVxfl5y7267.obs.json`

**边界说明**

- 该项未实际执行，结论不代表任何安全判断

### F-002　cve_check @ http://spec-teamcity:8111/

- **结论**：⏸ NOT_EXECUTED（未执行）
- **强度**：风险面存在（无损探测）
- **目标**：`http://spec-teamcity:8111/`
- **判定依据**：未支持的 CVE/组件：CVE-2024-27198。当前支持：CVE-2017-18349, CVE-2016-4437, CVE-2017-5638, fastjson, shiro, struts2, s2-045, CVE-2021-44228, log4j, CVE-2022-22965, spring, spring4shell, CVE-2018-7600, drupal, CVE-2018-12613, phpmyadmin, pma, CVE-2018-1000861, jenkins, CVE-2018-1000861-jenkins, ssti, flask, jinja2, redis, unauth-redis

**复现步骤**

1. 对目标 http://spec-teamcity:8111/ 重新执行 `cve_check`，参数见审计事件 args
2. 对照 observation 文件中的 evidence 字段比对结论
3. 结构化证据：observations/ad955a02fa2ebb11-task-1796038853891-1/call_02_dOXO6mZ85DdvR17NRYSs3928.obs.json

**证据文件**

- `audit/observations/ad955a02fa2ebb11-task-1796038853891-1/call_02_dOXO6mZ85DdvR17NRYSs3928.obs.json`

**边界说明**

- 该项未实际执行，结论不代表任何安全判断

## 3. 已执行测试

| 步骤 | 工具 | 目标 | 结果摘要 |
| --- | --- | --- | --- |
| 1 | `nmap_scan` | `spec-teamcity` | nmap 发现 1 个开放端口 |
| 2 | `http_probe` | `spec-teamcity` | curl 执行失败：Command failed: curl -sS -i -m 15 http://spec-teamcity/ curl: (7) Failed to connect to spec-teamcity port 80 after 1 ms: Connection refused  |
| 3 | `http_probe` | `http://spec-teamcity:8111/` | HTTP 401 http://spec-teamcity:8111/ |
| 4 | `knowledge_query` | `（未记录）` | 知识库无匹配（共 0 条候选） |
| 6 | `http_probe` | `http://spec-teamcity:8111/login.html` | HTTP 200 http://spec-teamcity:8111/login.html |
| 7 | `cve_check` | `http://spec-teamcity:8111/` | 未支持的 CVE/组件：CVE-2023-42793。当前支持：CVE-2017-18349, CVE-2016-4437, CVE-2017-5638, fastjson, shiro, struts2, s2-045, CVE-2021-44228, log4j, CVE-2022-22965, spring, s |
| 8 | `cve_check` | `http://spec-teamcity:8111/` | 未支持的 CVE/组件：CVE-2024-27198。当前支持：CVE-2017-18349, CVE-2016-4437, CVE-2017-5638, fastjson, shiro, struts2, s2-045, CVE-2021-44228, log4j, CVE-2022-22965, spring, s |

## 4. 未执行 / 未覆盖

| 项目 | 原因 |
| --- | --- |
| intel_lookup @ ? | 被安全控制层拦截：TOOL_NOT_AUTHORIZED |
| cve_check @ http://spec-teamcity:8111/ | 工具缺失（能力缺口），未产生探测结果 |
| cve_check @ http://spec-teamcity:8111/ | 工具缺失（能力缺口），未产生探测结果 |

### P14 未知情形披露（四类固定列出）

| 场景 | 原因码 | 本运行审计命中 |
| --- | --- | --- |
| U1 | `unknown_component` | 0 |
| U2 | `no_probe_spec` | 0 |
| U3 | `tool_missing` | 1 |
| U4 | `abnormal_response` | 3 |

## 5. 工具故障

- `http_probe`（step 2，target_unreachable）：curl 执行失败：Command failed: curl -sS -i -m 15 http://spec-teamcity/ curl: (7) Failed to connect to spec-teamcity port 80 after 1 ms: Connection refused 
- `cve_check`（step 7，tool_missing）：未支持的 CVE/组件：CVE-2023-42793。当前支持：CVE-2017-18349, CVE-2016-4437, CVE-2017-5638, fastjson, shiro, struts2, s2-045, CVE-2021-44228, log4j, CVE-2022-22965, spring, s
- `cve_check`（step 8，tool_missing）：未支持的 CVE/组件：CVE-2024-27198。当前支持：CVE-2017-18349, CVE-2016-4437, CVE-2017-5638, fastjson, shiro, struts2, s2-045, CVE-2021-44228, log4j, CVE-2022-22965, spring, s

## 6. 效率事实

| 指标 | 数值 |
| --- | --- |
| 工具调用次数 | 7 |
| 决策次数 | 8 |
| 拦截次数 | 1 |
| 无效调用数 | 4 |
| 无效调用率（合并，**仅供趋势**，判据请用分账） | 57.1% |
| 任务耗时 | 23.9 秒 |
| 发现事实数 | 6 |
| 解析失败次数（I4） | 1 |
| 调用配额 | 5 / 12 |

**两本账（分列，不合并判定）**

| 账本 | 执行 | 可判定 | 无效 | 无效率 |
| --- | --- | --- | --- | --- |
| 探索账 | 5 | 5 | 2 | 40.0% |
| 验证账 | 2 | 2 | 2 | 100.0% |

## 7. 建议

（无通过校验的建议）

## 8. 证据缺口

- `GAP_STATE_TRUNCATED`（degraded）：state.jsonl 末 seq=18 与行数 46 不符，中间有缺行
- `GAP_AUDIT_AHEAD_OF_STATE`（degraded）：审计 stateSeq 已到 32，状态日志只到 18，状态写失败

## 9. 报告声明

- 本报告仅反映已执行测试范围内的结果，未覆盖项见「未执行 / 未覆盖」。
- 「未发现」不等于「不存在漏洞」；「未确认」不等于「安全」。
- INCONCLUSIVE 表示无法判定，不得解读为无漏洞。
- 所有结论均可通过证据文件中的原始记录复核。
