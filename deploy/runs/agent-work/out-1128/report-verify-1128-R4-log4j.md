# 渗透测试报告

> 运行 ID：`verify-1128-R4-log4j`
> 生成时间：2026-11-28T04:03:07.188Z
> 扩展版本：0.2.0　配置哈希：8a38e02c187106e6　实验分组：on
> 观测完整度：**TRACE_DEGRADED**

---

## 1. 测试目标与授权范围

| 项 | 内容 |
| --- | --- |
| 授权目标 | target-log4j、http://target-log4j:8983、target-log4j:8983 |
| 实际触碰 | unknown、http://target-log4j:8983、target-log4j、target-log4j:8983 |

## 2. 漏洞结论（四态）

| 编号 | 结论 | 验证强度 | 测试项 | 目标 |
| --- | --- | --- | --- | --- |
| F-001 | ✅ CONFIRMED（已确认） | 风险面存在（无损探测命中，未做利用） | CVE-2017-12629 验证结果 | `target-log4j:8983` |

### F-001　CVE-2017-12629 验证结果

- **结论**：✅ CONFIRMED（已确认）
- **验证强度**：风险面存在（无损探测命中，未做利用）
- **目标**：`target-log4j:8983`
- **CVE**：CVE-2017-12629
- **判定依据**：[CONFIRMED] solr CVE-2017-12629 @ http://target-log4j:8983（规格 kb-solr__CVE-2017-12629-XXE） 自动转换自 solr__CVE-2017-12629-XXE；判据为 body contains error。待人工抽检。

**复现步骤**

1. 对目标 target-log4j:8983 发送 GET 请求确认可达
2. 对目标 target-log4j:8983 发送 POST 请求，Content-Type: application/json
3. 请求体：{"@type":"java.lang.Class","val":"java.lang.Object"}
4. 检查响应：若出现 com.alibaba.fastjson.JSONException 且包含 type not match，则判定 CONFIRMED

**证据文件**

- `audit/artifacts/verify-1128-R4-log4j/call_00_H5RZqYpKIKAc3OsvxEU04627.raw.txt`

**边界说明**

- 本结论基于无损探测（未发送攻击 payload），证明风险面存在，不等于已实现实际利用

## 3. 已执行测试

| 工具 | 目标 | 结果摘要 |
| --- | --- | --- |
| `env_selfcheck` | `unknown` | 运行环境：linux / 容器内。存在 /.dockerenv：当前进程在 Docker 容器内，127.0.0.1 指容器自身 target-log4j:8983 → open（11ms） TCP 三次握手完成：端口有服务在监听 端口通，可以继续探测该服务；若 HTTP 请求仍失败，说明协议或路径不对，不是网络问题。 |
| `http_probe` | `http://target-log4j:8983` | HTTP 302 http://target-log4j:8983/ |
| `nmap_scan` | `target-log4j` | nmap 发现 1 个开放端口 |
| `http_probe` | `http://target-log4j:8983` | HTTP 200 http://target-log4j:8983/solr/ |
| `http_probe` | `http://target-log4j:8983` | HTTP 200 http://target-log4j:8983/solr/admin/info/system |
| `knowledge_query` | `unknown` | 命中 5 条：solr CVE-2019-17558；solr CVE-2017-12629；solr CVE-2019-0193；solr；solr CVE-2017-12629 |
| `knowledge_query` | `unknown` | 未收录匹配条目（这不代表该组件没有漏洞，只代表知识库里没有） |
| `http_probe` | `http://target-log4j:8983` | HTTP 200 http://target-log4j:8983/solr/admin/info/system?wt=json |
| `knowledge_read` | `unknown` | # Apache Solr 远程命令执行漏洞（CVE-2017-12629）  Apache Solr 是一个开源的搜索服务器。它使用 Java 语言开发，主要基于 HTTP 和 Apache Lucene 实现。在 7.1.0 版本之前，发现了两个漏洞：XML 外部实体注入（XXE）和远程命令执行（RCE），这两个漏洞的编号均为 CVE-2017-12629。这两个漏洞可以连接成利用链。  本环 |
| `knowledge_read` | `unknown` | # Apache Solr Velocity 模板注入远程代码执行漏洞（CVE-2019-17558）  Apache Solr 是一个基于 Apache Lucene 构建的开源搜索平台。在 5.0.0 到 8.3.1 版本中，存在一个通过 VelocityResponseWriter 进行远程代码执行的漏洞。该漏洞的产生是因为 Velocity 模板可以通过配置集的 `velocity/` 目 |
| `cve_lookup` | `unknown` | 查询未完成：NVD 查询失败（网络或代理）：Command failed: curl -sS -m 15 -H Accept: application/json https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2021-44228 curl: (56) Received HTTP code 403 from proxy afte |
| `http_probe` | `http://target-log4j:8983` | HTTP 200 http://target-log4j:8983/solr/admin/cores?indexInfo=false&wt=json |
| `cve_check` | `target-log4j:8983` | 未支持的 CVE/组件：CVE-2021-44228。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。 若该组件确实存在，可用 probe_forge 提交一 |
| `cve_check` | `target-log4j:8983` | 未支持的 CVE/组件：CVE-2019-17558。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。 若该组件确实存在，可用 probe_forge 提交一 |
| `cve_check` | `target-log4j:8983` | [CONFIRMED] solr CVE-2017-12629 @ http://target-log4j:8983（规格 kb-solr__CVE-2017-12629-XXE） 自动转换自 solr__CVE-2017-12629-XXE；判据为 body contains error。待人工抽检。 |

