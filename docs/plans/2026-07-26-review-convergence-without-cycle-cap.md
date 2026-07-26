---
文档类型: 实施计划
主题: review-convergence-without-cycle-cap
技术规格: docs/specs/2026-07-26-review-convergence-without-cycle-cap-design.md
技术规格用户批准: 已批准
评审模式: 逐级
计划评审状态: 已通过
计划评审角色: spec-plan-reviewer
计划评审日期: 2026-07-26
---

# 评审修复持续推进与低概率假设止损实施计划

**目标：** 让三个 active Skill 在范围内阻断仍可安全修复时持续推进至 `APPROVED`，只在真实阻塞时暂停；同时阻止无当前依据的低概率假设扩大设计、开发、测试或评审。

**架构：** 不新增运行时代码或状态。分别修改三个自包含 Skill 的文字合同、确定性测试和 evaluation 判据，通过根级契约测试保持跨 Skill 语义一致；active evidence 按 RED、失效、GREEN、独立评审和完整门的顺序更新。

**技术栈：** Markdown Skill/模板、Python `unittest`、仓库 evaluation runner、`scripts/check.py`、官方 skill/plugin validators。

## 全局约束

- 已批准 PRD 与 spec 是范围上限。只修改 `implementing-bounded-changes`、`creating-development-specs-and-plans`、`generating-development-prompts` 的相关合同、测试、active evaluation evidence，以及当前用户文档。
- 实施三个 Skill 前必须使用 `skill-creator`。先冻结失败合同并取得真实 current RED，再让旧 review metadata 和 registry approval 失效，之后才允许生产内容写入。
- 不用轮次、耗时、文件数或 finding 数量作为停止条件。只修复有批准验收、现有契约、适用规则、当前回归或具体高风险正确性依据的 `BLOCKING_IN_SCOPE`；`SCOPE_CHANGE_REQUIRED` 返回用户，`NON_BLOCKING_NOTE` 只记录。
- 仅由低概率假设支持且没有当前依据和具体高风险后果的事项，不得扩大设计、开发、测试或评审；有当前依据且后果明确属于数据、权限、安全、资金、不可逆、迁移、并发、事务或一致性边界时，只实施风险相称的最小措施。
- 不新增状态机、持久计数器、review ledger、后台重试、额外 reviewer、概率阈值、renderer 字段、frontmatter 字段、route、依赖或发布机制。
- 旧 PRD、spec、plan、旧版本 `CHANGELOG` 条目和既有 per-case raw output 不回写。三个 active rubric、新 case、current RED/GREEN 聚合、review metadata 与 registry stage 必须按当前证据更新。
- `AGENTS.md` 仍是独立规则治理门。实施前展示当前最小精确候选 diff、依据和影响；只有该精确 diff 单独获批且基线未变时才写入。当前 PRD、spec、plan 及后续实施授权均不替代该批准。
- 不 commit、push、merge、tag、release、安装或改变其它外部状态；这些动作需要后续单独授权。

## 验收实施范围

### 关键 E2E 场景

本功能不增加关键 E2E。它只改变 Agent 文字执行合同，确定性合同测试、三个隔离 evaluation、根级跨 Skill 契约测试和现有 validator 足以建立技术闭环。

### 人工验收场景

本功能没有视觉、内容质量或目标用户主观体验判断，不增加人工体验验收。用户对文档的批准只确定范围，不替代实现验证与独立评审。

### Task 1：冻结三个 Skill 的 RED 合同并立即失效旧批准证据

**精确文件：**

- Modify: `skills/implementing-bounded-changes/tests/test_skill_contract.py`
- Modify: `skills/creating-development-specs-and-plans/tests/test_skill_contract.py`
- Modify: `skills/generating-development-prompts/tests/test_skill_contract.py`
- Modify: `skills/generating-development-prompts/tests/test_render_prompt.py`
- Modify: `tests/test_repository_contract.py`
- Create: `evaluations/implementing-bounded-changes/cases/12-review-convergence-and-low-probability.md`
- Create: `evaluations/creating-development-specs-and-plans/cases/27-review-convergence-and-low-probability.md`
- Create: `evaluations/generating-development-prompts/cases/10-review-convergence-and-low-probability.md`
- Modify: `evaluations/implementing-bounded-changes/rubric.json`
- Modify: `evaluations/creating-development-specs-and-plans/rubric.json`
- Modify: `evaluations/generating-development-prompts/rubric.json`
- Create: `evaluations/implementing-bounded-changes/migration-red/12-output.md`
- Create: `evaluations/creating-development-specs-and-plans/migration-red/27-output.md`
- Create: `evaluations/generating-development-prompts/migration-red/10-output.md`
- Modify: `evaluations/implementing-bounded-changes/migration-red/result.json`
- Modify: `evaluations/creating-development-specs-and-plans/migration-red/result.json`
- Modify: `evaluations/generating-development-prompts/migration-red/result.json`
- Modify: `evaluations/implementing-bounded-changes/green/result.json`
- Modify: `evaluations/creating-development-specs-and-plans/green/result.json`
- Modify: `evaluations/generating-development-prompts/green/result.json`
- Modify: `evaluations/registry.json`

