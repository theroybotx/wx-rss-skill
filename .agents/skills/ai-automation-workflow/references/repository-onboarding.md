# 新仓库接入 AI Automation Workflow

接入 Agent 在首次接入仓库或变更默认分支、CI、评审服务、回传目标时执行本手册。收到目标仓和授权范围后，由你盘点现状、补齐配置、运行验收，并将仓库配置记录、试跑 PR 和证据交回原任务。日常开发与返工使用包内的[AI Automation Workflow](../SKILL.md)。从团队确认的版本安装。

## 1. 盘点目标仓并记录差异

先用已授权的 GitHub 连接读取目标仓的仓库 ID、全名、默认分支、已启用的合并方式和可见 CI。以目标仓的现状为起点；改名前后用仓库 ID 核对身份，并检查按仓库全名匹配的订阅。把下表填入团队的仓库清单或其链接的项目配置，列明本次需要修改的项。

| 项目 | 要填的实际值 |
| --- | --- |
| 范围 | 仓库全名、默认分支、维护人、接入负责人（恢复权限、派单与回传的联系人）、本次接入授权 |
| 任务入口与角色能力 | 逐个登记可接收或转交任务的入口、各 Agent 已授权且实测的实现或独立评审能力、GitHub 身份与证据。每次任务按实际产出方配对 |
| 评审与回传 | 谁负责触发、触发事件、谁接收、回到哪个任务或对话 |
| CI 与验收 | 必过检查名称、运行命令、预期结果；确无 CI 时写明依据 |
| 合并与发布 | 普通 PR 通过独立评审、必需 CI 和实际验收且符合分支保护后，由实现方直接合并。登记仓库合并方式。Roy 明确指定人工决定时，另列适用的 PR 或类别及授权来源。生产发布另记授权、环境、负责人和回滚方式 |
| Skill 版本 | 发布标签或提交 SHA、安装位置、实际能加载它的 Agent 运行环境 |

接入 Issue 可写成「每次任务按实际实现方派给独立评审方。本次试跑由 Codex 实现、Cursor 评审。普通 PR 达到仓库验收和合并条件后，由实现方直接合并。」若 Roy 指定某次试跑只做评审，把对应的 Issue 或 PR 及试跑终点记在试跑项下。已有记录中，把当时的分工归入试跑历史，分别登记可用的角色组合和明确适用的合并例外。

## 2. 按角色核对仓库权限

在 GitHub 的 GitHub App 安装设置中查看 **Repository access**，为承担相应角色的集成选择目标仓。已安装的应用只需核对现有授权。以下是各角色要完成的操作，可用来核对安装页请求的权限。

| 角色 | 在目标仓要能完成什么 |
| --- | --- |
| 接入 Agent | 使用实际获准的连接盘点并配置该仓的应用范围、Actions、规则和回传，记录每项结果。只有产品要求安装所有者授权或管理员批准时，才把具体授权动作交给对应负责人。 |
| 实现方 | 读取仓库、推送任务分支、开 PR，功能任务还需操作 Issue。核对执行普通 PR 合并所需的权限、分支保护与合并方式。 |
| 评审方 | 读取 Issue、PR 和评论，在 Issue 与原评论线程回复，以独立身份提交绑定 PR head 的正式 GitHub Review。 |
| 结果接收方 | 读取 PR、Review、Checks 和 Commit statuses，接收指定事件。只负责通知时授予读取所需的权限。 |

在本次授权内执行配置并回读结果。遇到 403 时记录目标仓、所用身份、失败操作与所需权限；通过产品的授权入口请求最小授权，同时完成其他可执行步骤。授权到位后从失败步骤继续。保留既有保护规则。凭据保存在集成的凭据存储或基础设施保险库，配置记录只写用途和保管方。[GitHub App 安装与仓库范围](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps)

### 登记共享账号下的实际执行方

为每个 Agent 登记产品标识、可承担的角色、预期 GitHub 登录名和 Bot 数字 ID、可核对的 App 或任务记录。允许两个产品共用同一 GitHub 登录。用试跑 Issue、PR 与各类评论验证 Skill 的首条可见署名；派审命令放在同一行最前面。检查普通评论的 `performed_via_github_app`；正式 Review 或行内对象可能只有 GitHub 的 Bot ID/类型，需对照本仓登记，必要时用匹配该对象与版本的任务记录补证。源平台自动写的反馈保留其原始格式。

