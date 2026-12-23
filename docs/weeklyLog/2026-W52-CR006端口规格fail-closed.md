# 2026-W52 · CR-006 端口规格 fail-closed（2026-12-23）

> 触发：主仓 2026-12-23 正式采用对抗组交付包 E2 为 CR-005（取代已撤回的 CR-004）；本仓沿用同一对抗请求。
> 编号：本仓 CR-005 已被「需求扩 44 条」占用（且有互评引用），不复用；本主题按新号 **CR-006** 登记，
> 跨仓映射写入 [`../1.1需求变更记录.md`](../1.1需求变更记录.md)。

## 改动

| 项 | 文件 | 改法 |
| --- | --- | --- |
| 端口跨度不可判定 | `src/pi-pentest/src/security-control.ts` `portSpan` | 复合区间按总量（`1-600,700-1300` → 1201）；端点限 `1..65535`、起止不倒置；解析失败 / 越界 / 倒置返回 **-1**（原返回 `null`） |
| 参数校验 fail-closed | 同文件 `checkParams` / `isHighRisk` | `span < 0` → 拒 `PARAM_INVALID`；`isHighRisk` 不再把 `-1` 当跨度 |
| 指纹语义归一 | 同文件 `fingerprint` + `normalizeArg` | trim、`ports` 分段排序去重（数字同值）、`target/host/hostname/url` 小写、数字字符串转数值 |
| 回归用例 | `test/security-control.test.ts` | 新增 15 条：端口边界 / 倒置 / 复合区间 / 授权拒绝 / 指纹等价；`test/decision-matrix.test.ts` 同步 `portSpan` 新返回类型 |
| 规格 | `docs/2规格/06-工具层.md` §6.5、`docs/2规格/05-执行控制.md` §5.4 | 端口跨度 fail-closed 与指纹归一说明 |

## 验证

- `npm test` **1271 / 0（40 文件）**（原 1256 + 15）；`tsc --noEmit` 0 错。

## 说明

- 本仓原 `portSpan` 对复合区间返回 `null`，`checkParams` 恰好也把 `null` 拒了——没出现主仓的 fail-open，
  但合法复合区间（总量未超限）被过拒，且倒置（`Math.abs`）与越界端点漏放。已按 E2 统一对齐主仓 CR-005。
- 本仓 **CR-002**（对抗组首次变更「目标身份解析一致性」）对应主仓原 CR-004；主仓已于 2026-12-23 撤回该需求，
  CR-002 改记为 ⚪ 已撤回（实现与 E3 证据留档，不再作为交付依据）；对应验收 C37–C40 改撤回，见
  [`2026-W52-CR002撤回与验收同步.md`](2026-W52-CR002撤回与验收同步.md)。
- 本仓 **CR-005**（需求扩 44 条）与主仓 **CR-005**（E2）同号不同事，引用带仓库前缀。
- 已提交 `324a189`；测试正本 `verify/evidence/test-run-20261223-324a189.txt`（62 行、SHA-256 `be367e47…`），基线 `1256/40` → **`1271/40`** 已回填 README、路线图、3验收/00、05、`deploy/README.md` 与 manifest。
