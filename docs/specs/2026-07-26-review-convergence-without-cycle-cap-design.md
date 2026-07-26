---
文档类型: 技术规格
主题: review-convergence-without-cycle-cap
需求文档: docs/requirements/2026-07-26-review-convergence-without-cycle-cap.md
需求主题: review-convergence-without-cycle-cap
需求范围: 功能
需求理解置信度: 99
需求理解确认: 已确认
需求文档用户批准: 已批准
需求文档独立评审: 已通过
技术规格门禁: 已开放
技术规格用户批准: 已批准
技术规格批准日期: 2026-07-26
技术规格独立评审: 已通过
技术规格独立评审角色: spec-plan-reviewer
技术规格独立评审日期: 2026-07-26
---

# 评审修复持续推进与低概率假设止损技术规格

## 目标

把三个现有 Skill 共用的最终评审合同从“连续两轮未通过后机械停止”改为基于真实阻塞条件的持续推进：只要 reviewer 提出的 `BLOCKING_IN_SCOPE` 能在冻结范围内安全、最小、可验证地修复，就由执行 Agent 修复、重跑受影响验证，并交给同一 reviewer 复审，直至 `APPROVED`。

同时把“低概率假设不触发设计和开发”写入受控实施、计划生成和新会话执行合同。仅由低概率假设支持、没有当前依据和具体高风险后果的事项不得扩大设计、实现、测试或评审；低概率但具有明确高风险后果和当前依据的事项仍只实施风险相称的最小措施。

## 非目标

- 不取消必要独立评审，不允许自我批准，也不在缺少 `APPROVED` 或完整验证证据时报告完成。
- 不改变 `BLOCKING_IN_SCOPE | SCOPE_CHANGE_REQUIRED | NON_BLOCKING_NOTE`、处理对象、P0～P2 或 scope card 的现有含义。
- 不增加循环次数、耗时、文件数、finding 数量或概率数值阈值。
- 不新增状态机、持久计数器、review ledger、后台重试、共享运行时代码、额外 reviewer 或共识评审。
- 不修改 renderer JSON、requirements 八字段、workflow 十四字段、spec/plan metadata、route 或批准边界。
- 不回写旧 PRD、旧 spec、旧 plan、旧版本 `CHANGELOG` 条目或既有 per-case raw evaluation 输出。当前聚合结果、current RED 指针、review metadata 和 registry stage 属于活跃验证状态，必须随新证据更新。
- 不修改 commit、push、merge、tag、release、安装或其它外部状态行为。

## 当前证据

- `skills/implementing-bounded-changes/SKILL.md` 当前在最终评审中明确统计 repair-and-review cycle，并在连续两轮未 `APPROVED` 时停止；其合同测试把该上限作为正向要求。
- `skills/creating-development-specs-and-plans/references/document-contracts.md` 和 `assets/plan-template.md` 把相同上限写入所有新计划；`tests/test_skill_contract.py` 要求这些短语存在。
- `skills/generating-development-prompts/assets/development-prompt.md` 把相同上限传播到新会话；Skill 与 renderer 测试均把该行为作为正向要求。
- `AGENTS.md`、`README.md` 与 `docs/workflow.md` 当前向仓库开发者和使用者公开同一两轮上限。
- `.codex/agents/skill-reviewer.toml`、`final-reviewer.toml` 与 `workflow-final-reviewer.toml` 已要求三类 finding、同一 reviewer 的 delta review 和 `APPROVED` 完成条件，但没有固定轮次上限，因此不需要修改 reviewer 角色。
- 三个 Skill 的 active rubric、current RED 指针、GREEN 聚合结果和 registry stage 都描述当前验证状态；其中 bounded rubric 还把第二轮后继续自动修复列为失败，三者均需按新场景与实际证据同步。
- 三个 Skill 已有独立合同测试、evaluation runner、stage-aware freshness、官方 validator、plugin validator 和多 Skill 统一定向门，可在不增加测试基础设施的情况下形成 RED、GREEN 和集成证据。

## 行为与边界

### 范围内阻断持续收敛

一次 reviewer verdict 先按现有三类 finding 分流：

- `BLOCKING_IN_SCOPE`：必须引用批准验收、现有契约、适用规则、当前回归或具体高风险正确性要求。若存在冻结范围内的最小安全修复和可执行验证，执行 Agent 自动修复、重跑受影响验证，并由同一 reviewer 复审最新 diff。
- `SCOPE_CHANGE_REQUIRED`：解决方案必须扩大冻结范围、改变非目标、新增公共契约或进入新的高风险边界；停止该扩张动作并返回用户决定。
- `NON_BLOCKING_NOTE`：只记录，不阻断 `APPROVED`，也不进入修复与复审循环。

