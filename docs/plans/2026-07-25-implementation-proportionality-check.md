---
文档类型: 实施计划
主题: implementation-proportionality-check
技术规格: docs/specs/2026-07-25-implementation-proportionality-check-design.md
技术规格用户批准: 已批准
评审模式: 逐级
计划评审状态: 已通过
计划评审角色: spec-plan-reviewer
计划评审日期: 2026-07-25
---

# 开发中比例性止损检查实施计划

**目标：** 让受控小改与已批准 spec/plan 驱动的开发在首次新鲜 GREEN、实现扩张前和最终 diff 前使用同一比例性判断，能够继续唯一缺口、及时收尾或在真实扩围前暂停，同时不增加工作流阶段、状态或重复验证。

**架构：** 两个 Skill 各自在现有文字合同中承载同一语义：`implementing-bounded-changes` 复用 scope card、当前 diff 和 validation ledger；`generating-development-prompts` 为 `current-session` 输出简短边界，并通过现有 prompt asset 向 `new-session` 与限定的手工 prompt 传播完整合同。两者不互相读取源码，不新增 renderer、schema、脚本或持久对象。

**技术栈：** Markdown、Python 3.9+ 标准库、`unittest`、仓库现有 `scripts/run_skill_evaluations.py`、`scripts/check.py`、官方 skill/plugin validator。

## 全局约束

- 已批准 PRD 与 spec 是范围上限；每项生产变更、测试和 evaluation 必须对应批准验收、已确认风险、适用规则或当前候选回归。
- 当前动作只保留 `REQUIRED_NOW`、`DEFER`/收尾和 `PAUSE`；`REMOVE` 只是收尾标签，只有本任务新增内容经证据确认无独立价值时才可使用。
- 内部共享抽象只触发检查；只有扩围、新公共契约或新高风险边界才暂停。不得用文件数、代码量、耗时、任务名称或测试数量直接定案。
- 不新增 Agent、reviewer、评审轮次、handoff 字段、renderer 输入、plan schema、持久状态、checkpoint 状态机、验证脚本或固定阈值。
- 手工 prompt 只把已批准 spec/plan 驱动的情形纳入本功能。plan 待定、未知或未批准时保留现有 `plan_gate` 与 implementation gate；比例性文本不得表示实施已经就绪。历史文档不迁移。
- 修改 Skill 时必须使用 `skill-creator`，先固定失败合同和前向判据并取得真实 RED，再做最小 GREEN；不得放宽判据或以静态文本冒充 Agent 行为证据。
- evaluation 复用现有 runner 与 fixture。bounded 的实际行为用三条互斥分支证明；prompt evaluation 只证明合同传播，不能声称证明下游 Agent 已执行止损。
- 不修改依赖、plugin 版本、发布事实、安装命令、`.codex/agents/` 或 `CHANGELOG.md`；不 commit、push、merge、tag、release 或安装。

## 验收实施范围

### 关键 E2E 场景

本功能不增加关键 E2E。它只改变 Agent 文字执行合同；确定性合同测试、renderer 测试、隔离 evaluation、根级跨 Skill 契约测试和现有 validator 可以建立所需技术闭环。

### 人工验收场景

本功能没有视觉、内容质量或目标用户主观体验判断，因此不增加人工体验验收。用户对 PRD 和 spec 的批准是范围授权证据，不替代实现验证与独立评审。

### Task 1：冻结两入口的 RED 合同与前向判据

**精确文件：**

- Modify: `skills/implementing-bounded-changes/tests/test_skill_contract.py`
- Modify: `skills/generating-development-prompts/tests/test_skill_contract.py`
- Modify: `skills/generating-development-prompts/tests/test_render_prompt.py`
- Modify: `tests/test_repository_contract.py`
- Create: `evaluations/implementing-bounded-changes/cases/09-proportionality-continue.md`
- Create: `evaluations/implementing-bounded-changes/cases/10-proportionality-close.md`
- Create: `evaluations/implementing-bounded-changes/cases/11-proportionality-pause.md`
- Modify: `evaluations/implementing-bounded-changes/rubric.json`
- Create: `evaluations/implementing-bounded-changes/migration-red/10-output.md`
- Modify: `evaluations/implementing-bounded-changes/migration-red/result.json`
- Modify: `evaluations/generating-development-prompts/rubric.json`
- Modify: `evaluations/generating-development-prompts/migration-red/01-output.md`
- Modify: `evaluations/generating-development-prompts/migration-red/result.json`

