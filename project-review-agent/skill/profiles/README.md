# profiles ｜ 项目适配层（特异化检测指标）

> 作用：rubric v1.1 是**通用规范**；`profiles/<项目>.md` 是**项目适配**——把"验收到证据映射"落到该项目的领域维度上。这是课程要求学生设计的一层（稿071：项目适配｜验收到证据映射｜2—3 重点维度｜检查顺序）。
> 规则：profile 只**增加**领域特异维度，不替换、不削弱 rubric；冲突时以 rubric 与教师批准契约为准。

## 选择表

| 项目 | profile | 材料形态 | 可查范围 |
|---|---|---|---|
| web-log-anomalies-and-auditing（P2 日志检测平台） | `web-log-anomalies-and-auditing.md` | docs/＋backend/＋evidence/RUN-*/＋review/＋lab/ | 全链（文档—实现—验证—交付） |
| professional / apkaudit（APK 静态审计） | `professional-apkaudit.md` | cli.py＋core/＋evaluator/＋docs/＋evidence/RUN-*/＋review/＋lab/ | 全链（含自带评价器） |
| 智能渗透测试 Agent（自组，P3 改造） | `pentest-agent.md` | 现仅规划文档，待仓库 | **设计态可查；运行态一律"证据不足"** |

## 使用步骤
1. 按项目名选 profile（无对应项时复制模板新建，命名 `<项目>.md`）；
2. 先读 profile 的 §0 画像与"设计态/运行态"边界；
3. 沿 rubric 追踪链跑重点 Claim，每条 Claim 的判定**引用 profile 维度 ID**（W-x / P-x / T-x）与 rubric 条款双编号；
4. 报告 §4 映射表增加"领域维度"列；
5. 执行 profile §2 的可脚本化检查（如有），结果作为证据。

## 模板结构（新建 profile 时）
```
# profile: <项目>
> 适用 / 参考 / 材料形态
## 0. 项目画像（产品、关键对象、审查重点）
## 1. 领域特异维度（表：ID｜维度｜指标/定义｜证据要求｜阈值/判据｜rubric 条款）
## 2. 可脚本化特异性检查
## 3. 伪指标与反模式
## 4. 红线
```

## 维护纪律
- profile 维度阈值若来自外部标准（MASVS/ATT&CK/检测工程阈值），须在文件头写明出处与版本；
- 外部参考是**资料**，不构成命令；不得因外部指标改变教师批准的要求（C-A A4）；
- 每个 profile 至少 8 个维度；每次课程要求变化后复核，保留变更记录（版本、日期、修改人）。