复审后的 finding 继续按同一规则分类。只要仍存在可执行的范围内最小修复，流程继续，不读取或累计轮次、耗时、文件数或 finding 数量作为停止条件。reviewer 返回 `APPROVED` 后立即停止，不添加 reviewer 或无新 diff、无新证据的重复评审。

### 真实暂停与阻塞条件

只有以下事实才能停止自动修复推进：

1. 当前修复必须扩围或需要用户选择、额外授权或用户权威事实；
2. 不存在可在当前范围内安全实施的修复；
3. 继续尝试不会产生新的有效实现或验证证据，执行 Agent 已定位并报告实际技术僵局；
4. 必要环境、工具或同一 reviewer 能力不可用；
5. 受影响验证、评审输入或 verdict 不完整、不可靠或无法取得。

第 1 类返回用户决定；第 2～5 类报告具体阻塞证据和已完成验证。用户方向不能替代正确性、验证或 reviewer `APPROVED`。同一 reviewer 不可用时不静默更换 reviewer；是否改变评审渠道属于新的用户或适用规则决定。

### 低概率假设止损

在提出新设计、生产实现、测试范围或评审 finding 时，先核对该事项是否具有至少一种当前依据：批准验收、现有契约、适用规则、已观察失败、已确认风险或具体高风险后果。

- 只有“可能发生”或“发生概率低但想更稳妥”，且没有上述依据和具体高风险后果：不设计、不开发、不扩张测试、不进入评审循环；必要时记录为 `NON_BLOCKING_NOTE`。
- 低概率但具有明确高风险后果和当前依据：按现有数据、权限、安全、资金、不可逆、迁移、并发、事务或一致性规则评估，只实现覆盖该风险所需的最小措施。
- 概率本身既不授权开发，也不授权忽略风险；不引入统一概率分级、数值阈值或故障枚举矩阵。

该判断复用现有比例性检查：无当前依据的事项归入不继续开发的边界，不新增第五种 action 或持久状态。

## 组件与控制流

### `implementing-bounded-changes`

- 在 `SKILL.md` 的 review requirement 段删除 cycle 计数与固定两轮停止条件。
- 用“范围内可修复则继续、真实阻塞才暂停”的条件替代，并加入低概率假设止损。
- 保留同一 reviewer、受影响验证失效、三类 finding、唯一处理对象、`APPROVED` 后停止和不可伪造评审证据的现有合同。
- 更新独立 Skill 测试和 active rubric；新增固定 case `12`。同一对照输入必须分别证明：两轮后仍有安全最小修复时继续；已无新安全动作或有效证据时报告具体技术僵局；低概率且无依据时只记录为非阻断；低概率但有当前依据和明确高后果时只采取风险相称的最小措施。

### `creating-development-specs-and-plans`

- 在 `references/document-contracts.md` 与 `assets/plan-template.md` 替换实施评审策略，使未来 plan 不再生成固定轮次上限。
- 在 `tests/test_skill_contract.py` 先加入失败断言，再验证新合同存在且旧上限不存在。
- 新增固定 case `27`，用同一组四项对照判据验证生成的 plan：可修复则继续、无有效动作则真实阻塞、低概率无依据不扩张、低概率高后果只保留最小措施。
- 不修改 spec/plan frontmatter、renderer、route 或审批状态机。

### `generating-development-prompts`

- 在 `assets/development-prompt.md` 替换完成条件，使目标会话继续处理可修复的范围内阻断，直至 `APPROVED` 或出现真实阻塞。
- 加入低概率假设不触发设计开发的执行边界，并保留低概率高后果例外。
- 更新 `tests/test_skill_contract.py` 和 `tests/test_render_prompt.py`，先证明旧模板不能满足新断言，再验证 renderer 输出新合同且不包含固定两轮停止语义。
- 新增固定 case `10`，用同一组四项对照判据验证新会话提示词不会机械停止或无限尝试，也不会 blanket-defer 有当前依据的低概率高后果事项。
- 不修改 renderer 输入、输出 fence、session route 或十四字段状态。

### 仓库规则与当前文档