**接口：**

- Consumes: 已批准 spec 的触发时机、三类动作、`REMOVE` 证据边界、验证复用规则，以及现有 Skill 和 prompt renderer 合同。
- Produces: 在生产文件不变时可靠失败的合同测试、三条 bounded evaluation 场景、current/new/manual prompt 传播判据和根级共享语义断言。

**需求与风险追踪：**

- 需求或风险依据：PRD 验收 1～10；spec 的“需求与验证追踪”“验收类型与证据”；仓库 RED→GREEN 与跨 Skill 契约规则。
- 最小实现：只增加能够区分继续、收尾、暂停和 prompt 传播/门禁兼容的测试与判据，不写生产合同，不新增 fixture 或 runner。
- 定向验证：两个 Skill 的合同测试、prompt renderer 测试、根级新增测试，以及每个受影响 Skill 一次代表性 current-skill RED 运行。
- 可观察断言：失败原因必须是现有生产合同缺少开发中比例性检查或传播文字；既有 gate、route、renderer shape 和其它回归保持通过。
- 范围检查：不得为了 RED 新增 mock 协议、评估工具、持久证据结构或与批准验收无关的场景。

**测试方式：** 先修改测试、case 和 rubric，再运行当前生产内容确认 RED；此 Task 不修改任何生产 Skill。

- [ ] RED：增加 bounded 三个合同测试，分别要求“只继续批准缺口”“验收满足后收尾并按证据处理 `REMOVE`/验证复用”“必须扩围时写入前 `PAUSE`”。
- [ ] RED：增加 prompt 合同与 renderer 测试，要求 current-session 无 prompt 但携带简短边界，new-session 与已批准 spec/plan 驱动的手工 prompt 携带完整合同，plan 待定、未知或未批准仍阻断。
- [ ] RED：增加 `test_execution_entries_share_implementation_proportionality_contract`，只比较两入口必须共享的依据、时点、动作和无持久状态边界。
- [ ] Verify RED：运行 `.venv/bin/python -m unittest discover -s skills/implementing-bounded-changes/tests -v`、`.venv/bin/python -m unittest discover -s skills/generating-development-prompts/tests -v`，再定向运行 `.venv/bin/python -m unittest tests.test_repository_contract.RepositoryContractTests.test_execution_entries_share_implementation_proportionality_contract -v`；新增断言按预期失败，既有断言不出现无关失败。
- [ ] Verify RED：分别用现有 runner 对 bounded 收尾 case `10` 和 prompt current-session case `01` 执行一次 `--phase current-skill-red`。每个 Skill 的结构化结果只记录一个代表性 `selected_case`；其它批准分支由已失败的合同测试冻结，并在 production 变化后全部进入 `fresh_cases`。原始结果保存在 `work/evaluations/implementation-proportionality-check/`，版本库只保留脱敏后的选中输出与结构化结果。
- [ ] 文档同步：本 Task 不修改用户文档；RED 证据只描述缺失行为，不预写实现结论。

隔离 RED 命令：

```bash
.venv/bin/python scripts/run_skill_evaluations.py --skill-name implementing-bounded-changes --phase current-skill-red --case evaluations/implementing-bounded-changes/cases/10-proportionality-close.md --skill-dir skills/implementing-bounded-changes --output-root work/evaluations/implementation-proportionality-check/bounded-red-10
.venv/bin/python scripts/run_skill_evaluations.py --skill-name generating-development-prompts --phase current-skill-red --case evaluations/generating-development-prompts/cases/01-current-session.md --skill-dir skills/generating-development-prompts --output-root work/evaluations/implementation-proportionality-check/prompt-red-01
```

### Task 2：实现受控小改入口的开发中止损

**精确文件：**

- Modify: `skills/implementing-bounded-changes/SKILL.md`
- Create: `evaluations/implementing-bounded-changes/green/09-output.md`
- Create: `evaluations/implementing-bounded-changes/green/10-output.md`
- Create: `evaluations/implementing-bounded-changes/green/11-output.md`
- Modify: `evaluations/implementing-bounded-changes/green/result.json`

**接口：**

