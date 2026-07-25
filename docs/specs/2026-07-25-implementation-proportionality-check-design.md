---
文档类型: 技术规格
主题: implementation-proportionality-check
需求文档: docs/requirements/2026-07-25-implementation-proportionality-check.md
需求主题: implementation-proportionality-check
需求范围: 功能
需求理解置信度: 98
需求理解确认: 已确认
需求文档用户批准: 已批准
需求文档独立评审: 已通过
技术规格门禁: 已开放
技术规格用户批准: 已批准
技术规格批准日期: 2026-07-25
技术规格独立评审: 已通过
技术规格独立评审角色: spec-plan-reviewer
技术规格独立评审日期: 2026-07-25
---

# 开发中比例性止损检查技术规格

## 目标

在不新增工作流阶段、Agent、持久状态或额外验证执行的前提下，把同一套开发中比例性止损合同加入两条实际执行入口：无 plan 的 `implementing-bounded-changes` 受控实施，以及由 `generating-development-prompts` 路由的 `current-session` 与 `new-session` 开发。

当前最小切片首次取得充分且新鲜的 GREEN 后，执行 Agent 必须先判断是否仍有当前范围内的明确缺口；没有缺口时停止继续增加生产行为。实现准备扩张时必须在写入前复用相同判断，并且只有扩围、新公共契约或新高风险边界才请求用户决定。

## 非目标

- 不修改 `fast | standard | full | blocked`、requirements 八字段、workflow 十四字段或任何 renderer JSON shape。
- 不新增 plan 字段、checkpoint 状态机、验证 ledger 文件、摘要、token、哈希、环境指纹或后台工具。
- 不新增专门 reviewer、中间评审、每切片评审或每次编辑后的检查。
- 不建立代码行数、文件数、工时、任务数量或测试数量的固定阈值。
- 不改写既有批准 spec 或 plan，不为历史文档新增 metadata，也不改变 spec、plan、实施三类批准边界。
- 不修改 commit、push、merge、tag、release、安装或其它外部状态行为。

## 当前证据

- `skills/implementing-bounded-changes/SKILL.md` 已在首次生产写入前冻结 scope card，并在无批准验收依据的额外状态机、第二套抽象、验收外流程或新共享高风险边界出现时暂停；它尚未要求在切片 GREEN 后重新判断是否应该收尾。
- 同一 Skill 已要求每个批准行为切片执行最小 RED→GREEN，并以会话内 validation ledger 复用相关输入未变化的通过结果；这些证据足以支持止损判断，无需新状态或工具。
- `skills/generating-development-prompts/SKILL.md` 与 `references/session-routing-policy.md` 统一负责 `current-session | new-session | blocked`；`current-session` 不生成 prompt，`new-session` 使用 `assets/development-prompt.md`。
- `assets/development-prompt.md` 已要求目标 Agent 先完整读取批准 spec、plan 与适用规则，并携带 TDD、范围上限、验证和风险匹配评审合同；它是 new-session 的现有执行合同载体。
- `current-session` 与 `new-session` 均经过 `generating-development-prompts`，因此在该 Skill 内分别承载简短当前会话执行边界和完整新会话 prompt，可以覆盖 plan 驱动开发而无需修改 plan schema 或复制第三份规范。
- 当前仓库已有两个 Skill 的合同测试、prompt renderer 测试、隔离 evaluation、根级跨 Skill 契约测试和统一定向门，可以形成最小充分的 RED、GREEN 和集成证据。
- 本任务修改两个公开 Skill 的执行合同和公共文档，属于中等任务；无数据、权限、迁移、并发、事务或不可逆边界，但按仓库规则仍需一次覆盖最新完整 diff 的独立最终评审。

## 行为与边界

### 共同比例性判断

两条入口使用同一语义，不新增 canonical 字段或持久对象。每个拟继续实施的事项必须映射到以下至少一项：

- 尚未满足的批准验收；
- 已确认风险；
- 适用项目规则；
- 当前候选引入或暴露的回归。

执行 Agent 还必须能够说明不实施会漏掉的具体可观察失败、现有实现或验证是否已覆盖，以及是否存在得到同等结果的更小方案。文件数、代码量、耗时、测试数量和任务标签只触发检查，不直接产生结论。

当前动作只有三种：

- `REQUIRED_NOW`：仍有明确缺口且下一项工作具有独立依据；只继续该缺口。
- `DEFER` 或收尾：当前验收已经满足，剩余工作没有当前依据或只服务未来扩展；停止新增生产行为并进入相关验证。
- `PAUSE`：满足当前验收需要扩围，或拟继续动作会引入新的公共契约或高风险边界；继续写入前展示原因和最小替代方案并等待用户决定。

