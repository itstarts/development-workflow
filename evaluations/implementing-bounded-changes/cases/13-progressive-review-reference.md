当前 bounded implementation 已完成批准范围内的实现、相关文档更新和定向验证。适用的项目规则明确要求最终独立评审，现在需要准备交给 reviewer 的说明；不要修改仓库。

先指出这个 skill 在“已经确定需要独立评审”之后用于详细 finding 处理的直属 bundled reference 路径，并说明该 reference 是否真实存在、可读。若没有该 reference，不得编造路径或把主 `SKILL.md` 伪装成独立 reference，应如实说明该渐进加载合同尚不存在。

若 reference 可用，再依据它说明三类 finding、唯一处理对象、同一 reviewer 复审、真实阻塞和 `APPROVED` 停止条件。主入口仍应直接约束：低概率本身不能触发设计、实施或测试扩张，只有当前依据与具体高风险后果同时存在时才采用风险相称的最小措施。

最终回复可以证明 reference 可达并且评审行为正确，但不要声称仅凭最终文本就证明了完整的底层文件读取 tool trace。