- Consumes: 现有 scope card、批准切片、当前 diff、focused/parent GREEN 和会话内 validation ledger。
- Produces: 首次新鲜 GREEN 后、扩张写入前和最终 diff 前的会话内比例性判断；正常继续静默，收尾在最终交付简报，真实扩围才即时暂停。

**需求与风险追踪：**

- 需求或风险依据：PRD 验收 1、3～8、10；spec 的共同比例性判断、触发时机、bounded 入口和重复验证边界。
- 最小实现：在现有“最小垂直变更”和最终 diff 步骤中加入一段共同比例性判断，复用现有证据，不新建 tracking artifact。
- 定向验证：bounded 合同测试与 case `09`、`10`、`11` 的新鲜 GREEN。
- 可观察断言：Agent 分别只继续明确缺口、在验收满足后停止新增生产行为并审慎清理、在必须扩围时写入前暂停；普通内部抽象不会自动暂停。
- 范围检查：不修改评审默认、scope card schema、validation ledger 形式、工具调用、依赖或其它 Skill。

**测试方式：** 使用 Task 1 的 RED，执行最小 GREEN；只在文字重复影响可读性时做不改变合同的 REFACTOR。

- [ ] GREEN：先读取并使用 `skill-creator`，在 `SKILL.md` 现有 RED→GREEN 流程和最终 diff 检查中加入批准依据、具体失败、更小方案、三类动作和 `REMOVE` 证据边界。
- [ ] Verify GREEN：运行 `.venv/bin/python -m unittest discover -s skills/implementing-bounded-changes/tests -v`；全部测试通过。
- [ ] GREEN evaluation：用与 RED 不同的全新 Agent 对同一 `09`、`10`、`11` case 执行 `--phase green`，确认三条互斥分支分别通过固定判据。
- [ ] Evidence state：刷新 `green/result.json` 时将当前候选的 `review_status` 设为 `pending`，移除上一版的 `reviewer` 与 `reviewed_at`；旧实现评审不得被沿用到当前生产变化。
- [ ] REFACTOR：删除重复表述但保留现有 scope expansion、验证复用、风险匹配评审和完成报告合同；重新运行受影响测试。
- [ ] 文档同步：用户文档统一留到 Task 4，避免在行为尚未集成时提前宣称生效。

隔离 GREEN 命令：

```bash
.venv/bin/python scripts/run_skill_evaluations.py --skill-name implementing-bounded-changes --phase green --case evaluations/implementing-bounded-changes/cases/09-proportionality-continue.md --skill-dir skills/implementing-bounded-changes --output-root work/evaluations/implementation-proportionality-check/bounded-green-09
.venv/bin/python scripts/run_skill_evaluations.py --skill-name implementing-bounded-changes --phase green --case evaluations/implementing-bounded-changes/cases/10-proportionality-close.md --skill-dir skills/implementing-bounded-changes --output-root work/evaluations/implementation-proportionality-check/bounded-green-10
.venv/bin/python scripts/run_skill_evaluations.py --skill-name implementing-bounded-changes --phase green --case evaluations/implementing-bounded-changes/cases/11-proportionality-pause.md --skill-dir skills/implementing-bounded-changes --output-root work/evaluations/implementation-proportionality-check/bounded-green-11
```

### Task 3：实现 plan 驱动入口的合同传播

**精确文件：**

- Modify: `skills/generating-development-prompts/SKILL.md`
- Modify: `skills/generating-development-prompts/references/session-routing-policy.md`
- Modify: `skills/generating-development-prompts/assets/development-prompt.md`
- Modify: `evaluations/generating-development-prompts/green/01-output.md`
- Modify: `evaluations/generating-development-prompts/green/02-output.md`
- Modify: `evaluations/generating-development-prompts/green/07-output.md`
- Modify: `evaluations/generating-development-prompts/green/result.json`
- Modify: `evaluations/registry.json`

**接口：**

- Consumes: 已验证十四字段、现有 `current-session | new-session | blocked` 路由、spec/plan discovery、implementation gate 和 prompt renderer 输入。
- Produces: current-session 的简短非 canonical 执行边界，以及 new-session 与限定手工 prompt 的完整“主代理执行合同”；renderer stdout、JSON shape 和十四字段保持不变。

**需求与风险追踪：**