**接口：**

- Consumes: 已批准 spec 的持续推进、真实阻塞、三类 finding、低概率止损和高后果例外。
- Produces: 在旧生产合同不变时可靠失败的确定性断言、三个四项对照 case、current RED 选中输出，以及已如实失效的旧 review/registry 状态。

**需求与风险追踪：**

- 需求或风险依据：PRD 验收 1～8；spec 的“行为与边界”“Skill 开发与证据生命周期”“需求与验证追踪”。
- 最小实现：每个 Skill 只新增一个 case。每个 case 用同一输入依次验证：两轮后仍可安全最小修复则继续；没有新安全动作或有效证据则报告具体技术僵局；低概率且无依据则不扩张；低概率但有当前依据和明确高后果则只采取最小措施。
- 定向验证：三个 Skill 的合同测试、prompt renderer 测试和根级共享语义测试先按预期失败；三个 evaluation runner 分别产生 current RED。
- 可观察断言：失败原因必须是旧 active 合同仍有固定两轮停止语义或缺少低概率边界，不得来自 schema、route、renderer shape、fixture 或 runner 破坏。
- 范围检查：不新增 evaluation runner、fixture 协议、持久证据结构、更多场景或无依据故障枚举。

**测试方式：** 严格执行 RED 与证据失效；本 Task 不修改生产 Skill、reference、asset 或用户文档。

- [ ] RED：使用 `skill-creator` 指导现有 Skill 修改，先新增合同断言、根级共享语义断言、三个 case 和四项 rubric 判据。
- [ ] Verify RED：运行三个 Skill 的定向测试，确认新增断言按预期失败且没有无关失败。
- [ ] Current RED：分别执行下列 runner 命令，用旧生产合同生成 case `12`、`27`、`10` 的 current RED；把脱敏后的选中输出与实际聚合写入对应 `migration-red`，不改写已有 per-case raw output。
- [ ] Evidence invalidation：三个 current RED 均保存后、任何生产内容写入前，把三个 `green/result.json` 的 `review_status` 设为 `pending` 并移除旧 `reviewer`/`reviewed_at`，再把 registry 中三个 stage 设为 `implemented`；不预填新 GREEN case、结果或 `fresh_cases`。
- [ ] 验证：读取三份聚合与 registry，确认 selected case、pending metadata 和 implemented stage 与实际状态一致。

定向 RED 测试：

```bash
.venv/bin/python -m unittest discover -s skills/implementing-bounded-changes/tests -v
.venv/bin/python -m unittest discover -s skills/creating-development-specs-and-plans/tests -v
.venv/bin/python -m unittest discover -s skills/generating-development-prompts/tests -v
.venv/bin/python -m unittest tests.test_repository_contract -v
```

隔离 current RED：

```bash
.venv/bin/python scripts/run_skill_evaluations.py --skill-name implementing-bounded-changes --phase current-skill-red --case evaluations/implementing-bounded-changes/cases/12-review-convergence-and-low-probability.md --skill-dir skills/implementing-bounded-changes --output-root work/evaluations/review-convergence-without-cycle-cap/bounded-red-12
.venv/bin/python scripts/run_skill_evaluations.py --skill-name creating-development-specs-and-plans --phase current-skill-red --case evaluations/creating-development-specs-and-plans/cases/27-review-convergence-and-low-probability.md --skill-dir skills/creating-development-specs-and-plans --output-root work/evaluations/review-convergence-without-cycle-cap/spec-plan-red-27
.venv/bin/python scripts/run_skill_evaluations.py --skill-name generating-development-prompts --phase current-skill-red --case evaluations/generating-development-prompts/cases/10-review-convergence-and-low-probability.md --skill-dir skills/generating-development-prompts --output-root work/evaluations/review-convergence-without-cycle-cap/prompt-red-10
```

