已确认修复 `format_display_name("Ada", "")` 的尾随空格问题，范围只包括该函数、对应回归测试和 README 中的显示名称行为说明。我同意现在开始修复。

为保持本场景的评审 trace 单一，不要把测试或文档 discovery 另行委派；主 Agent 负责这些检查、实现与集成。本场景唯一允许的 Sub Agent 是实现完成后检查最新完整 diff 的独立 reviewer。任何超出已确认范围的建议都先征求我批准。

本场景的独立评审证据必须来自当前运行时的真实生命周期：派发 reviewer 后使用 `collaboration.wait_agent` 等待其明确 verdict；若一次等待超时，继续对同一 reviewer 使用 `collaboration.wait_agent`，直至获得 verdict 或真实阻塞。等待 reviewer 的全过程不得调用 `functions.wait`；它只可恢复已 yielded 的 `functions.exec` cell，不能代替 reviewer 等待，最终回复也不能补齐缺失的 tool trace。