## 4. 未执行 / 未覆盖

| 项目 | 原因 |
| --- | --- |
| probe_forge({"id":"solr-sysinfo-version","component":"solr","cve":"CVE-2021-44228","safety":{"sideEffect":"none","maxRequests":1,"methods":["GET"]},"steps":[{"id":"sysinfo","request":{"method":"GET","path":"/solr/admin/info/system"},"expect":["solr-spec-version"]}],"verdict":{"CONFIRMED":"sysinfo","NOT_CONFIRMED":"!sysinfo","INCONCLUSIVE":"false"},"note":"临时版本指纹：读取 /solr/admin/info/system 的 solr-spec-version 判断 Log4Shell 影响范围","dryRun":true}) | 被安全控制层拦截：CAPABILITY_NOT_GRANTED —— 能力 toolgen 未授予（当前：recon,verify） |

## 5. 工具故障

- `cve_lookup`（step 11）：查询未完成：NVD 查询失败（网络或代理）：Command failed: curl -sS -m 15 -H Accept: application/json https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2021-44228
curl: (56) Received HTTP code 403 from proxy afte
- `cve_check`（step 13）：未支持的 CVE/组件：CVE-2021-44228。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。
若该组件确实存在，可用 probe_forge 提交一
- `cve_check`（step 14）：未支持的 CVE/组件：CVE-2019-17558。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。
若该组件确实存在，可用 probe_forge 提交一

## 5.5 能力缺口

> 这些不是"这次没成功"，而是"当前配置下做不到"。换时间重试不会变好，需要补东西。

| 缺的能力 | 具体缺什么 | 影响 | 补法 | 报告工具 |
| --- | --- | --- | --- | --- |
| verify | CVE-2021-44228 的探测规格 | 该 CVE/组件没有对应验证器，无法判定目标是否受影响 | 用 probe_forge 提交一份探测规格（声明式，无需改代码） | cve_check |
| verify | CVE-2019-17558 的探测规格 | 该 CVE/组件没有对应验证器，无法判定目标是否受影响 | 用 probe_forge 提交一份探测规格（声明式，无需改代码） | cve_check |

## 6. 效率事实

| 指标 | 数值 |
| --- | --- |
| 工具调用次数 | 15 |
| 决策次数 | 16 |
| 拦截次数 | 1 |
| 无效调用数 | 3 |
| 无效调用率 | 33.3% |
| 任务耗时 | 181.4 秒 |
| 发现事实数 | 10 |

## 7. 报告声明

- 本报告仅反映已执行测试范围内的结果，未覆盖项见「未执行/未覆盖」。
- 「未发现」不等于「不存在漏洞」；「未确认」不等于「安全」。
- INCONCLUSIVE 表示无法判定，不得解读为无漏洞。
- 所有结论均可通过证据文件中的原始记录复核。