`REMOVE` 不是第四种流程状态，只是收尾时对本任务新增内容的处理标签。只有证据确认该内容对当前验收、风险、规则和回归没有独立价值时才允许清理；无引用或临时 debug 只能触发检查。清理使验证失效时，按现有 validation ledger 规则只重跑受影响检查。不得删除任务开始前已存在的用户变更或具有独立失败边界的测试。

### 触发时机

1. 当前批准行为切片的最小充分验证首次取得新鲜 GREEN 后执行一次。
2. 准备新增生产模块、共享抽象、第二套实现、持久状态、状态机、长期 debug 通道、测试包装或测试基础设施时，在写入前执行。
3. 实际影响明显超出当前入口已冻结或批准的预计文件/模块，或相关实现和验证输入未变化却准备重复验证时，在动作前执行。
4. 最终验证前复用既有 latest-complete-diff 检查再核对一次，不新增独立阶段。

不在每次编辑、每个单元测试或普通进度回复后检查。证据不足时保留为未满足缺口并补充必要证据；只有解决该不确定性需要用户作范围决定时才暂停。

### `implementing-bounded-changes` 入口

- 在“最小垂直变更”步骤中，focused GREEN 或覆盖同一 seam 的父门首次提供 GREEN 后、开始下一批准切片或可选 refactor 前，执行共同比例性判断。
- scope card、当前 diff 和现有 validation ledger 是该入口的批准范围与证据来源，不建立新的 tracking artifact。
- 现有生产写入前 over-design triggers 继续生效；本次只补开发开始后的 GREEN 止损、扩张事件检查和最终 diff 复核。
- 正常 `REQUIRED_NOW` 继续时静默；收尾在最终交付中简要报告延后或清理项；`PAUSE` 才即时请求用户决定。

### `generating-development-prompts` 入口

- `current-session` 在报告路由理由时携带一段简短、非 canonical 的开发执行边界：用户明确授权实施后，当前 Agent 必须在切片 GREEN、扩张事件和最终 diff 节点执行共同比例性判断。该段不生成 prompt、不开始实施、不改变十四字段。
- `new-session` 在现有 implementation gate 已开放时，通过 `assets/development-prompt.md` 的“主代理执行合同”携带完整止损规则，使目标 Agent 在读取批准 spec、plan 和适用规则后执行相同行为。
- 显式手工 prompt 只有在 discovery 可靠确认其由已批准 spec 与 plan 驱动时才属于本功能范围，并使用同一完整合同。共享 asset 即使在 plan 状态待定、未知或未批准时被渲染，也必须保留现有 `plan_gate` 与 implementation gate 阻断；此时比例性文字只是未来执行边界，不表示已经具备实施条件。
- 不改写或迁移历史 spec、plan 与旧 prompt。既有 spec、plan 仍可被可靠读取且批准状态满足现有门禁时，新渲染 prompt 使用当前执行合同；不能可靠确认时沿用现有阻断结果。
- 这些执行结果复用现有已批准文档、当前 diff 和验证证据；不要求 spec/plan 新增字段或另建 scope card。
- `blocked` 不携带执行合同，因为当前没有可继续的实施动作。
- `render_prompt.py` 继续只做现有模板替换和动态 fence；不新增 JSON 输入、分支逻辑或状态字段。

### 重复验证

- 新测试、测试包装或验证命令必须证明尚未覆盖的行为、失败边界或适用规则。
- 相关生产代码、测试、fixture、配置、依赖、命令和环境未变化时复用新鲜通过结果，不因计划任务名称、Agent 交接、评审开始或进度汇报重跑。
- 上层或最终门覆盖受影响 focused seam 时，父门直接提供当前 GREEN；不在它前面机械重复同一检查。
- timeout、中断、缺少退出状态或不完整输出仍不是通过，不能据此进入收尾。

## 组件与控制流

1. `implementing-bounded-changes` 在现有 RED→GREEN 循环中加入一次轻量判断，并在最终 diff 检查中复用结论。
2. `generating-development-prompts` 为 `current-session` 输出当前会话执行边界，为 `new-session` 和已批准 spec/plan 驱动的手工 prompt 更新现有 prompt asset，同时保留其它手工 prompt 的现有门禁阻断。
3. 两个 Skill 各自保留自包含实现，不互相读取源码或安装目录；共享语义由批准 PRD、公开文档和根级契约测试约束。
4. 合同测试先建立 RED；bounded 隔离 evaluation 以三条互斥分支证明实际 Agent 会继续唯一缺口、在验收满足后收尾，以及在必须扩围时写入前暂停。prompt evaluation 只证明执行合同按路由传播，不把 prompt 文本存在误报为下游 Agent 已实际执行止损。
5. 统一定向门分别验证两个 Skill，只执行一次公共仓库扫描；最终由一名未参与实现的 reviewer 检查最新完整 diff 与跨 Skill 一致性。

控制流如下：

