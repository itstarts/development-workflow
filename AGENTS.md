# AGENTS.md — development-workflow

## 仓库目标

- 本仓库只发布一个 `developing-software` skill：小需求直接推进，大需求先形成并评审 requirements + design package，再拆成有界子需求实施。
- 运行时流程保持单一，不恢复 PRD → spec → plan → prompt 链，不提供会话级 collaboration Hook，也不维护项目专属 reviewer。
- skill 必须自包含，不读取插件缓存、其它 skill 安装目录或本机固定路径。

## 修改规则

- 写入前读取本文件、相关源码和测试，检查 `git status` 与当前 diff，保留用户已有变更。
- 行为变化先增加能表达目标合同的失败测试或场景，再做最小实现；纯文档和机械变化使用最窄静态检查。
- 大小需求判定、父文档、子需求和文档 package 评审属于同一个 workflow，不拆成多个 skill 或重复 handoff。
- 只修改当前需求需要的文件，不做无关重构、依赖升级或发布操作。
- plugin manifest、marketplace、skill 名称、安装文档和验证器属于同一公开契约，变化时同步更新。
- 不把密钥、凭证、真实用户数据、task/thread 标识符或本机绝对路径写入仓库。

## 验证与复审

- skill 定向验证：`.venv/bin/python scripts/check.py --skill developing-software`。
- 完整仓库验证：`.venv/bin/python scripts/check.py --full`。
- 改变 skill 触发条件、用户可见流程、plugin manifest 或安装边界时，验证后由未参与实现的独立 reviewer 检查最新完整 diff。
- reviewer 发现范围内阻断项后，修复、重跑受影响验证，并由同一 reviewer 复审；`APPROVED` 后结束。

## Git 与外部状态

- 未经用户明确要求，不 commit、push、merge、rebase、tag、release、安装或修改正式 Codex 配置。
- 开发只修改本仓库；正式安装副本和插件缓存必须通过单独授权的安装流程更新。
- 源码仓库与正式安装副本、插件缓存位于不同路径是正常状态；不得仅凭路径差异判断版本不一致，只有 manifest 版本、固定 ref/tag 或文件内容比较提供不一致证据时才能作出该结论。