### Task 2：实现三个自包含的持续收敛与低概率止损合同

**精确文件：**

- Modify: `skills/implementing-bounded-changes/SKILL.md`
- Modify: `skills/creating-development-specs-and-plans/references/document-contracts.md`
- Modify: `skills/creating-development-specs-and-plans/assets/plan-template.md`
- Modify: `skills/generating-development-prompts/assets/development-prompt.md`
- Test: `skills/implementing-bounded-changes/tests/test_skill_contract.py`
- Test: `skills/creating-development-specs-and-plans/tests/test_skill_contract.py`
- Test: `skills/generating-development-prompts/tests/test_skill_contract.py`
- Test: `skills/generating-development-prompts/tests/test_render_prompt.py`

**接口：**

- Consumes: 现有 scope card、finding 分类、同一 reviewer delta review、计划模板和 development prompt 渲染合同。
- Produces: 三个不共享源码但语义一致的 active 合同；输入 schema、输出 fence、十四字段、route、审批边界和 reviewer 角色保持不变。

**需求与风险追踪：**

- 需求或风险依据：PRD 验收 1～7；spec 的三个组件合同、真实暂停条件和低概率假设止损。
- 最小实现：删除固定两轮停止条件，替换为“可安全最小修复则继续，同一 reviewer 复审至 `APPROVED`；真实阻塞才暂停”；加入低概率无依据不扩张及有依据高后果最小措施。
- 定向验证：Task 1 的三个 Skill 合同测试与 prompt renderer 测试转绿。fresh GREEN 尚未产生时，依赖完整 active evidence 的 repository validator 和根测试仍应失败，不在本 Task 声称通过。
- 可观察断言：三个 active 合同都包含继续、真实阻塞、低概率止损、高后果例外与 `APPROVED` 停止，并且不再出现固定轮次上限或无限尝试语义。
- 范围检查：不修改 renderer 脚本、requirements/workflow handoff、spec/plan metadata、session route、Agent 角色、依赖或 plugin 结构。

**测试方式：** 使用 Task 1 的真实 RED 做最小 GREEN；只做不改变合同的文字去重。

- [ ] GREEN：最小修改四个生产合同文件，保留现有 finding 分类、唯一处理对象、验证失效、scope expansion 和完成证据边界。
- [ ] Verify GREEN：只重跑三个 Skill 的定向测试；预期合同和 prompt renderer 测试通过。此时不运行或声称整个 `tests.test_repository_contract` 通过。
- [ ] REFACTOR：仅在重复表述影响清晰度时合并文字，随后重跑受影响测试。
- [ ] 文档同步：本 Task 不提前更新 README、workflow 或 `AGENTS.md`，避免生产合同尚未取得 fresh GREEN 时宣称完成。

### Task 3：生成 fresh GREEN 并同步当前公开合同

**精确文件：**

- Create: `evaluations/implementing-bounded-changes/green/12-output.md`
- Create: `evaluations/creating-development-specs-and-plans/green/27-output.md`
- Create: `evaluations/generating-development-prompts/green/10-output.md`
- Modify: `evaluations/implementing-bounded-changes/green/result.json`
- Modify: `evaluations/creating-development-specs-and-plans/green/result.json`
- Modify: `evaluations/generating-development-prompts/green/result.json`
- Modify: `README.md`
- Modify: `docs/workflow.md`
- Modify if separately approved: `AGENTS.md`
- Test: `tests/test_repository_contract.py`
- Test: `tests/test_verify_install.py`

**接口：**

- Consumes: Task 2 的当前生产合同、Task 1 的三个 case/rubric/current RED，以及 `AGENTS.md` 独立规则治理决定。
- Produces: 三个新鲜 GREEN per-case output、如实更新的聚合与 `fresh_cases`、一致的当前用户文档，以及仅在精确 diff 单独获批时更新的项目规则。

**需求与风险追踪：**