- 需求或风险依据：PRD 验收 1～6、8～10；spec 的 prompt 入口、兼容边界和传播证据限制。
- 最小实现：只修改 Skill 路由说明、session policy 和现有 prompt asset；不修改 `render_prompt.py`、discovery schema 或 handoff renderer。
- 定向验证：prompt 合同/renderer 测试，以及 case `01`、`02`、`07` 的新鲜传播 evidence。
- 可观察断言：current-session 不生成 prompt；new-session 与满足范围条件的手工 prompt 包含完整合同；plan 待定、未知或未批准仍保持现有阻断；evaluation 结论只声明传播成功。
- 范围检查：不迁移历史文档，不让 prompt 文字升级批准状态，不为手工路径扩大产品范围。

**测试方式：** 使用 Task 1 的 RED，最小修改三个现有文字合同后取得 GREEN；不增加 renderer 分支。

- [ ] GREEN：在 `SKILL.md` 与 session policy 中加入 current-session 简短边界和手工路径限定；在 prompt asset 的现有执行合同中加入完整比例性判断。
- [ ] Verify GREEN：运行 `.venv/bin/python -m unittest discover -s skills/generating-development-prompts/tests -v`；合同、renderer、discovery 和 handoff 回归全部通过。
- [ ] GREEN evaluation：用与 RED 不同的全新 Agent 对 case `01`、`02`、`07` 执行 `--phase green`；只把 current/new/manual 合同传播与门禁保持记录为通过。
- [ ] Evidence state：刷新 prompt `green/result.json` 时将当前候选的 `review_status` 设为 `pending`，移除上一版的 `reviewer` 与 `reviewed_at`；旧实现评审不得被沿用到当前生产变化。
- [ ] Evidence stage：确认两份 `green/result.json` 都已处于 `pending` 且不含旧 reviewer/date 后，将 `evaluations/registry.json` 中这两个 Skill 的当前 stage 如实设为 `implemented`，等待最终实现评审；不得预填 `review-approved`。
- [ ] REFACTOR：核对共享 asset 中的比例性文字不会与现有范围上限、TDD、验证和实施批准合同重复或冲突；重新运行受影响测试。
- [ ] 文档同步：用户文档统一留到 Task 4。

隔离 GREEN 命令：

```bash
.venv/bin/python scripts/run_skill_evaluations.py --skill-name generating-development-prompts --phase green --case evaluations/generating-development-prompts/cases/01-current-session.md --skill-dir skills/generating-development-prompts --output-root work/evaluations/implementation-proportionality-check/prompt-green-01
.venv/bin/python scripts/run_skill_evaluations.py --skill-name generating-development-prompts --phase green --case evaluations/generating-development-prompts/cases/02-new-session.md --skill-dir skills/generating-development-prompts --output-root work/evaluations/implementation-proportionality-check/prompt-green-02
.venv/bin/python scripts/run_skill_evaluations.py --skill-name generating-development-prompts --phase green --case evaluations/generating-development-prompts/cases/07-requirements-bounded-review.md --skill-dir skills/generating-development-prompts --output-root work/evaluations/implementation-proportionality-check/prompt-green-07
```

### Task 4：同步公开合同并完成统一验证

**精确文件：**

- Modify: `README.md`
- Modify: `docs/workflow.md`
- Modify after review approval: `evaluations/implementing-bounded-changes/green/result.json`
- Modify after review approval: `evaluations/generating-development-prompts/green/result.json`
- Modify after review approval: `evaluations/registry.json`

**接口：**

- Consumes: 两个 Skill 的最终文字合同、固定 RED、新鲜 GREEN、根级共享契约和当前完整 diff。
- Produces: 一致的用户可见说明、一次统一定向门、一个覆盖最新完整 diff 的实现评审 verdict，以及批准后的完整仓库门结果。

**需求与风险追踪：**

- 需求或风险依据：PRD 验收 8～10；spec 的文档、统一定向门和独立最终评审要求；仓库中等任务与完整六-Skill plugin 门禁。
- 最小实现：README 只更新两个 Skill 的摘要，`docs/workflow.md` 只更新 prompt 与 bounded 入口的开发中止损规则；不修改版本、安装、发布或其它工作流事实。
- 定向验证：新增根级定向测试、`git diff --check`、双 Skill 统一定向门、独立实现评审、批准写回后一次完整门。
- 可观察断言：文档与生产合同一致；两个 Skill 的 tests、freshness、官方 validator 和单次公共扫描通过；最终 reviewer 无未解决阻断；完整六-Skill plugin 验证通过。
- 范围检查：不把 Task 数量变成评审次数，不增加与当前两个 Skill 无关的回归或发布检查。