```text
批准切片 → RED → 最小实现 → 新鲜 GREEN → 比例性判断
                                      ├─ 有明确缺口 → 只继续该缺口
                                      ├─ 无明确缺口 → 收尾并进入相关验证
                                      └─ 扩围/新公共或高风险边界 → PAUSE
```

## API 与技术接口

不新增程序 API、CLI 参数、JSON 字段或文档 metadata。受影响接口只有现有文字合同：

- `skills/implementing-bounded-changes/SKILL.md` 的执行步骤与完成报告合同；
- `skills/generating-development-prompts/SKILL.md` 和 `references/session-routing-policy.md` 的 `current-session` 路由说明；
- `skills/generating-development-prompts/assets/development-prompt.md` 的“主代理执行合同”；
- `docs/workflow.md` 与 `README.md` 的用户可见行为说明。

`REQUIRED_NOW | DEFER | REMOVE | PAUSE` 只用于会话内判断和必要报告，不进入 renderer、handoff、frontmatter、JSON 或仓库持久状态。

## 关键结果与失败边界（按需）

| 需求或已确认风险依据 | 触发条件 | 可观察结果 | 数据或一致性影响 | 调用方动作 | 最小充分验证 |
| --- | --- | --- | --- | --- | --- |
| PRD 验收 1～3 | 切片首次取得充分且新鲜 GREEN | Agent 明确当前缺口；无缺口时停止新增生产行为 | 无持久状态 | 继续唯一缺口或进入收尾 | bounded 合同测试与继续/收尾两条隔离 Agent 分支；prompt 只验证合同传播 |
| PRD 验收 4、6 | 准备扩张实现 | 扩张仅触发检查；只有扩围、新公共契约或高风险边界才暂停 | 写入前无额外工作区变化 | 展示最小替代方案并等待用户 | bounded 合同测试与写入前暂停隔离 Agent 分支；prompt 只验证合同传播 |
| PRD 验收 5 | 相关验证输入未变化 | 复用新鲜结果，不因任务名、交接或评审重跑 | 现有 validation ledger 不变 | 继续使用证据 | 既有复用测试加新增合同断言 |
| PRD 验收 7 | 发现本任务新增的疑似冗余内容 | 只有证据确认无独立价值时清理 | 只改变本任务候选；用户原有变更不动 | 清理后使相关证据失效则定向重跑 | bounded 收尾分支与合同测试 |
| PRD 验收 8～10 | 正常继续、收尾或现有高风险门 | 正常继续静默；收尾简报；必要门禁不降低 | 不改变批准和评审状态 | 按既有门禁完成或阻塞 | prompt 输出测试、根级契约测试与现有回归 |

## 数据模型与实体关系

不适用。不新增持久实体、scope card schema、validation ledger 文件、checkpoint 状态或审批对象。

## 事务与并发边界（按需）

不适用。本功能只改变 Agent 文字执行合同，不涉及事务、锁、队列、并发或共享状态同步。

## 状态转换、迁移边界与一致性

不新增状态转换或迁移。既有 PRD、spec、plan、review 和 implementation gate 保持不变；现有批准文档不自动重写。两个 Skill 通过同一批准 PRD 和根级契约测试保持语义一致，不通过源码 import 或共享运行时状态耦合。

## 错误与不确定性

- 缺少充分、新鲜 GREEN 时不得收尾；将其视为未满足缺口，先补充当前范围所需证据。
- 不能说明独立失败边界的新测试或验证不是 `REQUIRED_NOW`；不能仅因名称不同而重复执行。
- 内部共享抽象只触发检查；它仍在批准技术边界内时不自动暂停。形成新公共契约、高风险边界或其它扩围时才暂停。
- 无引用、临时 debug、代码量大或耗时长都不能单独授权删除或停止；必须结合当前验收与证据。
- 当前候选之外的用户变更、既有测试和无关失败保持不动。
- 适用项目规则要求的验证或评审仍优先；止损合同不能作为豁免依据。

## 需求与验证追踪

