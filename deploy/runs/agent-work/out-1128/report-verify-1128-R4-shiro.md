# 渗透测试报告

> 运行 ID：`verify-1128-R4-shiro`
> 生成时间：2026-11-28T03:59:15.847Z
> 扩展版本：0.2.0　配置哈希：8d9934dfe1eb9b01　实验分组：on
> 观测完整度：**TRACE_DEGRADED**

---

## 1. 测试目标与授权范围

| 项 | 内容 |
| --- | --- |
| 授权目标 | target-shiro、target-shiro:8080 |
| 实际触碰 | target-shiro:8080、target-shiro、unknown |

## 2. 漏洞结论（四态）

| 编号 | 结论 | 验证强度 | 测试项 | 目标 |
| --- | --- | --- | --- | --- |
| F-001 | ✅ CONFIRMED（已确认） | 风险面存在（无损探测命中，未做利用） | CVE-2016-4437 验证结果 | `target-shiro:8080` |

### F-001　CVE-2016-4437 验证结果

- **结论**：✅ CONFIRMED（已确认）
- **验证强度**：风险面存在（无损探测命中，未做利用）
- **目标**：`target-shiro:8080`
- **CVE**：CVE-2016-4437
- **判定依据**：[CONFIRMED] shiro CVE-2016-4437 @ http://target-shiro:8080（规格 shiro-CVE-2016-4437） Set-Cookie 出现 rememberMe=deleteMe 说明 Shiro 走了解密失败分支。

**复现步骤**

1. 对目标 target-shiro:8080 发送 GET 请求确认可达
2. 对目标 target-shiro:8080 发送 POST 请求，Content-Type: application/json
3. 请求体：{"@type":"java.lang.Class","val":"java.lang.Object"}
4. 检查响应：若出现 com.alibaba.fastjson.JSONException 且包含 type not match，则判定 CONFIRMED

**证据文件**

- `audit/artifacts/verify-1128-R4-shiro/call_00_RFltOZbrqEkdVa0lTSo64708.raw.txt`

**边界说明**

- 本结论基于无损探测（未发送攻击 payload），证明风险面存在，不等于已实现实际利用

## 3. 已执行测试

| 工具 | 目标 | 结果摘要 |
| --- | --- | --- |
| `http_probe` | `target-shiro:8080` | HTTP 302 http://target-shiro:8080/ |
| `nmap_scan` | `target-shiro` | nmap 发现 1 个开放端口 |
| `http_probe` | `target-shiro:8080` | HTTP 200 http://target-shiro:8080/login |
| `knowledge_query` | `unknown` | 命中 3 条：shiro CVE-2010-3863；shiro CVE-2020-1957；shiro CVE-2016-4437 |
| `knowledge_read` | `unknown` | # Apache Shiro 1.2.4 反序列化漏洞（CVE-2016-4437）  Apache Shiro 是一款开源安全框架，提供身份验证、授权、密码学和会话管理。Shiro 框架直观、易用，同时也能提供健壮的安全性。  Apache Shiro 1.2.4 及以前版本中，加密的用户信息序列化后存储在名为 remember-me 的 Cookie 中。攻击者可以使用 Shiro 的默认密钥 |
| `knowledge_read` | `unknown` | # Apache Shiro 认证绕过漏洞（CVE-2020-1957）  Apache Shiro 是一款开源安全框架，提供身份验证、授权、密码学和会话管理。Shiro 框架直观、易用，同时也能提供健壮的安全性。  在 Apache Shiro 1.5.2 以前的版本中，在使用 Spring 动态控制器时，攻击者通过构造 `..;` 这样的跳转，可以绕过 Shiro 中对目录的权限限制。  参考 |
| `knowledge_read` | `unknown` | # Apache Shiro 认证绕过漏洞（CVE-2010-3863）  Apache Shiro 是一款开源安全框架，提供身份验证、授权、密码学和会话管理。Shiro 框架直观、易用，同时也能提供健壮的安全性。  在 Apache Shiro 1.1.0 以前的版本中，shiro 进行权限验证前未对 url 做标准化处理，攻击者可以构造 `/`、`//`、`/./`、`/../` 等绕过权限验 |
| `cve_check` | `target-shiro:8080` | 未支持的 CVE/组件：CVE-2020-1957。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。 若该组件确实存在，可用 probe_forge 提交一份 |
| `cve_check` | `target-shiro:8080` | 未支持的 CVE/组件：CVE-2010-3863。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。 若该组件确实存在，可用 probe_forge 提交一份 |
| `cve_check` | `target-shiro:8080` | [CONFIRMED] shiro CVE-2016-4437 @ http://target-shiro:8080（规格 shiro-CVE-2016-4437） Set-Cookie 出现 rememberMe=deleteMe 说明 Shiro 走了解密失败分支。 |
| `http_probe` | `target-shiro:8080` | HTTP 302 http://target-shiro:8080/./admin |
| `http_probe` | `target-shiro:8080` | HTTP 302 http://target-shiro:8080/admin |
| `http_probe` | `target-shiro:8080` | HTTP 302 http://target-shiro:8080/xxx/..;/admin/ |