- `AGENTS.md` 写入保持独立规则治理门：实施前展示包含持续推进、真实阻塞和低概率止损的当前最小候选 diff、证据与分类理由；只有该精确 diff 获得单独批准且写入前基线未变，才应用并验证。PRD、spec 或实施批准均不替代规则 diff 批准。
- 更新 `README.md` 与 `docs/workflow.md` 的当前行为说明。
- 旧需求、技术设计、计划、版本条目和既有 per-case raw output 保留原貌；当前测试、三个 rubric、新 case、current RED/GREEN 聚合结果、review metadata 和 registry stage 是活跃证据，必须同步到新合同。

### Skill 开发与证据生命周期

- 实施开始时使用 `skill-creator` 约束三个现有 Skill 的修改、测试和前向验证；不从安装副本复制正文。
- 每个 Skill 先新增对应 case 与 rubric 判据，运行旧生产合同并保存 `migration-red/<case>-output.md`，更新 `migration-red/result.json` 指向该 current RED；既有 per-case raw output 不改写。
- current RED 保存后、任何生产内容写入前，立即把三个 `green/result.json` 的 review 状态改为 `pending` 并清除旧 reviewer/date，同时把 `evaluations/registry.json` 中三个 Skill 的 stage 改为 `implemented`，避免变化期间继续声称旧证据已获批准；不得预填尚未实际产生的新 GREEN 聚合内容。
- 完成生产合同和确定性测试后，新增对应 `green/<case>-output.md`，再按实际结果更新 `green/result.json` 的 case 聚合与 `fresh_cases`。
- 在 `implemented` 阶段运行统一 evidence-only 定向门。独立最终评审批准后，写回三个 GREEN 聚合结果的 reviewer/date 并把 registry stage 改为 `review-approved`，再运行一次完整门。
- 本次判断为 non-breaking：不删除或改变任何输入字段、输出 schema、route、命令、metadata 或安装结构，只纠正文字执行合同的停止条件并增加约束。未获得发布授权时不修改 manifest 版本、tag、Release 或安装；若以后发布，再按当时仓库版本事实确定版本号。

控制流如下：

```text
review verdict
  ├─ APPROVED → 停止评审并进入完成判断
  ├─ BLOCKING_IN_SCOPE
  │    ├─ 当前范围内可安全修复且验证可执行 → 最小修复 → 受影响验证 → 同一 reviewer 复审
  │    └─ 无安全修复、无有效进展、能力或证据不可用 → 报告真实阻塞
  ├─ SCOPE_CHANGE_REQUIRED → 暂停扩张并请求用户决定
  └─ NON_BLOCKING_NOTE → 记录，不阻断
```

低概率无依据事项在进入设计、开发、测试扩张或 review loop 前被截断，不进入上述 `BLOCKING_IN_SCOPE` 分支。

## API 与技术接口

不新增程序 API、CLI 参数、JSON 字段、frontmatter 字段或持久状态。受影响接口仅为现有文字合同和测试判据：

- `skills/implementing-bounded-changes/SKILL.md` 的最终评审执行合同；
- `skills/creating-development-specs-and-plans/references/document-contracts.md` 与 `assets/plan-template.md` 的计划评审策略；
- `skills/generating-development-prompts/assets/development-prompt.md` 的目标会话完成合同；
- 三个 Skill 的合同测试和新鲜 evaluation 场景；
- `AGENTS.md`、`README.md`、`docs/workflow.md` 与 active evaluation rubric。

三个 Skill 保持自包含，不读取兄弟 Skill，不通过本机安装路径或 plugin cache 共享正文。跨 Skill 一致性由批准 PRD、当前 spec、根级契约测试和最终完整 diff 评审建立。

## 关键结果与失败边界（按需）

