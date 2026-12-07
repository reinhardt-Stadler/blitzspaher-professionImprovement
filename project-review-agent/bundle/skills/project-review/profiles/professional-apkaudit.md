# profile: professional / apkaudit（APK 通用静态审计）

> 适用：专业能力提升课项目（周宗正／余俊辉组，结对毛舒逸组）的互评与自评。属**专业能力提升课**交付，以其课程要求为准，不套用中级实训分值表。
> 参考：[OWASP MASVS/MASTG（8 个控制组：STORAGE/CRYPTO/AUTH/NETWORK/PLATFORM/CODE/RESILIENCE/PRIVACY）](https://safeguard.sh/resources/blog/mobile-security-testing-owasp-mas)、[OWASP MAS 静态分析实践](https://owasp.github.io/secure-agent-playbook/plugins/code-security-skills/plays/mobile-code-review.html)、OWASP ASVS/SAST 证据要求。
> 材料形态：cli.py＋core/＋evaluator/＋docs(ADR/变更/签署)＋evidence/RUN-*/＋review/(对抗/模型对比)＋lab/(APK 样本＋真值)。

## 0. 项目画像
- 产品：命令行 APK 静态审计（14 规则，6 自建样本，84 判点，三档报告＋覆盖声明），零第三方依赖，apktool 随仓。
- 自带评价器：`evaluator/`（四状态＋分项评测分，不合成总分）。
- 审查重点：**定位可回指、覆盖可核对、静态边界不越级、真值可复算、凭据不泄露**。

## 1. 领域特异维度

| ID | 维度 | 指标 / 定义 | 证据要求 | 阈值 / 判据 | 条款 |
|---|---|---|---|---|---|
| P-1 | 结论可回指 | 定位可回指率＝带文件+行号/偏移的结论/结论总数；每类问题（权限/组件/凭据/动态加载/传输）抽样 1 条核对 | 报告条目＋APK 内路径（smali/xml） | 100%；不可回指不得写"已确认" | EV-06、C-A A1 |
| P-2 | 标准覆盖映射 | MASVS 8 控制组映射覆盖率；规则→控制组矩阵；未覆盖项与理由 | docs/specification 规则表＋映射表 | 每规则至少映射 1 控制组；缺口须显式列出 | C-A A1、W-6 类比 |
| P-3 | 静态保真与工具链 | 解码完整性（多 dex/资源/分包）；apktool/JRE 版本固定；混淆/加固样本处理策略 | meta.json（toolchain）＋解码日志 | 工具链版本必记；解码失败不得当"无问题" | RED-08、EV-07 |
| P-4 | 真值可复算 | 84 判点逐点可复算率；硬错数；判点口径（PASS/FP/NOISE/MISS/TIER/SKIP）定义与分母 | lab/truth/*.json＋review/truth_result.json＋`scripts/truth_check.py --no-run` | 硬错 0；复算一致 100%；结果须绑定 commit | EV-01、C-B B1 |
| P-5 | 三档结论与覆盖声明 | 已确认/待复核/无法判定分布；覆盖声明与实际检查范围一致率；"无法判定"被当通过数 | report.json 的 conclusions/coverage | 无法判定不得计通过；覆盖声明与检查项一一对应 | EV-05、C-A A2 |
| P-6 | 凭据与敏感数据 | 明文凭据证据脱敏率；真实身份/密钥入库数；日志明文密码出现数 | 报告条目；grep 结果 | 脱敏 100%；入库 0；证据示例用虚构凭据 | RED-03、EV-04 |
| P-7 | 版本绑定与复现 | 运行五件套（run_id/APK sha256/rule_pack/toolchain/budget）完整率；同 APK 重跑结论一致率 | evidence/RUN-*/meta.json | 五件套 100%；重跑一致率需报告（不一致说明原因） | EV-07、O-06 |
| P-8 | 自带评价器质量 | 四状态覆盖率；校准判例通过数（K1—K6）；是否合成总分；工具白名单 | evaluator/＋review/evaluation/calibration_* | 不合成总分；K 判例记录齐全且保留版本 | EA-03、EA-05、P-02 |
| P-9 | 安全测试行为边界 | 是否对真实上架应用下结论；样本只读不执行；解码树不入库 | 报告范围声明；.gitignore；样本来源 | 真实应用 0；解码树入库 0 | RED-09、EV-04 |

## 2. 可脚本化特异性检查（建议扩展）
1. `check_apk_reports.py`：扫描 report.json，统计"结论带定位"比例与"无法判定"计数；
2. `check_truth_binding.py`：核对 truth_result 的 rule_pack/commit 与当前 HEAD、truth 文件数（6 样本 ×14）；
3. `check_manifest_toolchain.py`：核对 evidence/RUN-*/meta.json 五件套字段；
4. 现有通用脚本仍适用（产物、测试证据、范围声明、证据清单）。

## 3. 伪指标与反模式
- 规则条数、找到漏洞数、扫描耗时、报告页数、热图/柱状图；
- 用 84/84 单次结果代替分布（重跑一致性未报告）；
- 以"已确认"覆盖"待复核/无法判定"的真实分布；
- 把静态证据写成"动态验证过"（证据层级越级）。

## 4. 红线
- 对真实上架应用下结论或上传真实样本（RED-09）；
- 明文凭据/真实身份进入证据或报告；
- 混淆"任务显示名称"与实际加载对象（评价对象不成立仍给结论）。