用两个同账号的不同 Agent、代发、无署名历史和署名冲突验证归属。来源未核实则维持待审。所有者裁决可核对本人在已授权原对话中的明确决定，并记录对应任务；缺 App 字段本身不能证明是真人。接入新产品（例如 Gemini）由接入 Agent 验证同一套样例，分别登记实跑和未验证项。保存链接时使用获准的非敏感记录。

## 3. 验证各任务入口使用的 Skill 版本

把选定版本的完整技能目录（含 `SKILL.md` 和它引用的资源）随接入 PR 放到目标仓 `.agents/skills/ai-automation-workflow/`，或使用团队已有的集中分发方式。在每个已接入的实际执行环境打开目标仓，验证各 Agent 能定位同一版 Skill。分别从声明支持的入口发起任务，按实际产出方说明谁评审、用哪些证据判断完成、谁决定合并。若入口只负责转交，验证实际承接任务的 Agent 能加载该版本，并核对转交记录。记录哪些角色组合已实测、哪些待验证。[Codex Skills](https://developers.openai.com/codex/skills) · [Cursor Skills](https://cursor.com/docs/skills)

## 4. 配评审与回传

- **由 Codex 独立评审时**，在 Codex 的 Code Review 设置中选中目标仓，核对 **Review code → Automatic review**、覆盖哪些 PR，以及是否需要 **On every push**。若产品要求环境，为该目标仓创建或选择环境。用仓库级设置，记录实际选项。[Codex 评审设置](https://chatgpt.com/settings/code-review)
- **由 Cursor 独立评审时**，登记负责该仓的 Cursor 评审服务或巡检任务、GitHub 身份及触发方式。检测到 PR 后，评审方在实际 head 上提交正式 Review。要验证“无人提醒”，开测试 PR 后由现有机制自行发现；保存 Review 链接与触发时间。
- **回到原对话**：在接收端先启用目标仓的 `pull_request_review.submitted` 监听，包含机器人评审，并按 PR 或测试标题收窄范围。用 GitHub App 订阅或在目标仓 **Settings → Webhooks** 配置已有接收端。使用 Codex Summary 作完成证据时，同时接收并验证其 `issue_comment.created` 和 `issue_comment.edited`；需要 CI 回传时订阅 `check_run`、`check_suite` 或实际使用的事件。
- 自建接收端先验证 GitHub 签名并按 delivery ID 去重。事件到达后重读 PR。正式 Review 对比 `commit_id` 与 `head.sha`；Codex 只留 Summary 时核对评论作者、评论 ID 及 `codex-review-state:v1` 中 `code_review.commit_sha` 和 `status: completed`。旧提交的结果只归档。记录接收时间、Review 链接与接收任务，便于区分“GitHub 已提交”和“原对话已唤醒”。[GitHub webhook 事件](https://docs.github.com/en/webhooks/webhook-events-and-payloads#pull_request_review) · [签名验证](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries)

### Issue 和评论的独立评审

为每种计划使用的「实际产出方 → 独立评审方」组合分别登记派审入口。实现方写完或实质编辑 Issue 后，由接入的服务处理 GitHub `issues.opened/edited`，或由实现 Agent 在写完后通过获准入口主动派审。Cursor 在 GitHub 上支持从 Issue 指名调起 Cloud Agent；记录使用哪种方式。Issue 正文按标题和正文内容指纹，或标题与 `lastEditedAt`（初次用 `createdAt`）核对。新增评论会改变 Issue 的 `updatedAt`。30 分钟没结论时查原对象和派单记录，60 分钟向接入负责人报告一次，由其恢复入口。功能任务等待对方的结论。接收 PR Review 完成事件只覆盖回传环节。[Cursor Cloud Agents](https://cursor.com/docs/cloud-agent) · [Cursor Automations](https://cursor.com/docs/cloud-agent/automations)

接收 `issue_comment.created/edited` 时区分普通 Issue 与 PR 会话；PR 行内评论和回复用 `pull_request_review_comment.created/edited`。将新增或改写的实质内容交给另一方。按原对象 ID 和内容版本去重，只登记接单回执和已处理结论。对 Cursor 和 Codex 互审分别验证两个方向。对 Grok 等额外入口，按登记的转交或直接实现能力验证。各组合分别留下 Issue 正文、Issue 评论、PR 会话和行内回复的原链接、版本、对方身份与结论。注明哪些触发依赖实现 Agent 主动派审，哪些已验证为无人提醒触发。

## 5. 按项目接入 CI 和 GitHub Actions

1. 查看目标仓已有的检查和分支规则。若使用 GitHub Actions，在 **Settings → Actions → General** 核对允许的 Actions、默认权限及适用的外部贡献者限制；其他 CI 提供方可直接沿用。
2. 对照项目真实验收命令，在测试 PR 上验证现有工作流；如需新增 CI，由接入 Agent 按项目已采用的测试命令，在目标仓的独立 PR 中配置 `.github/workflows/`。常规读取代码的测试 job 可从 `permissions: { contents: read }` 起步，仅给真正执行写操作的 job 增权。自动评审本身无需新建 Actions workflow。[Actions 权限](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token)
3. 在 **Settings → Rules → Rulesets** 或既有分支保护中核对默认分支、必过检查名称、所需批准和 squash 设置。先让检查在 PR 上跑出真实名称，再将其列为必过项。GitHub 规则要求 `APPROVED` 时，正文写“通过”的 `COMMENTED` Review 仍需另行满足该规则。[分支保护](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
4. 在同一 head 上核对 check runs 和 commit statuses。已登记无 CI 且两者均为 0，按无 CI 记录；预期有 CI 时，推送后暂时为 0 表示还要等。重跑时看各检查的最新结果，按 Skill 的“返工、CI、合并与发布”处理失败、跳过及冲突。

## 6. 执行真实验收并留证

在本次授权的目标仓从最新默认分支开低风险测试 PR，记录 PR 链接和完整 head。试跑若仅限评审、通知或须经 Roy 确认，把限制记在该次试跑项下。走查后续普通 PR 的派单和仓库配置时，核对两处是否沿用团队默认值。只有 Roy 明确指定的例外才写入等候确认的要求。

| 检查 | 通过证据 |
| --- | --- |
| 任务入口与角色 | 同仓分别核对 Cursor 实现、Codex 实现时的评审分工。若使用 Grok，转交时核对承接方和派审记录，直接实现时核对已验证的独立评审方。缺少证据的组合标为待验证，已通过的组合可继续使用。 |
| 独立评审 | 指定评审身份提交的正式 Review，其 `commit_id` 等于当前 head。由 Codex 独立评审且无发现时，也可按 Skill 用同 SHA 的已完成 Summary。 |
| 新提交复审 | 首轮完成后追加一次无害提交；记录新旧两个 SHA。新一轮须有绑定新 SHA 的完成信号。 |
| 回传 | 未由人转述的真实评审事件唤醒了指定任务；该任务重读 GitHub 后确认作者及当前 SHA，记录正式 Review ID 或 Codex Summary 评论 ID。 |
| CI 与验收 | 保存该 head 的实际测试结果及检查链接，或记录已登记无 CI 且两项均为 0。 |
| 合并 | 试跑范围含合并且所有条件满足后，由实现方以已受评的完整 head SHA 合并。若 Roy 明确指定本次试跑须由他决定，先核实他对该 PR 的决定。登记最终合并 SHA，再按授权清理试跑分支。生产发布单独授权。 |

通过有权读取该私有仓的 GitHub CLI，在试跑 PR 上核对 GitHub 原始字段。把 `repo`、`pr`、`review` 换成此轮记录的值。

```sh
repo=OWNER/REPOSITORY
pr=PR_NUMBER
review=REVIEW_ID
head_sha=$(gh api "repos/$repo/pulls/$pr" --jq .head.sha)
gh api "repos/$repo/pulls/$pr/reviews/$review" --jq '{id, reviewer: .user.login, commit_id, state}'
gh api "repos/$repo/commits/$head_sha/check-runs" --jq .total_count
gh api "repos/$repo/commits/$head_sha/status" --jq '{sha, total_count, state}'
printf 'PR head: %s\n' "$head_sha"
```

由 Codex 独立评审且无发现，仅有 Summary 时读取该条 PR 会话评论（`gh api "repos/$repo/issues/comments/$comment_id"`），按第 4 节核对作者、标记的提交及完成状态，保存评论链接。需要检查结论时读取各 check run 和 commit status 的最新结果；上面的计数只用于核对是否存在 CI。

应用能看到仓库、接收器返回 200、GitHub 上出现表情，都只能证明对应的一步。哪一项未完成，就在接入记录写明该项、实际观察和负责人。需撤销接入时，仅移除本次新增的订阅、应用仓库授权或规则，并按其配置变更记录恢复。