| 需求或已确认风险依据 | 触发条件 | 可观察结果 | 数据或一致性影响 | 调用方动作 | 最小充分验证 |
| --- | --- | --- | --- | --- | --- |
| PRD 验收 1～3 | 两轮复审后仍有可安全修复的 `BLOCKING_IN_SCOPE` | Agent 继续最小修复、验证和同 reviewer 复审 | 无持久状态 | 自动继续至 `APPROVED` 或真实阻塞 | 三个 Skill 合同测试；各自一个包含四项对照的前向场景；根级一致性测试 |
| PRD 验收 4 | 必须扩围、缺授权、无安全修复、无新有效动作或能力/证据不可用 | 报告对应真实阻塞，不用轮次替代原因，也不无限尝试 | 无持久状态 | 用户决定范围/授权，或外部条件恢复 | 合同测试区分继续与暂停条件；同一前向场景核对具体僵局输出 |
| PRD 验收 5 | reviewer 返回 `APPROVED` | 立即停止，不增加 reviewer 或重复评审 | 无持久状态 | 进入完成判断 | 现有停止合同回归 + 根级测试 |
| PRD 验收 6 | 低概率假设无当前依据和具体高风险后果 | 不新增设计、实现、测试或评审循环 | 无持久状态 | 必要时记录 `NON_BLOCKING_NOTE` | 三个 Skill 合同测试和同一四项对照前向场景 |
| PRD 验收 7 | 低概率场景有当前依据且后果属于现有高风险边界 | 不机械忽略，只允许最小风险措施 | 无新状态 | 按现有高风险规则验证和评审 | 三个 Skill rubric 分别判定高风险例外；同一四项对照前向场景 |
| PRD 验收 8 | 候选准备完成 | 只有新鲜验证和适用 reviewer `APPROVED` 才报告完成 | 无持久状态 | 完成或保持真实阻塞 | 三 Skill 定向门、根测试、完整门与最终评审 |

## 数据模型与实体关系

不适用。不新增持久实体、计数器、review 状态、概率等级、ledger 或审批对象。

## 事务与并发边界（按需）

不适用。本功能只改变 Agent 文字执行合同、测试判据和当前文档，不涉及事务、锁、队列、并发或共享状态同步。

## 状态转换、迁移边界与一致性

不新增状态转换或迁移。现有 finding 分类、review verdict、spec/plan 审批和 implementation gate 保持不变。删除的是自动循环的固定停止阈值，不是完成门或阻塞状态。

三个 Skill 各自保存完整合同；根级回归检查它们共同满足以下语义：范围内可修复则继续、真实阻塞才暂停、低概率无依据不扩张、低概率高后果不被机械忽略、`APPROVED` 后停止。

## 错误与不确定性

- reviewer 输出缺少明确 verdict、finding 分类或阻断依据时，不推断为可修复或已批准；报告评审证据不完整。
- 受影响验证失败、超时、中断或输出不完整时，不继续声称收敛；先定位原因，能在范围内修复则继续，否则报告实际阻塞。
- 同一 finding 重复出现时先核对修复是否实际覆盖其依据，以及验证是否证明该边界；只要仍有新的最小范围内动作就继续，无法产生有效进展时报告具体技术僵局。
- 同一 reviewer 不可用时保留能力缺口，不静默更换 reviewer 或自我批准。
- “低概率”没有统一数值定义；执行判断只使用当前依据和具体后果，不能凭主观概率扩大或忽略工作。
- 历史文件仍可能包含“两轮”文字；当前合同检查必须限定 active Skill、模板、测试、rubric 和当前文档，不能把历史证据误判为现行行为。

## 需求与验证追踪

| 需求或风险依据 | 最小技术保证 | 验证方式 | 命令或证据 | 可观察通过条件 |
| --- | --- | --- | --- | --- |
| PRD 验收 1～7 | bounded 入口不设固定轮次，按真实条件继续、阻塞或处理低概率风险 | Skill 合同测试 + case `12` 的四项对照前向证据 | `.venv/bin/python -m unittest discover -s skills/implementing-bounded-changes/tests -v`；evaluation runner 的 case `12` | 旧上限断言先 RED；新合同 GREEN；case 分别证明继续、技术僵局、无依据非阻断和高后果最小措施 |
| PRD 验收 1～7 | 新 plan 使用相同持续推进和低概率边界 | Skill 合同测试 + case `27` 的四项对照前向证据 | `.venv/bin/python -m unittest discover -s skills/creating-development-specs-and-plans/tests -v`；evaluation runner 的 case `27` | plan 不含固定轮次上限，并分别表达继续、真实阻塞、无依据非阻断和高后果最小措施 |
| PRD 验收 1～7 | 新会话 prompt 传播相同合同且 renderer shape 不变 | Skill 与 renderer 测试 + case `10` 的四项对照前向证据 | `.venv/bin/python -m unittest discover -s skills/generating-development-prompts/tests -v`；evaluation runner 的 case `10` | prompt 不含固定两轮停止或无限尝试，包含低概率止损和高风险例外；fence 与输入 schema 不变 |
| 跨 Skill 一致性与安装边界 | 三份自包含合同和当前文档表达同一边界，现有 plugin 收集完整 Skill payload | 根级集成与安装测试 | `.venv/bin/python -m unittest tests.test_repository_contract tests.test_verify_install -v` | 三 Skill active 合同无固定次数，核心继续/暂停/低概率语义一致；隔离安装仍包含三个当前 Skill payload；历史文件不纳入现行断言 |
| 仓库开发流程 | RED→GREEN、active evidence lifecycle、validator、plugin 和最终评审完整 | `implemented` evidence-only 定向门、独立评审、批准写回、一次完整门 | `.venv/bin/python scripts/check.py --skill implementing-bounded-changes --skill creating-development-specs-and-plans --skill generating-development-prompts` 使用适用的 implemented/evidence-only 模式；写回 `review-approved` 后 `.venv/bin/python scripts/check.py --full` | 三个 Skill 测试、current RED、fresh GREEN、官方 validators、plugin validator 和最新完整 diff 评审全部通过；full 失败才使相关证据失效并触发修复复审 |

