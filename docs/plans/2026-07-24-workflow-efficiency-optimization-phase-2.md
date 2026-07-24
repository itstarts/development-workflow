---
文档类型: 实施计划
主题: workflow-efficiency-optimization-phase-2
技术规格: docs/specs/2026-07-24-workflow-efficiency-optimization-phase-2-design.md
技术规格用户批准: 已批准
评审模式: 逐级
计划评审状态: 已通过
计划评审角色: spec-plan-reviewer
计划评审日期: 2026-07-24
---

# 开发工作流效率优化第二阶段实施计划

**目标：** 用最小改动完成意见定向、轻量 checkpoint、批准分离、最小切片、静态只读路由诊断和多 Skill 单次公共扫描。

**架构：** 主要修改现有 Skill 文本和合同测试；共享脚本只保留批量 validator 参数与一次调用，不新增状态、协议或发布工具。

**技术栈：** Python 3.9+ 标准库、Markdown、JSON、TOML、`unittest`、仓库现有 evaluation runner 和官方 validator。

## 全局约束

- 首版必要项：六项已批准行为及其直接测试、评估、公开文档和一次最终独立评审。
- 明确延后项：候选检查复用、统一发布预检、批准内容绑定和任何 checkpoint 持久化。
- 预计影响：五个相关 Skill、三个 reviewer 配置、evaluation evidence、`scripts/check.py`、`scripts/validate_repo.py`、直接根测试和相关文档。
- 不修改 route、requirements 八字段、workflow 十四字段、依赖、plugin 版本、发布事实或正式安装。
- 不 commit、push、merge、tag、release 或安装。

## 验收实施范围

### 关键 E2E 场景

本阶段没有必须单独增加的跨层 E2E。Skill 前向 evaluation、CLI 单元测试、仓库 validator 和 plugin validator 已覆盖真实交接与打包边界。

### 人工验收场景

本阶段没有视觉或主观体验验收。用户对规则是否易懂的确认已经用于收缩范围，但不替代自动验证和独立评审。

### Task 1：删除过度设计机制

**精确文件：**

- Delete: `scripts/release_preflight.py`
- Delete: `scripts/repository_safety.py`
- Delete: `tests/test_release_preflight.py`
- Delete: `tests/test_implementation_approval_handoff.py`
- Modify: `scripts/check.py`
- Modify: `scripts/verify_install.py`
- Modify: 仅服务于上述机制的 tests/evaluations

**接口：**

- Consumes: 当前未提交候选与 v0.1.4 既有脚本。
- Produces: 无 candidate/reuse token、SHA approval envelope、统一发布预检或整仓快照的候选。

**需求与风险追踪：**

- 依据：PRD 验收 10 和非目标。
- 最小实现：撤回本轮新增机制，恢复既有发布与安装验证行为。
- 定向验证：`git diff`、相关根测试和文本搜索。
- 可观察断言：相关脚本、CLI、测试和术语均不存在。

**测试方式：** 删除未形成已发布契约的本轮 WIP，并运行既有回归。

- [ ] 实施：删除复杂机制并清理引用。
- [ ] 验证：确认 `check.py` 只剩批量 validator 小改，`verify_install.py` 回到既有接口。
- [ ] 文档同步：删除 PRD/spec/plan 中对应范围。

### Task 2：实现 owner、P0–P2 与轻量 checkpoint

**精确文件：**

- Modify: `skills/creating-product-requirements/`
- Modify: `skills/creating-development-specs-and-plans/`
- Modify: `skills/generating-development-prompts/`
- Modify: `skills/implementing-bounded-changes/`
- Modify: `.codex/agents/*.toml`
- Modify: 对应 tests/evaluations、`docs/agent-development.md`

**接口：**

- Consumes: 现有 finding 分类、P2 边界和风险匹配评审。
- Produces: 唯一 `处理对象` 和四项轻量 checkpoint。

**需求与风险追踪：**

- 依据：PRD 验收 1～4。
- 最小实现：只增加四值 owner、触发条件和四项 checkpoint 文本合同。
- 定向验证：四个 Skill 合同测试与 reviewer root contract。
- 可观察断言：owner 不改变分类/P0–P2/verdict；checkpoint 无状态机。

**测试方式：** 使用已保存 owner RED 与直接合同测试，最小 GREEN 后运行相关 Skill 测试。

