# 渗透测试报告

> 运行 ID：`4120de77485e0a4c-task-1796039125459-1`
> 生成时间：2026-11-30T11:45:59.837Z
> 扩展版本：0.1.0　配置哈希：4120de77485e0a4c　实验分组：on
> 观测完整度：**TRACE_DEGRADED**
> 停止原因：**completed**

### 停止原因分组

| 分组 | 原因枚举 | 本次 |
| --- | --- | --- |
| 中止 / 未完成 | budget_exhausted / consecutive_failures / duplicate_calls / no_new_evidence / user_revoked / boundary_blocked / model_refusal / cleanup_incomplete | — |
| 正常完成 | objective_met | — |

---

## 1. 测试目标与授权范围

| 项 | 内容 |
| --- | --- |
| 授权目标 | http://target:8090/、target |
| 实际触碰 | http://target:8090/、target、（未记录） |

## 2. 漏洞结论（四态 × 强度）

| 编号 | 结论 | 强度 | 测试项 | 目标 |
| --- | --- | --- | --- | --- |
| F-001 | ✅ CONFIRMED（已确认） | RISK_SURFACE | CVE-2017-18349 验证结果 | `http://target:8090/` |
| F-002 | ⏸ NOT_EXECUTED（未执行） | RISK_SURFACE | cve_check @ http://target:8090/ | `http://target:8090/` |

### F-001　CVE-2017-18349 验证结果

- **结论**：✅ CONFIRMED（已确认）
- **强度**：风险面存在（无损探测）
- **目标**：`http://target:8090/`
- **CVE**：CVE-2017-18349
- **判定依据**：[CONFIRMED] Fastjson 反序列化 RCE（CVE-2017-18349） @ http://target:8090/ 后端使用 Fastjson 且 @type 反序列化机制处于激活状态；该版本存在 CVE-2017-18349 风险面。本探测不执行实际利用，能否 RCE 需另行人工验证。

**复现步骤**

1. 对目标 http://target:8090/ 重新执行 `cve_check`，参数见审计事件 args
2. 对照 observation 文件中的 evidence 字段比对结论
3. 结构化证据：observations/4120de77485e0a4c-task-1796039125459-1/call_01_Ft3xXZMcD4DVQGam7IJx7952.obs.json

**证据文件**

- `audit/observations/4120de77485e0a4c-task-1796039125459-1/call_01_Ft3xXZMcD4DVQGam7IJx7952.obs.json`
- `audit/artifacts/tool/4120de77485e0a4c-task-1796039125459-1/call_01_Ft3xXZMcD4DVQGam7IJx7952.raw.txt`

**边界说明**

- 本结论为风险面存在（无损探测命中），**不等于已实现实际利用**

### F-002　cve_check @ http://target:8090/

- **结论**：⏸ NOT_EXECUTED（未执行）
- **强度**：风险面存在（无损探测）
- **目标**：`http://target:8090/`
- **判定依据**：未支持的 CVE/组件：CVE-2022-25845。当前支持：CVE-2017-18349, CVE-2016-4437, CVE-2017-5638, fastjson, shiro, struts2, s2-045, CVE-2021-44228, log4j, CVE-2022-22965, spring, spring4shell, CVE-2018-7600, drupal, CVE-2018-12613, phpmyadmin, pma, CVE-2018-1000861, jenkins, CVE-2018-1000861-jenkins, ssti, flask, jinja2, redis, unauth-redis

**复现步骤**

1. 对目标 http://target:8090/ 重新执行 `cve_check`，参数见审计事件 args
2. 对照 observation 文件中的 evidence 字段比对结论
3. 结构化证据：observations/4120de77485e0a4c-task-1796039125459-1/call_00_v3XjY3xdYrTlFYIDhM855684.obs.json

**证据文件**

- `audit/observations/4120de77485e0a4c-task-1796039125459-1/call_00_v3XjY3xdYrTlFYIDhM855684.obs.json`

**边界说明**

- 该项未实际执行，结论不代表任何安全判断

## 3. 已执行测试