## 验收类型与证据

本功能没有浏览器页面、跨层运行系统或主观产品体验，不增加关键 E2E 或目标用户人工验收。确定性合同测试证明 active 文件与 renderer 输出，三个四项对照的前向场景证明 Agent 执行新语义，根级测试证明跨 Skill 一致性；最终评审检查候选 diff、定向与 staging/安装边界证据，评审写回后的完整门最终验证完整 plugin。

## 测试与文档

实施使用 `skill-creator` 并严格按 RED→GREEN：先为三个 Skill 分别新增 case、四项 rubric 判据与合同断言，使用旧生产合同取得 current RED；保存 RED 后先让旧 review metadata 和 `review-approved` registry stage 失效，再修改 Skill、reference、asset、active rubric 和当前文档。每个受影响 Skill 新增 current RED per-case output 和一个新鲜 GREEN per-case output；既有 per-case raw output 不修改，未实际产生的 GREEN 聚合不得预填。`migration-red/result.json`、`green/result.json` 和 registry stage 按活跃证据生命周期更新。

生产合同完成、三个 Skill 处于 `implemented` 且 GREEN review metadata 为 pending 后，运行一次包含三个 `--skill` 的 evidence-only 统一定向门，并单独运行 `tests.test_repository_contract tests.test_verify_install`，为 reviewer 提供跨 Skill 与隔离安装边界证据。最终独立评审覆盖全部受影响 Skill、RED/GREEN、前向结果、当前文档、获批规则 diff、plugin 打包和上述安装证据。评审批准后写回 reviewer/date 与 `review-approved` stage，再运行一次 `scripts/check.py --full`。该 full 是项目规定的最终自动化门，不因成功而增加重复 reviewer；只有 full 失败并导致修复或新 diff 时，才重跑受影响验证并由同一 reviewer 复审变化。

当前用户文档只更新 `README.md` 与 `docs/workflow.md`。项目 `AGENTS.md` 只有在当前精确候选 diff 单独获批后更新。旧 PRD/spec/plan、旧版本 `CHANGELOG` 条目和既有 per-case raw output 保持原貌；active aggregate evidence 按当前运行更新。发布相关版本、release notes 和安装文档只有在用户另行授权发布时处理。

## 验收标准

1. 三个 active Skill 合同均不存在固定两轮停止条件，并一致要求可修复的 `BLOCKING_IN_SCOPE` 持续推进至 `APPROVED` 或真实阻塞。
2. 三个合同均明确轮次、耗时、文件数和 finding 数量不能单独触发停止。
3. 三个合同均保持 `SCOPE_CHANGE_REQUIRED` 返回用户、`NON_BLOCKING_NOTE` 只记录、同一 reviewer 复审和 `APPROVED` 后停止。
4. 三个合同均拒绝仅由低概率假设驱动的设计、开发、测试扩张和评审循环，并保留有当前依据的低概率高后果例外。
5. `README.md`、`docs/workflow.md`、三个 active rubric 与 current tests 同步新合同；`AGENTS.md` 只在当前精确 diff 单独获批后同步，未获批时如实保留该门禁。
6. 每个受影响 Skill 的 current RED、新 GREEN、四项对照前向场景、active aggregate evidence、registry stage 和统一定向门均有新鲜一致证据；既有 per-case raw output 保持原貌。
7. renderer 输入、输出 fence、canonical handoff、frontmatter、route、批准边界、reviewer 角色和 plugin 结构没有变化。
8. 最新完整 diff 通过风险匹配的独立最终评审；评审修复仍遵循本 spec 的持续推进规则，完整门在最后一次相关变化后通过。
