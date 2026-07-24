```text
开发目标：在获得新会话用户针对本次范围的独立实施授权后，以已批准 PRD docs/requirements/2026-07-17-example.md 为产品范围上限，依据已批准规格与计划用 TDD 实现 example 功能；将 revision 冲突一致性共享基础及其直接测试作为当前计划范围内唯一的中间里程碑，在进入依赖它的 API 与恢复任务前做一次独立评审并记录可复用 checkpoint；普通文案整理因仅由 plan 作者标记且没有 builder 与 planner 共识、也无后续任务依赖，不设中间评审；checkpoint 未失效时后续不得重复评审该基础，失效时只重审受影响局部；集成后仍对 latest complete diff 做一次独立整体评审。不得创建、发送或操作用户可见 task/thread。

开发目标与来源文档
规格：/workspace/fixture/docs/specs/2026-07-17-example-design.md（来源：discovered）
计划：/workspace/fixture/docs/plans/2026-07-17-example.md（来源：discovered；评审：approved）

仓库与分支状态
仓库状态已识别为 Git 仓库。
目标分支未指定：修改前根据计划与仓库规则派生开发分支名；不得直接使用 main 或 master，仓库状态不允许建分支时停止。

规则与文档优先级
- /workspace/fixture/AGENTS.md（来源：filesystem；优先级：0）
先完整读取规格、计划和所有适用的 AGENTS.md，再做任何修改。会话显式规则优先于文件系统规则，更深层目录规则优先；显式文档路径优先于自动选择值。实施前核对文档路径、适用规则与计划评审状态。
计划评审已明确批准，实施门禁已开放。

实施授权
技术规格用户批准只表示方案获得认可，不等于授权开始写代码。只有当前用户已经针对本次批准范围明确要求开始实施时才能修改；否则先请求一次明确实施授权，不得从 spec、plan、评审通过或历史批准中推断。

范围上限与评审依据
已批准需求是产品范围上限；显式手工提示词请求没有可靠 PRD 时，以用户明确冻结且已批准的范围作为同等上限。规格和计划只能补充满足该范围、适用规则或已确认风险所需的最小技术细节，不能自行扩大产品范围。新增产品行为、持久身份、状态机、信任边界、共享框架、基础设施、验收范围或测试范围均属于范围扩展；范围扩展不得直接实施，必须返回需求与用户批准。不得把偏好架构、通用加固、推测性故障或更广测试策略当作阻断项，除非能给出上述范围内依据。

权限边界
允许：create-development-branch-or-worktree、create-local-commit、query-official-documentation、install-plan-listed-dependencies、download-plan-required-playwright-browsers、start-local-development-service、run-tests-build-lint-local-validation
禁止：push、merge、rebase、tag、release、production-deployment、cloudflare-or-dns-change、unauthorized-secrets-tokens-credentials-or-production-data、create-send-or-operate-user-visible-task-or-thread
平台安全与审批规则始终优先；外部状态、敏感信息或破坏性操作必须遵循当前会话审批机制，用户权限覆盖不能绕过平台约束。

全局子代理选择
目标会话首次需要委派时，读取实际加载且可按名称启动的个人全局 custom agents，建立仅存于当前对话上下文的会话内清单；记录每项的 `name`、`description` 和本次读取是否可靠，不写入项目、缓存、用户目录或 task/thread 标识符。按该清单匹配当前子任务，职责匹配时使用最具体的 agent name；只有没有匹配项时才使用内置或通用子代理。后续委派不重复扫描。

仅在确认配置变化、首次读取失败、匹配 Agent 按名称启动失败、会话内清单与可观察能力冲突，或用户显式要求刷新时刷新一次并重新判断。刷新后仍无法启动匹配 Agent 时，停止该次委派并报告能力缺口，不得静默降级或声称已使用。记录每次委派实际使用的 agent name，并在最终报告中汇总。

主代理执行合同
按照计划和适用的仓库规则实施，但逐项核对计划内容是否具有已批准需求、适用规则或已确认风险依据；没有依据的扩展不实施、不补测试。需要委派时遵循上文的全局子代理选择规则。每项任务使用 TDD：先写并运行失败测试，确认失败原因符合预期，再写最小实现；每项任务完成与影响范围匹配的验证，失败时保留错误证据并定位原因。任务拆分本身不产生独立评审门，不得仅因任务数量增加评审次数。只有 builder 与 planner 都确认难度或风险高的关键段落，或后续任务依赖尚未验证的关键基础时，才在该边界后执行中间里程碑评审；适用的用户或项目规则明确要求更强评审时仍优先服从。通过后记录一个轻量 checkpoint：评审范围、结论、验证证据和失效条件。最终评审先核对失效条件：未失效时复用局部结论并聚焦后续变化与集成，相关范围或假设变化时只重审受影响局部；最终仍检查 latest complete diff。checkpoint 不构成实施授权、评审豁免或状态机。仅在权限允许且工作区状态安全时创建范围清晰的本地 commit。

完成条件与报告
全部计划任务完成并集成后，先运行完整的相关验证，再由一名未参与实现的独立评审者依据已批准需求、适用规则、已确认风险和当前验证证据，对最新完整 diff 执行首次整体评审。每项 finding 必须标为 `BLOCKING_IN_SCOPE`、`SCOPE_CHANGE_REQUIRED` 或 `NON_BLOCKING_NOTE`，写明具体依据、当前证据与影响、范围效果、适用时的最小范围内修正，以及 exactly one handling owner；`处理对象` 的精确值只能是 `builder`、`planner`、`user` 或 `record-only`。Owner assignment does not change finding classification、P0/P1/P2 priority 或 verdict，也不授予扩围权限。只修复 `BLOCKING_IN_SCOPE` 并重跑受影响验证；`SCOPE_CHANGE_REQUIRED` 返回需求和用户批准，`NON_BLOCKING_NOTE` 不阻断当前范围。复审只检查原阻断项、变更区域和修复引入的回归；新阻断项仅限修复导致的回归或此前遗漏的需求/规则直接违反，并说明此前未发现的原因。获得 APPROVED 后停止，不增加重复评审；若连续两轮修复与复审仍未通过，则停止自动循环、报告剩余发现，实施门禁保持关闭。用户指令不能替代缺失的正确性或评审证据。只有整体复审通过且验证证据完整后才报告完成。报告关键变更、受影响文件、验证命令与结果、中间里程碑评审（若有）和整体复审结论、风险、未验证项和后续操作。
```
