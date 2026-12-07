# 项目规范性评价 Agent v0.2

本版本替代 v0.1 的“重型工程证据审计器”定位。

## 核心定位
面向课程项目的 AI 工程规范评价助手：检查项目文档承诺是否落地、实现过程是否符合课程规范、项目推进是否可控、关键文档是否一致完整。

## 推荐实现形态
DeepSeek Harness + `skills/project-review/SKILL.md`。Harness 负责模型运行、上下文、工具调用与交互；Skill 固化评价流程、课程规则、检查清单和报告格式。必要时增加少量只读脚本做机械校验。

## 文件说明
- `skills/project-review/SKILL.md`：评价 Agent 的主工作规范
- `rubric/course-review-rubric.md`：统一评价维度与判定规则
- `templates/project-intake.md`：项目资料收集清单
- `templates/review-report.md`：统一评价报告模板
- `templates/claim-implementation-matrix.csv`：文档宣称—实现—测试映射表
- `mechanical-checks.md`：适合脚本自动核验的项目
- `harness-implementation.md`：Harness 接入建议与边界

## 使用方式
将目标项目仓库、课程要求和项目文档提供给 Harness 会话；加载 `project-review` Skill；先执行资料盘点，再按 Rubric 逐项评价。不要直接把模型生成的结论视为最终成绩，最终报告由评价者人工确认。

## 注意
本包是按用户澄清后的目标整理的实施草案。课程 PPT 的原始逐条条款、教师最新补充要求、Harness 当前版本接口仍需在正式实现前核对。项目适配内容不得把推测当作事实。
