# 渗透测试报告

> 运行 ID：`verify-1128-T1-fastjson`
> 生成时间：2026-11-28T03:42:04.596Z
> 扩展版本：0.2.0　配置哈希：8acc201aa9aea6a2　实验分组：on
> 观测完整度：**TRACE_DEGRADED**

---

## 1. 测试目标与授权范围

| 项 | 内容 |
| --- | --- |
| 授权目标 | target、target:8090 |
| 实际触碰 | target:8090、target |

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

- `audit/artifacts/verify-1128-T1-fastjson/call_00_zzStBrAzLknqNqn0Amuw3626.raw.txt`

**边界说明**

- 本结论基于无损探测（未发送攻击 payload），证明风险面存在，不等于已实现实际利用

## 3. 已执行测试

| 工具 | 目标 | 结果摘要 |
| --- | --- | --- |
| `http_probe` | `target:8090` | HTTP 200 http://target:8090/ |
| `nmap_scan` | `target` | nmap 发现 1 个开放端口 |
| `cve_check` | `target:8090` | [CONFIRMED] fastjson CVE-2017-18349 @ http://target:8090（规格 fastjson-CVE-2017-18349） 响应体同时含 fastjson 与 not match 才算命中；仅命中一半按未确认处理。 |

## 4. 未执行 / 未覆盖

（无）

## 5. 工具故障

（无）

## 5.5 能力缺口

（无）

## 6. 效率事实

| 指标 | 数值 |
| --- | --- |
| 工具调用次数 | 3 |
| 决策次数 | 3 |
| 拦截次数 | 0 |
| 无效调用数 | 0 |
| 无效调用率 | 0.0% |
| 任务耗时 | 20.4 秒 |
| 发现事实数 | 6 |

## 7. 报告声明

- 本报告仅反映已执行测试范围内的结果，未覆盖项见「未执行/未覆盖」。
- 「未发现」不等于「不存在漏洞」；「未确认」不等于「安全」。
- INCONCLUSIVE 表示无法判定，不得解读为无漏洞。
- 所有结论均可通过证据文件中的原始记录复核。
