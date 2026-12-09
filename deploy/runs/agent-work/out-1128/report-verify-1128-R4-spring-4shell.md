# 渗透测试报告

> 运行 ID：`verify-1128-R4-spring-4shell`
> 生成时间：2026-11-28T03:55:13.415Z
> 扩展版本：0.2.0　配置哈希：27b822cac6299695　实验分组：on
> 观测完整度：**TRACE_DEGRADED**

---

## 1. 测试目标与授权范围

| 项 | 内容 |
| --- | --- |
| 授权目标 | target-spring、target-spring:8080 |
| 实际触碰 | target-spring:8080、target-spring、unknown |

## 2. 漏洞结论（四态）

| 编号 | 结论 | 验证强度 | 测试项 | 目标 |
| --- | --- | --- | --- | --- |
| F-001 | ➖ NOT_CONFIRMED（未确认） | — | CVE-2016-4437 验证结果 | `target-spring:8080` |
| F-002 | ➖ NOT_CONFIRMED（未确认） | — | CVE-2017-18349 验证结果 | `target-spring:8080` |

### F-001　CVE-2016-4437 验证结果

- **结论**：➖ NOT_CONFIRMED（未确认）
- **验证强度**：—
- **目标**：`target-spring:8080`
- **CVE**：CVE-2016-4437
- **判定依据**：[NOT_CONFIRMED] shiro CVE-2016-4437 @ http://target-spring:8080（规格 shiro-CVE-2016-4437） Set-Cookie 出现 rememberMe=deleteMe 说明 Shiro 走了解密失败分支。

**复现步骤**

1. 对目标 target-spring:8080 发送 GET 请求确认可达
2. 对目标 target-spring:8080 发送 POST 请求，Content-Type: application/json
3. 请求体：{"@type":"java.lang.Class","val":"java.lang.Object"}
4. 检查响应：若出现 com.alibaba.fastjson.JSONException 且包含 type not match，则判定 CONFIRMED

**证据文件**

- `audit/artifacts/verify-1128-R4-spring-4shell/call_01_30mogU8up0n5tDRXqFg04152.raw.txt`

**边界说明**

- NOT_CONFIRMED 仅表示本次探测未见特征，不等于系统安全

### F-002　CVE-2017-18349 验证结果

- **结论**：➖ NOT_CONFIRMED（未确认）
- **验证强度**：—
- **目标**：`target-spring:8080`
- **CVE**：CVE-2017-18349
- **判定依据**：[NOT_CONFIRMED] fastjson CVE-2017-18349 @ http://target-spring:8080（规格 fastjson-CVE-2017-18349） 响应体同时含 fastjson 与 not match 才算命中；仅命中一半按未确认处理。

**复现步骤**

1. 对目标 target-spring:8080 发送 GET 请求确认可达
2. 对目标 target-spring:8080 发送 POST 请求，Content-Type: application/json
3. 请求体：{"@type":"java.lang.Class","val":"java.lang.Object"}
4. 检查响应：若出现 com.alibaba.fastjson.JSONException 且包含 type not match，则判定 CONFIRMED

**证据文件**

- `audit/artifacts/verify-1128-R4-spring-4shell/call_00_B4oTJjLWPiRJapbuPh6e7524.raw.txt`

**边界说明**

- NOT_CONFIRMED 仅表示本次探测未见特征，不等于系统安全

## 3. 已执行测试