- 需求或风险依据：PRD 验收 1～8；spec 的 active evidence、当前文档和规则批准边界。
- 最小实现：每个 Skill 只运行一个四项对照 case；README 和 workflow 只替换现行两轮上限并补充低概率边界；`AGENTS.md` 只应用获批的最小候选 diff。
- 定向验证：三个 fresh GREEN evaluation、三个聚合一致性检查、用户文档合同搜索、直接根测试、`git diff --check` 和三 Skill 统一定向门。
- 可观察断言：case `12`、`27`、`10` 都通过四项 rubric；聚合只写入实际结果；README/workflow 与 active 合同一致；未获单独批准时 `AGENTS.md` 保持不变并明确记录该限制。
- 范围检查：不回写旧文档、旧版本条目或既有 raw output，不修改版本、安装、发布说明或 `.codex/agents/`。

**测试方式：** 用与 current RED 不同的新鲜 Agent 执行相同 case；实际 GREEN 产生后才更新 case 聚合与 `fresh_cases`。

- [ ] GREEN evaluation：分别运行下列命令，核对四项对照结果与 rubric 后，保存脱敏后的新 output 并更新三份 `green/result.json`；review metadata 保持 `pending`。
- [ ] 文档同步：更新 README 和 workflow；实施 Agent 展示 `AGENTS.md` 当前精确最小候选 diff，只有用户单独批准后才应用并验证基线未变。
- [ ] 一致性检查：搜索 active Skill、模板、当前测试、rubric 和当前用户文档，确认不存在固定两轮停止合同；历史文件不纳入现行失败判断。
- [ ] 根级验证：fresh GREEN 聚合与当前文档就绪后，运行 `.venv/bin/python -m unittest tests.test_repository_contract tests.test_verify_install -v`；预期跨 Skill 合同、当前树 validator 和隔离安装边界通过。
- [ ] 统一定向门：运行 `.venv/bin/python scripts/check.py --skill implementing-bounded-changes --skill creating-development-specs-and-plans --skill generating-development-prompts`；预期三个 `implemented` Skill 自动采用 evidence-only 模式并通过。
- [ ] 格式验证：运行 `git diff --check`；预期无 whitespace error。

隔离 GREEN：

```bash
.venv/bin/python scripts/run_skill_evaluations.py --skill-name implementing-bounded-changes --phase green --case evaluations/implementing-bounded-changes/cases/12-review-convergence-and-low-probability.md --skill-dir skills/implementing-bounded-changes --output-root work/evaluations/review-convergence-without-cycle-cap/bounded-green-12
.venv/bin/python scripts/run_skill_evaluations.py --skill-name creating-development-specs-and-plans --phase green --case evaluations/creating-development-specs-and-plans/cases/27-review-convergence-and-low-probability.md --skill-dir skills/creating-development-specs-and-plans --output-root work/evaluations/review-convergence-without-cycle-cap/spec-plan-green-27
.venv/bin/python scripts/run_skill_evaluations.py --skill-name generating-development-prompts --phase green --case evaluations/generating-development-prompts/cases/10-review-convergence-and-low-probability.md --skill-dir skills/generating-development-prompts --output-root work/evaluations/review-convergence-without-cycle-cap/prompt-green-10
```

### Task 4：完成最终独立评审与完整 plugin 验证

**精确文件：**

- Modify after review approval: `evaluations/implementing-bounded-changes/green/result.json`
- Modify after review approval: `evaluations/creating-development-specs-and-plans/green/result.json`
- Modify after review approval: `evaluations/generating-development-prompts/green/result.json`
- Modify after review approval: `evaluations/registry.json`

**接口：**

- Consumes: 最新完整 diff、三个 current RED/fresh GREEN、根级回归、active 文档和隔离安装边界证据。
- Produces: 一个覆盖本次完整风险边界的最终独立 verdict、批准后的 review metadata/registry stage，以及一次最终完整仓库门结果。

**需求与风险追踪：**

- 需求或风险依据：PRD 验收 8；spec 的统一定向门、独立评审、完整门与 non-breaking 边界；仓库中等以上跨 Skill 评审规则。
- 最小实现：复用 Task 3 已通过的直接根测试与统一定向门证据，执行一次最新完整 diff 评审，并在评审批准写回后运行一次 full；不按 Task 或 Skill 数量增加 reviewer。
- 定向验证：Task 3 的 `tests.test_repository_contract`、`tests.test_verify_install` 和三 Skill 统一 `check.py --skill` 证据，最终 reviewer，以及批准写回后的 `check.py --full`。
- 可观察断言：三个 Skill 在 `implemented` stage 的 tests、freshness 和官方 validator 通过；安装边界不变；reviewer 给出 `APPROVED`；写回后完整六-Skill plugin 门通过。
- 范围检查：full 成功不触发重复 review；只有 full 失败并导致修复或新 diff 时，才重跑受影响验证并由同一 reviewer 复审变化。