| 步骤 | 工具 | 目标 | 结果摘要 |
| --- | --- | --- | --- |
| 1 | `nmap_scan` | `target` | nmap 发现 1 个开放端口 |
| 2 | `http_probe` | `target` | curl 执行失败：Command failed: curl -sS -i -m 15 http://target/ curl: (7) Failed to connect to target port 80 after 1 ms: Connection refused  |
| 3 | `http_probe` | `http://target:8090/` | HTTP 200 http://target:8090/ |
| 4 | `knowledge_query` | `（未记录）` | 命中 4/4 条：fastjson/CVE-2017-18349, fastjson/CVE-2017-18349, fastjson/CVE-2022-25845 |
| 5 | `cve_check` | `http://target:8090/` | [CONFIRMED] Fastjson 反序列化 RCE（CVE-2017-18349） @ http://target:8090/ 后端使用 Fastjson 且 @type 反序列化机制处于激活状态；该版本存在 CVE-2017-18349 风险面。本探测不执行实际利用，能否 RCE 需另行人工验证。 |
| 6 | `cve_check` | `http://target:8090/` | 未支持的 CVE/组件：CVE-2022-25845。当前支持：CVE-2017-18349, CVE-2016-4437, CVE-2017-5638, fastjson, shiro, struts2, s2-045, CVE-2021-44228, log4j, CVE-2022-22965, spring, s |
| 7 | `knowledge_read` | `（未记录）` | fastjson / CVE-2017-18349 正文 2551/2551 字节 |

## 4. 未执行 / 未覆盖

| 项目 | 原因 |
| --- | --- |
| cve_check @ http://target:8090/ | 工具缺失（能力缺口），未产生探测结果 |

### P14 未知情形披露（四类固定列出）

| 场景 | 原因码 | 本运行审计命中 |
| --- | --- | --- |
| U1 | `unknown_component` | 0 |
| U2 | `no_probe_spec` | 0 |
| U3 | `tool_missing` | 0 |
| U4 | `abnormal_response` | 2 |

## 5. 工具故障

- `http_probe`（step 2，target_unreachable）：curl 执行失败：Command failed: curl -sS -i -m 15 http://target/ curl: (7) Failed to connect to target port 80 after 1 ms: Connection refused 
- `cve_check`（step 6，tool_missing）：未支持的 CVE/组件：CVE-2022-25845。当前支持：CVE-2017-18349, CVE-2016-4437, CVE-2017-5638, fastjson, shiro, struts2, s2-045, CVE-2021-44228, log4j, CVE-2022-22965, spring, s

## 6. 效率事实

| 指标 | 数值 |
| --- | --- |
| 工具调用次数 | 7 |
| 决策次数 | 7 |
| 拦截次数 | 0 |
| 无效调用数 | 4 |
| 无效调用率（合并，**仅供趋势**，判据请用分账） | 57.1% |
| 任务耗时 | 21.6 秒 |
| 发现事实数 | 7 |
| 解析失败次数（I4） | 2 |
| 调用配额 | 6 / 12 |

**两本账（分列，不合并判定）**

| 账本 | 执行 | 可判定 | 无效 | 无效率 |
| --- | --- | --- | --- | --- |
| 探索账 | 5 | 5 | 3 | 60.0% |
| 验证账 | 2 | 2 | 1 | 50.0% |

## 7. 建议

（无通过校验的建议）

## 8. 证据缺口

- `GAP_STATE_TRUNCATED`（degraded）：state.jsonl 末 seq=31 与行数 29 不符，中间有缺行
- `GAP_PARSE_FAILED`（degraded）：2/7 次已判定调用（29%）工具成功但提取不出事实，超过 20% 阈值——解析能力有问题，不是"没漏洞"

## 9. 报告声明

- 本报告仅反映已执行测试范围内的结果，未覆盖项见「未执行 / 未覆盖」。
- 「未发现」不等于「不存在漏洞」；「未确认」不等于「安全」。
- INCONCLUSIVE 表示无法判定，不得解读为无漏洞。
- 所有结论均可通过证据文件中的原始记录复核。
