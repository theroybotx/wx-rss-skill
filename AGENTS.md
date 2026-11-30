# 仓库开发与评审

公众号文章读取的用户入口是根目录的 [SKILL.md](SKILL.md)。处理本仓的 GitHub Issue、PR、评审和合并时，使用 [ai-automation-workflow](.agents/skills/ai-automation-workflow/SKILL.md)。

工作流来自 [theroybotx/ai-automation-workflow 的固定版本](https://github.com/theroybotx/ai-automation-workflow/tree/47fcc2cb6eeff5c26d4088a891c9d537bd407922/.agents/skills/ai-automation-workflow)。实际实现方负责派审，Codex 实现时由 Cursor 独立评审，Cursor 实现时由 Codex 独立评审。将结果关联到当前 PR 的提交。

默认分支为 `main`。在仓库根目录执行 [README 里的测试命令](README.md#运行测试)。实机微信验收使用本机已授权的桌面。真实文章、登录二维码、桌面截图及安装日志保留在仓库外。

## 本仓验收

- GitHub 仓库 ID 为 `1477439958`，维护人为 `theroybotx`。检查 PR 当前提交上的 `Test the WeChat article reader`，在日志中确认 HTML 转换测试实际运行。
- Cursor 的独立结论取自对应提交的正式 Review。Codex 无发现时可核对其 Summary 内的完整提交 SHA 与完成状态。追加提交后重新核对。
- 原任务未收到回调时，直接到 GitHub 读取评审、行内线程和 CI。条件满足后，用已评审的完整 SHA 调用 squash 合并。