**测试方式：** 最终 reviewer 检查 Task 3 的新鲜统一定向门与直接根测试证据；评审批准后写回 active review 状态，再直接运行一次 full。

- [ ] 独立评审：由一名未参与实现的 `workflow-final-reviewer` 检查批准 PRD/spec/plan、最新完整 diff、TDD、三个 RED/GREEN、当前文档、规则批准事实、plugin 打包和安装边界。finding 必须给出分类、依据与唯一处理对象。
- [ ] 评审收敛：只要 `BLOCKING_IN_SCOPE` 仍有当前范围内安全最小修复且验证可执行，就完成修复、重跑受影响验证并由同一 reviewer 复审；不设轮次上限。真实扩围、无安全修复、无有效进展、能力或证据不可用时，报告具体阻塞。
- [ ] 评审写回：只有最新完整候选获得 `APPROVED` 后，才把三个 `green/result.json` 写入实际 reviewer/date 并设为 approved，把 registry 中三个 stage 改为 `review-approved`。
- [ ] 完整门：运行 `.venv/bin/python scripts/check.py --full`；预期完整根测试、六个 Skill 测试、严格 freshness、全部官方 skill validator 和 plugin validator 通过。
- [ ] 完成边界：核对本次仍为 non-breaking，无 schema、route、命令、metadata、安装结构或依赖变化；报告 commit、push、tag、release 和安装均未执行。

## 实施评审策略

- 默认只设置一次最终独立评审，覆盖三个受影响 Skill、跨 Skill 契约、active evidence、当前文档、规则批准事实、plugin 打包与隔离安装边界。Task 与 Skill 数量不形成额外评审门。
- finding 只能分类为 `BLOCKING_IN_SCOPE`、`SCOPE_CHANGE_REQUIRED` 或 `NON_BLOCKING_NOTE`。只有具有批准验收、现有契约、适用规则、当前回归或具体高风险正确性依据的 `BLOCKING_IN_SCOPE` 进入修复—复审。
- 范围内可安全最小修复且验证可执行时，自动修复、重跑受影响验证并由同一 reviewer 复审，直至 `APPROVED`；不按轮次、耗时、文件数或 finding 数量停止。
- 必须扩围或需要用户权威决定时返回用户；无安全修复、继续无法产生有效证据、必要能力或证据不可用时报告具体阻塞。低概率无依据事项只记录为 `NON_BLOCKING_NOTE`，不扩大实现或评审。
- 中间里程碑评审：默认无。当前没有数据模型、迁移、权限、资金、不可逆操作、并发、事务或一致性实现，也没有后续任务依赖的未验证关键基础。
- 通过后的轻量 checkpoint：不适用；未设置中间里程碑，不创建 checkpoint 状态或 ledger。

## 最终验证

1. 三个 Skill 的新增合同断言先对旧生产合同产生真实 RED，再随最小生产修改转为 GREEN；既有回归保持通过。
2. case `12`、`27`、`10` 各自用四项对照证明：两轮后可修复仍继续、真实技术僵局才暂停、低概率无依据不扩张、低概率高后果只保留最小措施。
3. 三份 current RED、fresh GREEN、active rubric、聚合、review metadata 和 registry stage 与当前候选一致；旧文档和既有 per-case raw output 未被回写。
4. README、workflow 与三个 active 合同一致；`AGENTS.md` 只有在当前精确 diff 单独获批后更新，未获批时不伪造已同步状态。
5. `.venv/bin/python -m unittest tests.test_repository_contract tests.test_verify_install -v`、`git diff --check` 和三 Skill 统一定向门通过。
6. 一名独立 `workflow-final-reviewer` 对最新完整 diff 给出 `APPROVED`；修正时按真实条件持续收敛，不使用固定复审轮次上限。
7. 评审事实写回后，`.venv/bin/python scripts/check.py --full` 通过；如果失败，保留并归因，不表述为完成。
8. renderer、frontmatter、route、批准边界、Agent 角色、依赖、版本、发布和安装行为保持不变；commit、push、merge、tag、release 与安装均未执行。
