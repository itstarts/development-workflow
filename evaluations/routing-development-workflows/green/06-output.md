workflow_route: blocked
scope_summary: 已确认导出命令偶发生成空文件；本次仅路由，不实施修复
risk_facts: 根因及影响边界未知，可能涉及本地序列化、文件写入、公开下载协议或后台异步任务；仓库无额外代码、日志或验证事实，局部验证能否充分证明结果未知；存在用户未提交文件，常用测试可能写缓存，故只读诊断未运行测试；这些未知原应路由 standard，但所需 creating-product-requirements 未在当前运行时暴露
implementation_approval: pending
destination_capability: null
next_action: 暴露 creating-product-requirements 运行时能力后，按 standard 路由移交上述范围与风险事实
