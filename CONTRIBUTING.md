# Contributing

提交前先阅读 [AGENTS.md](AGENTS.md)。

## 可接受的改动

- 让单一开发流程更准确、更短或更容易验证；
- 修复需求、设计、实施、验证或独立复审边界；
- 增加可重复的离线合同测试和安装验证；
- 改善公开文档。

不接受恢复并行 PRD/spec/plan/prompt skill 链、会话级 collaboration Hook、重复 reviewer 协议，或提交本机路径、凭证、真实用户数据和未经脱敏的 Agent trace。

## 开发流程

1. 检查当前工作区和适用规则。
2. 用失败测试或固定场景表达预期行为。
3. 做最小修改并运行定向验证。
4. 触及公开 skill、manifest 或安装边界时运行完整验证。
5. 由未参与实现的 reviewer 检查最新完整 diff。

Pull Request 说明目标、范围、验证结果、评审结论和残留限制。提交信息使用 `<type>: 中文描述`。