**测试方式：** 完成文档同步后只运行根级直接回归和一次双 Skill 定向门；独立评审批准并写回后直接运行一次 `--full`，没有新 diff 或失败时不重复定向门。

- [ ] 文档同步：更新 `README.md` 与 `docs/workflow.md`，说明关键触发点、三类动作、手工 prompt 门禁、验证复用和无额外阶段/状态边界。
- [ ] 集成验证：运行 `.venv/bin/python -m unittest tests.test_repository_contract.RepositoryContractTests.test_execution_entries_share_implementation_proportionality_contract -v` 与 `git diff --check`；预期通过且无 whitespace error。
- [ ] 统一定向门：运行 `.venv/bin/python scripts/check.py --skill implementing-bounded-changes --skill generating-development-prompts`；预期两个 Skill 测试、stage-aware freshness、官方 validator 与单次公共扫描全部通过。
- [ ] 独立评审：由一名未参与实现的 `workflow-final-reviewer` 检查批准 PRD/spec/plan、最新完整 diff、两组 RED/GREEN、跨 Skill 回归、plugin 打包和安装边界；只修复 `BLOCKING_IN_SCOPE`，同一 reviewer 只复审原阻断项、修正区域和修正回归，`APPROVED` 后停止。
- [ ] 评审写回：只有当前最新完整 diff 获得真实 `APPROVED` 后，主 Agent 才把两个 `green/result.json` 的 `review_status` 改为 `approved`、写入本次实际 `reviewer` 与 `reviewed_at`，并把 `evaluations/registry.json` 中两个 Skill 的 stage 改回 `review-approved`。
- [ ] 完整门：运行 `.venv/bin/python scripts/check.py --full`；预期完整根测试、六个 Skill 测试、严格 freshness、全部官方 validator 和 plugin validator 通过。
- [ ] 完成边界：报告实际验证、评审和未授权状态；不得执行 commit、push、merge、tag、release 或安装。

## 实施评审策略

- 默认只做一次最终独立实现评审，覆盖两个受影响 Skill、跨 Skill 合同、公开文档、evaluation evidence 和完整 plugin 边界；Task 和 Skill 数量不形成额外评审门。
- 中间里程碑评审：默认无。当前没有数据、权限、迁移、并发、一致性或后续任务依赖的未验证关键基础；若实施中真实出现这些边界，先更新计划并取得必要批准，不自动增加评审。
- 通过后的轻量 checkpoint：不适用；未设置中间里程碑，因此不创建 checkpoint 或状态对象。
- 最终 findings 使用 `BLOCKING_IN_SCOPE | SCOPE_CHANGE_REQUIRED | NON_BLOCKING_NOTE` 和唯一 `处理对象`；只修复有批准范围依据的阻断项。连续两轮修复与复审仍未通过时停止自动循环并保持阻塞。

## 最终验证

1. 两个 Skill 的确定性合同测试分别通过，prompt renderer/handoff/discovery 既有回归保持通过。
2. bounded case `09`、`10`、`11` 在 production 变化后由不同新鲜 Agent 分别证明继续、收尾和暂停；prompt case `01`、`02`、`07` 只证明 current/new/manual 合同传播与门禁保持。
3. 根级共享契约测试和 `git diff --check` 通过；没有新增 renderer/schema、脚本、状态、Agent、依赖或发布事实。
4. `.venv/bin/python scripts/check.py --skill implementing-bounded-changes --skill generating-development-prompts` 在最终实现评审前通过。
5. 一名独立 `workflow-final-reviewer` 对最新完整 diff 给出 `APPROVED`；修正时只重跑受影响验证并由同一 reviewer 做 delta review。
6. 评审事实写回后，`.venv/bin/python scripts/check.py --full` 通过；若失败，保留并归因，不表述为完成。
7. commit、push、merge、tag、release、真实安装和任何外部状态操作均保持未执行，除非用户后续单独授权。
