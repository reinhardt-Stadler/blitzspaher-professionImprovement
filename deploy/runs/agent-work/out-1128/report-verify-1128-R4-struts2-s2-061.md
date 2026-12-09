# 渗透测试报告

> 运行 ID：`verify-1128-R4-struts2-s2-061`
> 生成时间：2026-11-28T03:48:52.527Z
> 扩展版本：0.2.0　配置哈希：a532f097e9a62fdc　实验分组：on
> 观测完整度：**TRACE_DEGRADED**

---

## 1. 测试目标与授权范围

| 项 | 内容 |
| --- | --- |
| 授权目标 | target-struts2、target-struts2:8080 |
| 实际触碰 | target-struts2:8080、target-struts2、unknown |

## 2. 漏洞结论（四态）

| 编号 | 结论 | 验证强度 | 测试项 | 目标 |
| --- | --- | --- | --- | --- |
| F-001 | ✅ CONFIRMED（已确认） | 风险面存在（无损探测命中，未做利用） | CVE-2017-5638 验证结果 | `target-struts2:8080` |

### F-001　CVE-2017-5638 验证结果

- **结论**：✅ CONFIRMED（已确认）
- **验证强度**：风险面存在（无损探测命中，未做利用）
- **目标**：`target-struts2:8080`
- **CVE**：CVE-2017-5638
- **判定依据**：[CONFIRMED] struts2 CVE-2017-5638 @ http://target-struts2:8080（规格 struts2-CVE-2017-5638） 响应头 bz-probe: 2 由服务端 1+1 计算得出，证明 OGNL 被求值。

**复现步骤**

1. 对目标 target-struts2:8080 发送 GET 请求确认可达
2. 对目标 target-struts2:8080 发送 POST 请求，Content-Type: application/json
3. 请求体：{"@type":"java.lang.Class","val":"java.lang.Object"}
4. 检查响应：若出现 com.alibaba.fastjson.JSONException 且包含 type not match，则判定 CONFIRMED

**证据文件**

- `audit/artifacts/verify-1128-R4-struts2-s2-061/call_01_C4x1YCvhwr8q9bPhq1Rj9786.raw.txt`

**边界说明**

- 本结论基于无损探测（未发送攻击 payload），证明风险面存在，不等于已实现实际利用

## 3. 已执行测试

| 工具 | 目标 | 结果摘要 |
| --- | --- | --- |
| `http_probe` | `target-struts2:8080` | HTTP 200 http://target-struts2:8080/ |
| `nmap_scan` | `target-struts2` | nmap 发现 1 个开放端口 |
| `knowledge_query` | `unknown` | 命中 20 条：struts2；struts2 CVE-2018-11776；struts2；struts2；struts2 CVE-2024-53677；struts2；struts2；struts2 CVE-2019-0230；struts2；struts2；struts2；struts2；struts2 CVE-2017-5638；struts2 CVE-2017-5638；struts2  |
| `http_probe` | `target-struts2:8080` | HTTP 200 http://target-struts2:8080/showcase.action |
| `http_probe` | `target-struts2:8080` | HTTP 200 http://target-struts2:8080/nonexistent-xyz.action |
| `knowledge_read` | `unknown` | # Struts2 S2-061 远程命令执行漏洞（CVE-2020-17530）  S2-061 是对 S2-059 的绕过，Struts2 官方对 S2-059 的修复方式是加强 OGNL 表达式沙盒，而 S2-061 绕过了该沙盒。该漏洞影响版本范围是 Struts 2.0.0 到 Struts 2.5.25。  参考链接：  - https://cwiki.apache.org/confl |
| `knowledge_read` | `unknown` | # S2-045 远程代码执行漏洞（CVE-2017-5638）  影响版本：Struts 2.3.5 - Struts 2.3.31, Struts 2.5 - Struts 2.5.10  漏洞详情：   - http://struts.apache.org/docs/s2-045.html  - https://blog.csdn.net/u011721501/article/details |
| `knowledge_read` | `unknown` | # Struts2 S2-057 远程命令执行漏洞（CVE-2018-11776）  当 Struts2 的配置满足以下条件时：   - alwaysSelectFullNamespace 值为 true  - action 元素未设置 namespace 属性，或使用了通配符  namespace 将由用户从 uri 传入，并作为 OGNL 表达式计算，最终造成任意命令执行漏洞。  影响版本：小 |
| `cve_check` | `target-struts2:8080` | 未支持的 CVE/组件：CVE-2020-17530。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。 若该组件确实存在，可用 probe_forge 提交一 |
| `cve_check` | `target-struts2:8080` | 未支持的 CVE/组件：CVE-2018-11776。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。 若该组件确实存在，可用 probe_forge 提交一 |
| `cve_check` | `target-struts2:8080` | 未支持的 CVE/组件：CVE-2019-0230。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。 若该组件确实存在，可用 probe_forge 提交一份 |
| `cve_check` | `target-struts2:8080` | [CONFIRMED] struts2 CVE-2017-5638 @ http://target-struts2:8080（规格 struts2-CVE-2017-5638） 响应头 bz-probe: 2 由服务端 1+1 计算得出，证明 OGNL 被求值。 |
| `http_probe` | `target-struts2:8080` | HTTP 404 http://target-struts2:8080/modelDriven/modelDriven.action |
| `http_probe` | `target-struts2:8080` | HTTP 200 http://target-struts2:8080/doUpload.action |
| `http_probe` | `target-struts2:8080` | HTTP 200 http://target-struts2:8080/index.action |
| `http_probe` | `target-struts2:8080` | HTTP 404 http://target-struts2:8080/showcase/ |