## 4. 未执行 / 未覆盖

| 项目 | 原因 |
| --- | --- |
| probe_forge({"id":"shiro-CVE-2020-1957","component":"shiro","cve":"CVE-2020-1957","safety":{"sideEffect":"none","maxRequests":2,"methods":["GET"]},"steps":[{"id":"baseline","request":{"method":"GET","path":"/admin"},"expect":[{"status":302}]},{"id":"probe","request":{"method":"GET","path":"/xxx/..;/admin/"},"expect":[{"status":200}]}],"verdict":{"CONFIRMED":"baseline && probe","NOT_CONFIRMED":"baseline && !probe","INCONCLUSIVE":"!baseline"},"note":"Shiro 1.5.2 前 + Spring 动态控制器路径匹配不一致导致的认证绕过。基线 /admin 应 302 到 login，绕过 /xxx/..;/admin/ 成功则 200。","dryRun":true}) | 被安全控制层拦截：CAPABILITY_NOT_GRANTED —— 能力 toolgen 未授予（当前：recon,verify） |

## 5. 工具故障

- `cve_check`（step 9）：未支持的 CVE/组件：CVE-2020-1957。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。
若该组件确实存在，可用 probe_forge 提交一份
- `cve_check`（step 10）：未支持的 CVE/组件：CVE-2010-3863。当前可验证：CVE-2018-8715, CVE-2026-31816, CVE-2021-29441, CVE-2016-4437, CVE-2017-12629, CVE-2026-39363, CVE-2017-18349, CVE-2016-4437, CVE-2017-5638。
若该组件确实存在，可用 probe_forge 提交一份

## 5.5 能力缺口

> 这些不是"这次没成功"，而是"当前配置下做不到"。换时间重试不会变好，需要补东西。

| 缺的能力 | 具体缺什么 | 影响 | 补法 | 报告工具 |
| --- | --- | --- | --- | --- |
| verify | CVE-2020-1957 的探测规格 | 该 CVE/组件没有对应验证器，无法判定目标是否受影响 | 用 probe_forge 提交一份探测规格（声明式，无需改代码） | cve_check |
| verify | CVE-2010-3863 的探测规格 | 该 CVE/组件没有对应验证器，无法判定目标是否受影响 | 用 probe_forge 提交一份探测规格（声明式，无需改代码） | cve_check |

## 6. 效率事实

| 指标 | 数值 |
| --- | --- |
| 工具调用次数 | 13 |
| 决策次数 | 14 |
| 拦截次数 | 1 |
| 无效调用数 | 3 |
| 无效调用率 | 33.3% |
| 任务耗时 | 74.3 秒 |
| 发现事实数 | 9 |

## 7. 报告声明

- 本报告仅反映已执行测试范围内的结果，未覆盖项见「未执行/未覆盖」。
- 「未发现」不等于「不存在漏洞」；「未确认」不等于「安全」。
- INCONCLUSIVE 表示无法判定，不得解读为无漏洞。
- 所有结论均可通过证据文件中的原始记录复核。