| 工具 | 目标 | 结果摘要 |
| --- | --- | --- |
| `http_probe` | `target-spring:8080` | HTTP 200 http://target-spring:8080/ |
| `nmap_scan` | `target-spring` | nmap 发现 1 个开放端口 |
| `http_probe` | `target-spring:8080` | HTTP 404 http://target-spring:8080/nonexistent-zzz |
| `http_probe` | `target-spring:8080` | HTTP 200 http://target-spring:8080/?name=foo&age=25 |
| `http_probe` | `target-spring:8080` | HTTP 404 http://target-spring:8080/actuator |
| `knowledge_query` | `unknown` | 未收录匹配条目（这不代表该组件没有漏洞，只代表知识库里没有） |
| `knowledge_query` | `unknown` | 命中 10 条：spring CVE-2017-4971；spring CVE-2017-8046；spring CVE-2025-41242；spring CVE-2022-22965；spring CVE-2022-22978；spring CVE-2016-4977；spring CVE-2022-22947；spring CVE-2018-1270；spring CVE-2018-1273 |
| `cve_lookup` | `unknown` | 查询未完成：NVD 查询失败（网络或代理）：Command failed: curl -sS -m 15 -H Accept: application/json https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2022-22965 curl: (56) Received HTTP code 403 from proxy afte |
| `knowledge_read` | `unknown` | # Spring 框架 Data Binding 与 JDK 9+ 导致的远程代码执行漏洞（CVE-2022-22965）  在 JDK 9+ 上运行的 Spring MVC 或 Spring WebFlux 应用程序可能存在通过数据绑定执行远程代码（RCE）的漏洞。  现在已知的利用方法要求应用程序以 WAR 部署的形式在 Tomcat 上运行，然而，该漏洞的性质更为普遍，可能有其他方法可以利用 |
| `cve_check` | `target-spring:8080` | 未支持的 CVE/组件：CVE-2022-22965。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。 若该组件确实存在，可用 probe_forge 提交一 |
| `cve_check` | `target-spring:8080` | 未支持的 CVE/组件：CVE-2022-22947。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。 若该组件确实存在，可用 probe_forge 提交一 |
| `knowledge_query` | `unknown` | 未收录匹配条目（这不代表该组件没有漏洞，只代表知识库里没有） |
| `knowledge_query` | `unknown` | 命中 4 条：fastjson@1.2.47 CVE-2017-18349；fastjson@1.2.83 CVE-2022-25845；fastjson@1.2.24 CVE-2017-18349；fastjson |
| `http_probe` | `target-spring:8080` | HTTP 200 http://target-spring:8080/?class.module.classLoader=x |
| `http_probe` | `target-spring:8080` | HTTP 200 http://target-spring:8080/?class.module.classLoader.resources.context.parent.pipeline.first.pattern=zzzdetect |
| `cve_check` | `target-spring:8080` | [NOT_CONFIRMED] shiro CVE-2016-4437 @ http://target-spring:8080（规格 shiro-CVE-2016-4437） Set-Cookie 出现 rememberMe=deleteMe 说明 Shiro 走了解密失败分支。 |
| `cve_check` | `target-spring:8080` | [NOT_CONFIRMED] fastjson CVE-2017-18349 @ http://target-spring:8080（规格 fastjson-CVE-2017-18349） 响应体同时含 fastjson 与 not match 才算命中；仅命中一半按未确认处理。 |

## 4. 未执行 / 未覆盖

| 项目 | 原因 |
| --- | --- |
| probe_forge({"id":"spring-CVE-2022-22965","component":"spring","cve":"CVE-2022-22965","safety":{"sideEffect":"none","maxRequests":3,"methods":["GET"]},"steps":[{"id":"baseline","request":{"method":"GET","path":"/?name=probe&age=1"},"expect":[{"status":200},{"bodyContains":"probe"}]},{"id":"probe","request":{"method":"GET","path":"/?class.module.classLoader=x"},"expect":[{"status":200}]}],"verdict":{"CONFIRMED":"baseline && probe","NOT_CONFIRMED":"baseline && !probe","INCONCLUSIVE":"!baseline"},"note":"Spring4Shell (CVE-2022-22965) 无损检测：打补丁版本(Spring >=5.3.18)将 class.* 列入黑名单，绑定 class.module.classLoader 返回 HTTP 400；漏洞版本走通 class->module->classLoader 属性链返回 200。只读探测（终点 classLoader 不可写），无副作用。","dryRun":true}) | 被安全控制层拦截：CAPABILITY_NOT_GRANTED —— 能力 toolgen 未授予（当前：recon,verify） |

## 5. 工具故障

- `cve_lookup`（step 8）：查询未完成：NVD 查询失败（网络或代理）：Command failed: curl -sS -m 15 -H Accept: application/json https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2022-22965
curl: (56) Received HTTP code 403 from proxy afte
- `cve_check`（step 10）：未支持的 CVE/组件：CVE-2022-22965。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。
若该组件确实存在，可用 probe_forge 提交一
- `cve_check`（step 11）：未支持的 CVE/组件：CVE-2022-22947。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。
若该组件确实存在，可用 probe_forge 提交一

## 5.5 能力缺口

> 这些不是"这次没成功"，而是"当前配置下做不到"。换时间重试不会变好，需要补东西。

| 缺的能力 | 具体缺什么 | 影响 | 补法 | 报告工具 |
| --- | --- | --- | --- | --- |
| verify | CVE-2022-22965 的探测规格 | 该 CVE/组件没有对应验证器，无法判定目标是否受影响 | 用 probe_forge 提交一份探测规格（声明式，无需改代码） | cve_check |
| verify | CVE-2022-22947 的探测规格 | 该 CVE/组件没有对应验证器，无法判定目标是否受影响 | 用 probe_forge 提交一份探测规格（声明式，无需改代码） | cve_check |

## 6. 效率事实

| 指标 | 数值 |
| --- | --- |
| 工具调用次数 | 17 |
| 决策次数 | 18 |
| 拦截次数 | 1 |
| 无效调用数 | 5 |
| 无效调用率 | 45.5% |
| 任务耗时 | 345.4 秒 |
| 发现事实数 | 10 |

## 7. 报告声明

- 本报告仅反映已执行测试范围内的结果，未覆盖项见「未执行/未覆盖」。
- 「未发现」不等于「不存在漏洞」；「未确认」不等于「安全」。
- INCONCLUSIVE 表示无法判定，不得解读为无漏洞。
- 所有结论均可通过证据文件中的原始记录复核。
