---
文档类型: 技术规格
主题: workflow-efficiency-optimization-phase-2
需求文档: docs/requirements/2026-07-24-workflow-efficiency-optimization-phase-2.md
需求主题: workflow-efficiency-optimization-phase-2
需求范围: 阶段
需求理解置信度: 98
需求理解确认: 已确认
需求文档用户批准: 已批准
需求文档独立评审: 已通过
技术规格门禁: 已开放
技术规格用户批准: 已批准
技术规格批准日期: 2026-07-24
技术规格独立评审: 已通过
技术规格独立评审角色: spec-plan-reviewer
技术规格独立评审日期: 2026-07-24
---

# 开发工作流效率优化第二阶段技术规格

## 目标

用最少的 Skill 文本、合同测试和一处批量验证改动，实现意见定向、轻量 checkpoint、两次批准分开、最小切片与过度设计暂停条件，以及 Bug 的静态只读路由诊断。

## 非目标

- 不实现候选复用 token、校验和、环境指纹或快速完整门。
- 不实现 SHA-256 批准绑定或新的批准数据结构。
- 不实现统一发布预检、共享安全扫描模块或 plugin-root 比较接口。
- 不实现整仓字节快照、Git index 摘要或 checkpoint 状态机。
- 不改变 route、requirements 八字段、workflow 十四字段、plugin 版本或发布事实。

## 当前证据

- 三类 finding 与普通 P2 的非阻断边界已经存在，但 reviewer 输出尚未统一要求处理对象。
- plan 与开发提示词已有风险匹配的中间评审原则，可直接收缩为四项 checkpoint。
- spec 批准和实施批准在概念上已经分离，只需把用户选择写清楚，无需新增机器协议。
- `implementing-bounded-changes` 已有 scope card 和扩围门，可以直接补充首版必要项、延后项、预计文件以及四类暂停触发器。
- `scripts/check.py` 已支持重复 `--skill`，但会逐 Skill 重复启动 `validate_repo.py`。
- `scripts/validate_repo.py` 当前单次只接受一个 stage-aware 目标，扩展为可重复参数即可支持批量扫描。

## 行为与边界

### finding 处理对象

适用 reviewer 和 Skill 要求每条 finding 输出一个 `处理对象`，值只能是 `builder | planner | user | record-only`。该字段只负责把意见送到正确的人，不改变 finding 分类、P0/P1/P2、verdict、修复循环或权限。

### 中间评审与 checkpoint

只有 builder 与 planner 都确认关键段落难度或风险高，或后续工作依赖未验证的关键基础时，才设置中间评审。项目规则明确要求的高风险评审仍优先。

通过后只在当前实施上下文记录：

1. 评审范围；
2. 结论；
3. 验证证据；
4. 失效条件。

最终评审先判断 checkpoint 是否失效。未失效时复用局部结论；失效时只重审受影响范围。任何情况下都要检查后续变化、集成关系和最新完整 diff。

### 两次批准

`standard` 技术包评审后给用户两个无默认值选择：只批准 spec；批准 spec 并另外授权实施当前已评审范围。`full` 在 plan 评审后单独请求实施批准。批准只保存在当前对话和普通交接文本中，不写入新字段，不计算摘要。

### 最小切片与过度设计触发器

`implementing-bounded-changes` 在首次生产写入前，把以下三项加入现有 scope card：

- 首版必要项；
- 明确延后项；
- 预计文件或模块。

出现额外持久状态或状态机、同一行为的第二套并行抽象、批准验收外页面或流程、超出预计文件/模块或新共享高风险边界时，在生产写入前暂停，说明原因与最小替代方案，并等待用户批准修订后的切片。

### 路由前静态只读诊断

Bug 现象明确但影响边界未知时，路由器只读取相关规则、代码、配置、测试、日志、Git status 和 diff。目标仓库中不运行可能生成缓存或产物的命令。静态证据不足时保留未知并选择 `standard`；不增加快照或摘要机制。

### 批量仓库验证

`validate_repo.py` 的 `--evidence-only` 与 `--reviewed-skill` 改为可重复参数，允许在一次进程中混合不同 stage 的 Skill，重复目标确定失败。

`check.py --skill A --skill B` 继续分别运行两个 Skill 的测试和官方 validator，但只生成一个 `repository-validator:batch` 检查，并在同一 argv 中传递两个 stage-aware 目标。原有 `--full` 行为不变。

## 组件与控制流

1. authoring、prompt、bounded Skill 和三个 reviewer 角色提供文字合同。
2. Skill 合同测试验证处理对象、批准分离、checkpoint 和过度设计触发器。
3. `check.py` 组装单个批量仓库验证命令。
4. `validate_repo.py` 一次读取公共仓库事实，再只验证选中的多个 Skill。
5. evaluation case 验证关键代理行为；最终由一名未参与实现的 reviewer 检查最新完整 diff。

