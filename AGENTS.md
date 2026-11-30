# 仓库开发与评审

公众号文章读取的用户入口是根目录的 [SKILL.md](SKILL.md)。处理本仓的 GitHub Issue、PR、评审和合并时，使用 [ai-automation-workflow](.agents/skills/ai-automation-workflow/SKILL.md)。

工作流来自 [theroybotx/ai-automation-workflow 的固定版本](https://github.com/theroybotx/ai-automation-workflow/tree/47fcc2cb6eeff5c26d4088a891c9d537bd407922/.agents/skills/ai-automation-workflow)。实际实现方负责派审，Codex 实现时由 Cursor 独立评审，Cursor 实现时由 Codex 独立评审。将结果关联到当前 PR 的提交。

默认分支为 `main`。在仓库根目录执行 [README 里的测试命令](README.md#运行测试)。实机微信验收使用本机已授权的桌面。真实文章、登录二维码、桌面截图及安装日志保留在仓库外。