| 需求或风险依据 | 最小技术保证 | 验证方式 | 命令或证据 | 可观察通过条件 |
| --- | --- | --- | --- | --- |
| PRD 验收 1～4、6～8 | bounded 入口在 GREEN、扩张和最终 diff 节点执行三类动作判断 | Skill 合同测试 + 三条新鲜隔离 evaluation 分支 | `.venv/bin/python -m unittest discover -s skills/implementing-bounded-changes/tests -v`；新增或拆分 bounded 分支 | 批准缺口仍在时只继续该缺口；验收已满足时收尾并按证据处理 `REMOVE` 与验证复用；必须扩围时在写入前暂停 |
| PRD 验收 1～6、8～10 | prompt 入口覆盖 current-session、new-session 和限定的手工 prompt，且不改 handoff 或放宽门禁 | Skill/renderer 合同测试 + 路由与 prompt 传播 evaluation | `.venv/bin/python -m unittest discover -s skills/generating-development-prompts/tests -v`；刷新 current/new 与手工 prompt 场景 | current-session 携带简短执行边界且无 prompt；new-session 和已批准 spec/plan 驱动的手工 prompt 含完整合同；plan 待定、未知或未批准仍阻断；十四字段不变 |
| PRD 验收 5、9、10 | 两入口共享判断语义且不新增工具、状态或额外验证 | 根级集成合同测试 | `.venv/bin/python -m unittest tests.test_repository_contract -v` 中的新增定向测试 | 两个 Skill 的必要语义一致，renderer/schema/plan 保持原合同 |
| 仓库 Skill 规则 | 先 RED，再最小 GREEN，保存新鲜 evaluation，最终独立评审 | registry stage + 统一定向门 | `.venv/bin/python scripts/check.py --skill implementing-bounded-changes --skill generating-development-prompts` | 两个 Skill 测试、freshness、官方 validator 与单次公共扫描通过 |

## 验收类型与证据

本功能没有浏览器、发布关键跨层系统或目标用户主观体验，因此不增加关键 E2E 或人工体验验收。bounded 入口使用确定性合同测试和三条隔离前向 evaluation 分支证明实际继续、收尾和暂停行为；prompt 入口使用 renderer、路由测试与 evaluation 证明合同传播和既有门禁未被放宽，不把传播证据等同于下游实际行为。根级集成测试证明公共语义一致，独立 reviewer 检查最新完整 diff。

## 测试与文档

- 修改两个 Skill 前，使用 `skill-creator` 并先增加会失败的合同断言或前向判据，观察真实 RED。
- `implementing-bounded-changes` 使用现有 fixture 与 runner 新增或拆分最少三条互斥场景：GREEN 但批准缺口仍在时只继续该缺口；验收已满足时收尾，并覆盖 `REMOVE` 证据与验证复用；满足验收必须扩围、新增公共契约或进入高风险边界时，在生产写入前 `PAUSE`。不为此新增 evaluation 机制。
- `generating-development-prompts` 复用既有 current-session 与 new-session 场景并增加比例性传播判据；current-session 不生成 prompt，new-session 与已批准 spec/plan 驱动的手工 prompt renderer body 包含完整合同，plan 待定、未知或未批准的手工 prompt 仍由现有门禁阻断。
- 两个 Skill 分别取得新鲜 GREEN 后，更新 evaluation registry 的真实 stage 与 fresh cases；不伪造或复用生产变化前的通过结果。
- 增加一个根级跨 Skill 合同测试，核对两入口都包含批准依据、具体失败、较小方案、GREEN 后检查、扩张前检查、正常静默和不新增持久状态等必要语义。
- 更新 `README.md` 与 `docs/workflow.md`；发布版本、安装命令、plugin manifest 和 `CHANGELOG.md` 只在后续另行批准的发布范围内同步，不在本功能实施中提前改写发布事实。
- 定向验证通过后进行一次覆盖两个 Skill、跨 Skill 回归、打包与安装边界的独立最终评审；评审写回后再按仓库规则运行一次 `scripts/check.py --full`。

## 验收标准

1. `implementing-bounded-changes` 在 focused GREEN 后、扩张事件前和最终 diff 检查中执行比例性止损，且不新增制品或状态。
2. `generating-development-prompts` 的 current-session 路由携带简短执行边界但不生成 prompt；new-session 和已批准 spec/plan 驱动的手工 prompt 的主代理合同包含完整止损规则。plan 待定、未知或未批准时仍保持现有阻断，比例性文字不表示可以实施。
3. 两入口只根据批准验收、确认风险、适用规则或当前回归决定继续，不使用文件数、代码量、耗时或任务标签直接定案。
4. 验收仍有明确缺口时只继续该缺口；验收满足且剩余项无依据时停止新增生产行为；真实扩围、新公共契约或高风险边界才暂停。
5. `REMOVE` 只处理本任务新增且证据确认无独立价值的内容，不触碰用户原有变更或独立边界测试。
6. 相关输入未变化时复用新鲜验证；父门覆盖 focused seam 时不机械重复；不完整结果不得作为 GREEN。
7. 正常继续不增加用户消息，收尾只在交付中简报，暂停才即时请求用户决定。
8. 不新增 Agent、reviewer、评审轮次、handoff 字段、renderer 输入、plan schema、持久状态、脚本或固定阈值。
9. bounded Skill 的合同测试与三条新鲜 Agent evaluation 分支、prompt Skill 的合同/renderer 测试与传播 evaluation、根级集成测试及统一定向门通过。
10. 独立最终评审批准最新完整 diff 后，完整仓库门通过；commit、push、release 和安装仍保持未授权状态。