不新增运行时服务、共享状态、依赖或后台进程。

## API 与技术接口

- 保持：`scripts/check.py --skill <name> [--skill <name> ...]` 与 `--full`。
- 扩展：`scripts/validate_repo.py --evidence-only <name> ... --reviewed-skill <name> ... --require-freshness`。
- 拒绝：同一个 Skill 被重复列出或同时以两种 stage 模式列出。
- 不新增 token、candidate、reuse 或 release-preflight CLI。

## 关键结果与失败边界（按需）

| 依据 | 触发条件 | 可观察结果 | 数据或一致性影响 | 调用方动作 | 最小充分验证 |
| --- | --- | --- | --- | --- | --- |
| finding 定向 | reviewer 产生意见 | 唯一处理对象且原分类不变 | 无持久状态 | 按 owner 分发或记录 | Skill/角色合同测试 |
| checkpoint | 真实中间评审通过 | 四项可读事实 | 仅当前上下文 | 失效则局部重审 | Skill/角色合同测试 |
| 批准分离 | spec 或 plan 已批准 | 未获得实施批准前不写代码 | 无新字段 | 请求明确实施批准 | spec/prompt 合同测试 |
| 过度设计暂停 | 四类触发器任一出现 | 生产写入前停止 | 工作区保持不扩大 | 用户确认最小替代方案 | bounded 合同测试 |
| 批量验证 | 多个 Skill 定向检查 | 公共 validator 只启动一次 | 不改变证据语义 | 逐项处理失败 | `tests.test_check` 与 freshness 测试 |

## 数据模型与实体关系

不适用。不新增数据库、持久实体、审批对象、token 或 checkpoint 状态。

## 事务与并发边界（按需）

不适用。现有并行 subprocess 行为不变，批量化只减少公共 validator 进程数量。

## 状态转换、迁移边界与一致性

不新增状态或迁移。现有 evaluation stage 在 Skill 修改期间按仓库规则进入 `implemented`，独立评审后恢复 `review-approved`。

## 错误与不确定性

- 重复批量目标返回 CLI 输入错误，不静默去重跨模式冲突。
- Bug 静态诊断无法确认的事实保持 unknown，不升级为 fast。
- 缺少明确实施批准时停止写入，不从其它批准推断。
- checkpoint 失效时不复用旧结论。

## 需求与验证追踪

| 需求或风险依据 | 最小技术保证 | 验证方式 | 命令或证据 | 可观察通过条件 |
| --- | --- | --- | --- | --- |
| finding 定向与 P0–P2 | 四值 owner 且不改变原语义 | 合同测试 | 五个相关 Skill/角色测试 | 所有必需短语存在，普通 P2 边界保留 |
| 轻量 checkpoint | 仅四项事实、风险匹配触发 | 合同测试 | spec/prompt/root tests | 无五字段体系和状态机 |
| 批准分离 | 明确两次用户决定 | 合同测试 | spec/prompt tests | 无 SHA、envelope 或新字段 |
| 最小切片 | scope card 与四类暂停触发器 | RED→GREEN 合同测试 | bounded test | 先失败后通过 |
| 静态诊断 | 只读相关读取，unknown→standard | 合同测试与前向 case | routing tests/evaluation | 无整仓快照要求 |
| 批量验证 | 单次公共扫描 | 单元测试 | `tests.test_check tests.test_evidence_freshness` | 一次 batch，逐 Skill 检查仍在 |

## 验收类型与证据

本阶段没有需要浏览器或目标用户主观判断的行为。关键闭环由 CLI 单元测试、Skill 合同测试、仓库 validator 和隔离前向 evaluation 证明；不额外制造 E2E 或人工验收门。

## 测试与文档

- 先保留并调整与最终最小行为一致的 RED/contract evidence，再修改 Skill。
- 运行受影响 Skill 测试、共享脚本直接根测试和统一定向门。
- 更新 `docs/workflow.md`、`docs/agent-development.md` 与本任务文档。
- 最终独立评审覆盖最新完整 diff、TDD 证据、跨 Skill 契约、plugin 打包和安装边界；不逐任务重复评审。

## 验收标准

1. 五个相关 Skill、三个 reviewer 角色和公开文档表达同一 owner、checkpoint 与批准边界。
2. `implementing-bounded-changes` 的最小切片合同已有真实 RED 和 GREEN。
3. `check.py` 不包含 candidate、reuse token、指纹或哈希逻辑。
4. 不存在本阶段新增的 release-preflight 或 repository-safety 脚本。
5. prompt/spec 合同不包含 SHA-256 approval envelope。
6. routing 合同不要求整仓快照或 Git index 摘要。
7. 批量 validator 的直接单元测试通过。
8. 受影响 Skill 定向门和独立最终评审通过后，才把候选声明为完成。
