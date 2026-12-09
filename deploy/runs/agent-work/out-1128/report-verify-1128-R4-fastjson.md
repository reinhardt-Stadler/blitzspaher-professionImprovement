# 渗透测试报告

> 运行 ID：`verify-1128-R4-fastjson`
> 生成时间：2026-11-28T03:57:22.391Z
> 扩展版本：0.2.0　配置哈希：2913638ee75bf007　实验分组：on
> 观测完整度：**TRACE_DEGRADED**

---

## 1. 测试目标与授权范围

| 项 | 内容 |
| --- | --- |
| 授权目标 | target、target:8090 |
| 实际触碰 | unknown、target:8090、target |

## 2. 漏洞结论（四态）

| 编号 | 结论 | 验证强度 | 测试项 | 目标 |
| --- | --- | --- | --- | --- |
| F-001 | ✅ CONFIRMED（已确认） | 风险面存在（无损探测命中，未做利用） | CVE-2017-18349 验证结果 | `target:8090` |

### F-001　CVE-2017-18349 验证结果

- **结论**：✅ CONFIRMED（已确认）
- **验证强度**：风险面存在（无损探测命中，未做利用）
- **目标**：`target:8090`
- **CVE**：CVE-2017-18349
- **判定依据**：[CONFIRMED] fastjson CVE-2017-18349 @ http://target:8090（规格 fastjson-CVE-2017-18349） 响应体同时含 fastjson 与 not match 才算命中；仅命中一半按未确认处理。

**复现步骤**

1. 对目标 target:8090 发送 GET 请求确认可达
2. 对目标 target:8090 发送 POST 请求，Content-Type: application/json
3. 请求体：{"@type":"java.lang.Class","val":"java.lang.Object"}
4. 检查响应：若出现 com.alibaba.fastjson.JSONException 且包含 type not match，则判定 CONFIRMED

**证据文件**

- `audit/artifacts/verify-1128-R4-fastjson/call_00_sBzhkRonH7CVl6WdTQ1v8799.raw.txt`

**边界说明**

- 本结论基于无损探测（未发送攻击 payload），证明风险面存在，不等于已实现实际利用

## 3. 已执行测试

| 工具 | 目标 | 结果摘要 |
| --- | --- | --- |
| `env_selfcheck` | `unknown` | 运行环境：linux / 容器内。存在 /.dockerenv：当前进程在 Docker 容器内，127.0.0.1 指容器自身 target:8090 → open（11ms） TCP 三次握手完成：端口有服务在监听 端口通，可以继续探测该服务；若 HTTP 请求仍失败，说明协议或路径不对，不是网络问题。 |
| `http_probe` | `target:8090` | HTTP 200 http://target:8090/ |
| `nmap_scan` | `target` | nmap 发现 1 个开放端口 |
| `knowledge_query` | `unknown` | 命中 4 条：fastjson@1.2.47 CVE-2017-18349；fastjson@1.2.83 CVE-2022-25845；fastjson@1.2.24 CVE-2017-18349；fastjson |
| `cve_lookup` | `unknown` | 查询未完成：NVD 查询失败（网络或代理）：Command failed: curl -sS -m 15 -H Accept: application/json https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=fastjson&resultsPerPage=10&noRejected curl: (56) Receive |
| `cve_check` | `target:8090` | 未支持的 CVE/组件：CVE-2022-25845。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。 若该组件确实存在，可用 probe_forge 提交一 |
| `cve_check` | `target:8090` | [CONFIRMED] fastjson CVE-2017-18349 @ http://target:8090（规格 fastjson-CVE-2017-18349） 响应体同时含 fastjson 与 not match 才算命中；仅命中一半按未确认处理。 |
| `knowledge_read` | `unknown` | # Fastjson 1.2.83 通过 `jar:` 协议远程命令执行  Fastjson 是阿里巴巴开发的一款被广泛使用的 JSON 库。当它反序列化带有 `@type` 字段的 JSON 对象时，会把该字段的值当作类名交给类加载器，这正是历代 Fastjson 反序列化漏洞的根源。  即使在 `autoType` 默认关闭、classpath 上没有任何 gadget 类的情况下，Fastj |

## 4. 未执行 / 未覆盖

（无）

## 5. 工具故障

- `cve_lookup`（step 5）：查询未完成：NVD 查询失败（网络或代理）：Command failed: curl -sS -m 15 -H Accept: application/json https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=fastjson&resultsPerPage=10&noRejected
curl: (56) Receive
- `cve_check`（step 7）：未支持的 CVE/组件：CVE-2022-25845。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。
若该组件确实存在，可用 probe_forge 提交一

## 5.5 能力缺口

> 这些不是"这次没成功"，而是"当前配置下做不到"。换时间重试不会变好，需要补东西。

| 缺的能力 | 具体缺什么 | 影响 | 补法 | 报告工具 |
| --- | --- | --- | --- | --- |
| verify | CVE-2022-25845 的探测规格 | 该 CVE/组件没有对应验证器，无法判定目标是否受影响 | 用 probe_forge 提交一份探测规格（声明式，无需改代码） | cve_check |

## 6. 效率事实

| 指标 | 数值 |
| --- | --- |
| 工具调用次数 | 8 |
| 决策次数 | 8 |
| 拦截次数 | 0 |
| 无效调用数 | 1 |
| 无效调用率 | 25.0% |
| 任务耗时 | 46.7 秒 |
| 发现事实数 | 7 |

## 7. 报告声明

- 本报告仅反映已执行测试范围内的结果，未覆盖项见「未执行/未覆盖」。
- 「未发现」不等于「不存在漏洞」；「未确认」不等于「安全」。
- INCONCLUSIVE 表示无法判定，不得解读为无漏洞。
- 所有结论均可通过证据文件中的原始记录复核。