- [ ] 实施：统一 Skill、角色和模板文字。
- [ ] 验证：运行对应合同测试。
- [ ] 文档同步：更新公开 reviewer 说明。

### Task 3：分开 spec 批准和实施批准

**精确文件：**

- Modify: `skills/creating-development-specs-and-plans/`
- Modify: `skills/generating-development-prompts/`
- Modify: 对应 tests/evaluations

**接口：**

- Consumes: 现有 spec/plan 审批和普通会话上下文。
- Produces: `standard` 两个无默认值选择；`full` 独立实施批准请求。

**需求与风险追踪：**

- 依据：PRD 验收 5。
- 最小实现：只使用明确用户语句和普通交接文本。
- 定向验证：两个 Skill 的合同测试与简化前向场景。
- 可观察断言：无 SHA、envelope、新字段或持久状态。

**测试方式：** 调整原 approval RED 为“未分开询问”的行为判据，再运行最小 GREEN。

- [ ] 实施：删除代码级 approval normalization，保留文字门禁。
- [ ] 验证：运行 spec/prompt tests。
- [ ] 文档同步：更新工作流说明。

### Task 4：最小切片、静态诊断和批量验证

**精确文件：**

- Modify: `skills/implementing-bounded-changes/SKILL.md`
- Modify: `skills/routing-development-workflows/`
- Modify: `scripts/check.py`
- Modify: `scripts/validate_repo.py`
- Modify: 对应 tests/evaluations

**接口：**

- Consumes: 现有 scope card、router handoff、重复 `--skill`。
- Produces: 三项最小切片、四类暂停触发器、静态 read-only diagnosis 和单个 `repository-validator:batch`。

**需求与风险追踪：**

- 依据：PRD 验收 6～9。
- 最小实现：bounded Skill 增加一段规则；router 不增加工具；validator 只扩展 repeatable args。
- 定向验证：bounded/routing Skill tests、`tests.test_check`、`tests.test_evidence_freshness`。
- 可观察断言：过度设计触发器先暂停；unknown→standard；公共扫描只运行一次。

**测试方式：** bounded 触发器已有真实 RED；其它行为保留并简化现有 RED/contract。

- [ ] 实施：完成三处最小修改。
- [ ] 验证：运行直接测试和两个 Skill 定向门。
- [ ] 文档同步：更新 `docs/workflow.md`。

### Task 5：新鲜证据、整体评审和完成门

**精确文件：**

- Modify: `evaluations/<affected-skill>/green/`
- Modify: `evaluations/registry.json`
- Modify: 必要的公开文档

**接口：**

- Consumes: 最新完整 diff、RED/GREEN、直接测试和定向门。
- Produces: 一次独立整体 verdict 和最终验证结果。

**需求与风险追踪：**

- 依据：仓库 Skill 修改与中等以上任务规则。
- 最小实现：受影响 Skill 各自获得必要 GREEN；一名未参与实现的 reviewer 检查完整候选，不逐任务重复评审。
- 定向验证：`.venv/bin/python scripts/check.py --skill <五个受影响 Skill>`；共享脚本直接根测试。
- 可观察断言：无 `BLOCKING_IN_SCOPE` 后写回批准状态，再运行一次 `--full`。

**测试方式：** 新鲜前向证据、定向门、独立评审、一次完整门。

- [ ] GREEN：运行必要隔离前向 case 并保存脱敏结果。
- [ ] 定向验证：一次多 Skill 门。
- [ ] 独立评审：覆盖最新完整 diff、plugin 打包与安装边界。
- [ ] 完整门：批准写回后运行一次 `scripts/check.py --full`。

## 实施评审策略

- 本任务只做一次最终独立评审，不因 Task 或 Skill 数量增加评审次数。
- 当前没有需要中间评审的独立高风险基础，因此不设置中间 checkpoint。
- reviewer findings 使用三类分类、P0–P2 和唯一处理对象；只修复 `BLOCKING_IN_SCOPE`。

## 最终验证

1. 运行受影响 Skill 测试和共享脚本直接根测试。
2. 运行必要 GREEN evaluation。
3. 运行一次五 Skill 定向门。
4. 独立 reviewer 检查最新完整 diff。
5. 写回批准状态后运行一次完整门。
6. 保留未执行的 commit、push、release、安装状态，不把它们表述为完成。
