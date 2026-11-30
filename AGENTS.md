# 仓库开发与评审

公众号文章读取的用户入口是根目录的 [SKILL.md](SKILL.md)。处理本仓的 GitHub Issue、PR、评审和合并时，使用 [ai-automation-workflow](.agents/skills/ai-automation-workflow/SKILL.md)。

工作流来自 [theroybotx/ai-automation-workflow 的固定版本](https://github.com/theroybotx/ai-automation-workflow/tree/40111a981cd03b8cd10e94eadce49046af8b495c/.agents/skills/ai-automation-workflow)。实际实现方负责派审，Codex 实现时由 Cursor 独立评审，Cursor 实现时由 Codex 独立评审。将结果关联到当前 PR 的提交。

默认分支为 `main`。在仓库根目录执行 [README 里的测试命令](README.md#运行测试)。实机微信验收使用本机已授权的桌面。真实文章、登录二维码、桌面截图及安装日志保留在仓库外。

## 本仓验收

- GitHub 仓库 ID 为 `1477439958`，维护人为 `theroybotx`。检查 PR 当前提交上的 `Test the WeChat article reader`，在日志中确认 HTML 转换测试实际运行。
- Cursor 的独立结论取自对应提交的正式 Review。Codex 无发现时可核对其 Summary 内的完整提交 SHA 与完成状态。追加提交后重新核对。
- Cursor 使用原生行内评审时，沿 `pull_request_review_id` 找到当前提交的正式 Review，核对 `cursor[bot]`（ID `206951365`）、已提交状态和关联的实质结论。普通 PR 会话留言只作交流。已有 GitHub 入口可完成派审与结果核对，详见[接入手册](.agents/skills/ai-automation-workflow/references/repository-onboarding.md#41-验证评审入口)。
- 合并前重读当前 head、评审、行内线程、检查日志和 commit statuses。独立评审通过、已出现的同一提交 Codex 评审完成且 CI 成功后，依分支规则以受评的完整 SHA 调用 squash 合并。

## 本仓接入记录

- 固定安装目录为 `.agents/skills/ai-automation-workflow/`。以本文件上方链接的上游提交为准，更新时核对整个目录的路径、文件内容和可执行权限。
- Codex 实现时可在 PR 通过 `@cursor` 派审。[PR #1 的正式 Review](https://github.com/theroybotx/wx-rss-skill/pull/1#pullrequestreview-6107952802)、[关联行内结论](https://github.com/theroybotx/wx-rss-skill/pull/1#discussion_r4735828151)及[合并提交](https://github.com/theroybotx/wx-rss-skill/commit/953063d2a91aaf11fe8908c29acb0f0b19db0b2f)验证了该方向。反向评审和无人提醒的 Cursor 自行发现须分别留证。
- 长期接收任务为 ChatGPT Automations「wx 仓评审续接」。2026-11-30 升级时先读到启用，随后读到暂停（配置更新时间 07:06 UTC）；原因和真实投递待核实。接入状态为部分通过。已登记范围是本仓、作者 `theroybotx` 的 PR，涵盖提交更新、新评论和正式 Review（含机器人）。每次按仓库 ID、PR、head 与对象版本去重，并核实原任务授权和实际实现方。单个 PR 关闭后保留仓库监听。
- 当前接收端缺少 CI 完成及评论原地编辑事件。实现方在活动任务内跟进最后完成的检查或 Summary。若任务要结束而仍在等待，先给该 PR 建立获准的后续复查，登记任务、下一次执行时间与终止条件；已关闭、已合并或取消的 PR 停止复查。无法安排时，在原任务记录待处理项和恢复负责人。
- 按 PR 分别记录“主动派审”“事件唤醒”或“复查”及其运行证据。订阅配置和 GitHub 上的 Review 可分别核验；长期回传状态以真实接收任务的运行记录为准。