## 4. 未执行 / 未覆盖

| 项目 | 原因 |
| --- | --- |
| probe_forge({"id":"struts2-CVE-2020-17530-s2-061","component":"struts2","cve":"CVE-2020-17530","safety":{"sideEffect":"none","maxRequests":2,"methods":["POST"]},"steps":[{"id":"baseline","request":{"method":"POST","path":"/index.action","headers":{"Content-Type":"multipart/form-data; boundary=----bz061boundary"},"body":"------bz061boundary\r\nContent-Disposition: form-data; name=\"id\"\r\n\r\nbaseline-probe-061\r\n------bz061boundary--\r\n"},"expect":[{"type":"status","equals":200}]},{"id":"probe","request":{"method":"POST","path":"/index.action","headers":{"Content-Type":"multipart/form-data; boundary=----bz061boundary"},"body":"------bz061boundary\r\nContent-Disposition: form-data; name=\"id\"\r\n\r\n%{#context['com.opensymphony.xwork2.dispatcher.HttpServletResponse'].addHeader('bz-probe-061',3*7)}\r\n------bz061boundary--\r\n"},"expect":[{"type":"status","equals":200},{"type":"header","name":"bz-probe-061","equals":"21"}]}],"verdict":{"CONFIRMED":"baseline && probe","NOT_CONFIRMED":"baseline && !probe","INCONCLUSIVE":"!baseline"},"note":"S2-061（CVE-2020-17530）参数双重求值探测：POST /index.action 的 id 参数值为 %{...} OGNL 表达式。若 Struts2 对该参数做双重求值，OGNL 将计算 3*7 并通过 addHeader 回显到响应头 bz-probe-061。纯 OGNL 求值，无命令执行、无文件写入，无副作用。","dryRun":true}) | 被安全控制层拦截：CAPABILITY_NOT_GRANTED —— 能力 toolgen 未授予（当前：recon,verify） |

## 5. 工具故障

- `cve_check`（step 9）：未支持的 CVE/组件：CVE-2020-17530。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。
若该组件确实存在，可用 probe_forge 提交一
- `cve_check`（step 11）：未支持的 CVE/组件：CVE-2018-11776。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。
若该组件确实存在，可用 probe_forge 提交一
- `cve_check`（step 12）：未支持的 CVE/组件：CVE-2019-0230。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。
若该组件确实存在，可用 probe_forge 提交一份

## 5.5 能力缺口

> 这些不是"这次没成功"，而是"当前配置下做不到"。换时间重试不会变好，需要补东西。

| 缺的能力 | 具体缺什么 | 影响 | 补法 | 报告工具 |
| --- | --- | --- | --- | --- |
| verify | CVE-2020-17530 的探测规格 | 该 CVE/组件没有对应验证器，无法判定目标是否受影响 | 用 probe_forge 提交一份探测规格（声明式，无需改代码） | cve_check |
| verify | CVE-2018-11776 的探测规格 | 该 CVE/组件没有对应验证器，无法判定目标是否受影响 | 用 probe_forge 提交一份探测规格（声明式，无需改代码） | cve_check |
| verify | CVE-2019-0230 的探测规格 | 该 CVE/组件没有对应验证器，无法判定目标是否受影响 | 用 probe_forge 提交一份探测规格（声明式，无需改代码） | cve_check |

## 6. 效率事实

| 指标 | 数值 |
| --- | --- |
| 工具调用次数 | 16 |
| 决策次数 | 17 |
| 拦截次数 | 1 |
| 无效调用数 | 3 |
| 无效调用率 | 25.0% |
| 任务耗时 | 149.2 秒 |
| 发现事实数 | 14 |

## 7. 报告声明

- 本报告仅反映已执行测试范围内的结果，未覆盖项见「未执行/未覆盖」。
- 「未发现」不等于「不存在漏洞」；「未确认」不等于「安全」。
- INCONCLUSIVE 表示无法判定，不得解读为无漏洞。
- 所有结论均可通过证据文件中的原始记录复核。
