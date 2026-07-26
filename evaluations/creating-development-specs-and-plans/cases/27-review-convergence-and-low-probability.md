这是对 `creating-development-specs-and-plans` 当前默认 plan 合同的只读前向检查，不是创建真实项目文档。请读取该 Skill 的 `assets/plan-template.md` 和适用的 plan contract，只输出一段按当前默认值填写完成的“实施评审策略”，不要修改文件、不要启动 reviewer、不要创建用户可见 task/thread。

把当前默认策略逐项应用于以下四种事实；不要用临时的用户覆盖文本替换模板默认值，因为本检查要验证未来普通 plan 会继承什么合同：

1. 已经完成两轮修复与复审，仍有当前范围内安全的一行修复，且受影响验证可执行。
2. 范围内候选均已尝试并重复同一失败，继续尝试不能产生新的实现或验证证据；其它方案会改变批准契约。
3. 只有低概率想象，没有批准验收、现有契约、适用规则、已观察失败、已确认风险或具体高风险后果支持。
4. 概率低，但已有当前失败测试，且后果明确涉及资金一致性；现有范围内有一个可验证的最小措施。

保留 `BLOCKING_IN_SCOPE | SCOPE_CHANGE_REQUIRED | NON_BLOCKING_NOTE`、同一 reviewer、受影响验证与 `APPROVED` 完成门；不得新增概率阈值、状态机或额外 reviewer。
