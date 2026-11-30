# 新仓库接入 AI Automation Workflow

接入 Agent 在首次接入仓库或变更默认分支、CI、评审服务、回传目标时执行本手册。收到目标仓和授权范围后，由你盘点现状、补齐配置、运行验收，并将仓库配置记录、试跑 PR 和证据交回原任务。日常开发与返工使用包内的[AI Automation Workflow](../SKILL.md)。从团队确认的版本安装。使用[接入记录模板](onboarding-record-template.md)记录实际配置、未验证项和证据；先建立记录，再逐项验收。配置保存成功、任务接单和真实验收通过是不同阶段。

## 1. 盘点目标仓并记录差异

先用已授权的 GitHub 连接读取目标仓的仓库 ID、全名、默认分支、已启用的合并方式和可见 CI。以目标仓的现状为起点；改名前后用仓库 ID 核对身份，并检查按仓库全名匹配的订阅。把下表填入团队的仓库清单或其链接的项目配置，列明本次需要修改的项。

| 项目 | 要填的实际值 |
| --- | --- |
| 范围 | 仓库全名、默认分支、维护人、接入负责人（恢复权限、派单与回传的联系人）、本次接入授权 |
| 任务入口与角色能力 | 实际产品/运行入口、任务或配置链接、获准操作及实际输出、GitHub 身份、适用仓与证据。相同 Bot 的不同入口分别验证 |
| 评审与回传 | 评审派发与结果接收分别登记：触发事件、过滤条件、机器人覆盖、接收任务、订阅标识、支持/缺失信号、复查兜底、一次性/长期及停用条件 |
| CI 与验收 | 必过检查名称、运行命令、预期结果；确无 CI 时写明依据 |
| 合并与发布 | 普通 PR 通过独立评审、必需 CI 和实际验收且符合分支保护后，由实现方直接合并。登记仓库合并方式。Roy 明确指定人工决定时，另列适用的 PR 或类别及授权来源。生产发布另记授权、环境、负责人和回滚方式 |
| Skill 版本 | 发布标签或提交 SHA、安装位置、实际能加载它的 Agent 运行环境 |

接入 Issue 可写成「每次任务按实际实现方派给独立评审方。本次试跑由 Codex 实现、Cursor 评审。普通 PR 达到仓库验收和合并条件后，由实现方直接合并。」若 Roy 指定某次试跑只做评审，把对应的 Issue 或 PR 及试跑终点记在试跑项下。已有记录中，把当时的分工归入试跑历史，分别登记可用的角色组合和明确适用的合并例外。

## 2. 按角色核对仓库权限

先用已有的授权连接器及实际 Agent 入口核对能读、能写的操作，查看工具的真实参数并验证输出。工具不叫 `submit_review`、CLI 只读、能发表评论或 Bot 名称相同，都不足以判断正式 Review 能力。只有确需检查安装范围或变更权限时，再使用 GitHub App 安装设置；按角色核对 **Repository access**，仅选择获准目标仓。已有入口能够完成时，不要求所有者重新登录后台或授权。

| 角色 | 在目标仓要能完成什么 |
| --- | --- |
| 接入 Agent | 使用实际获准的连接盘点并配置该仓的应用范围、Actions、规则和回传，记录每项结果。只有产品要求安装所有者授权或管理员批准时，才把具体授权动作交给对应负责人。 |
| 实现方 | 读取仓库、推送任务分支、开 PR，功能任务还需操作 Issue。核对执行普通 PR 合并所需的权限、分支保护与合并方式。 |
| 评审方 | 读取 Issue、PR 和评论，在 Issue 与原评论线程回复，以独立身份提交绑定 PR head 的正式 GitHub Review。 |
| 结果接收方 | 读取 PR、Review、Checks 和 Commit statuses，接收指定事件。只负责通知时授予读取所需的权限。 |

在本次授权内执行配置并回读结果。分别记录工具缺少动作、运行环境限制、真实 API 拒绝、套餐限制和未尝试，不把它们统一写成权限不足。遇到 403 时保留目标仓、所用身份、失败操作和原始错误；先按错误原因判断是否真需增权。只有已证实缺少所需权限且产品要求所有者批准时，才通过授权入口请求最小授权，同时完成其他步骤。授权到位后从失败步骤继续。不得用另一凭据绕过拒绝，也不因诊断失败全局启用 Bugbot、修改付费设置或放宽评审要求。保留既有保护规则。凭据保存在集成的凭据存储或基础设施保险库，配置记录只写用途和保管方。[GitHub App 安装与仓库范围](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps)

### 登记共享账号下的实际执行方

为每个 Agent 登记产品标识、可承担的角色、预期 GitHub 登录名和 Bot 数字 ID、可核对的 App 或任务记录。允许两个产品共用同一 GitHub 登录。用试跑 Issue、PR 与各类评论验证 Skill 的首条可见署名；派审命令放在同一行最前面。检查普通评论的 `performed_via_github_app`；正式 Review 或行内对象可能只有 GitHub 的 Bot ID/类型，需对照本仓登记，必要时用匹配该对象与版本的任务记录补证。源平台自动写的反馈保留其原始格式。

用两个同账号的不同 Agent、代发、无署名历史和署名冲突验证归属。来源未核实则维持待审。所有者裁决可核对本人在已授权原对话中的明确决定，并记录对应任务；缺 App 字段本身不能证明是真人。接入新产品（例如 Gemini）由接入 Agent 验证同一套样例，分别登记实跑和未验证项。保存链接时使用获准的非敏感记录。

## 3. 验证各任务入口使用的 Skill 版本

把选定版本的完整技能目录（含 `SKILL.md` 和它引用的资源）随接入 PR 放到目标仓 `.agents/skills/ai-automation-workflow/`，或使用团队已有的集中分发方式。在每个已接入的实际执行环境打开目标仓，验证各 Agent 能定位同一版 Skill。分别从声明支持的入口发起任务，按实际产出方说明谁评审、用哪些证据判断完成、谁决定合并。若入口只负责转交，验证实际承接任务的 Agent 能加载该版本，并核对转交记录。记录哪些角色组合已实测、哪些待验证。[Codex Skills](https://developers.openai.com/codex/skills) · [Cursor Skills](https://cursor.com/docs/skills)

## 4. 配评审与回传

### 4.1 验证评审入口

- **由 Codex 独立评审时**，先核对现有仓库设置及真实行为。需要配置时，在 Code Review 设置中选中目标仓，核对 **Review code → Automatic review**、覆盖哪些 PR，以及 **On every push**。若产品要求环境，为目标仓创建或选择环境。记录实际选项与开 PR、新提交两类证据。[Codex 评审设置](https://chatgpt.com/settings/code-review)
- **由 Cursor 独立评审时**，登记负责该仓的实际评审服务、巡检任务或主动派审入口、配置/任务链接、GitHub 身份和可用操作。分别验证发现 PR、执行审查、写回正式 Review，不能把 `@cursor` 接单回执当作三项均通过。同一个 `cursor[bot]` 可能对应不同运行入口，不能从旧仓成功直接推断新仓已接入。
- 要验证“无人提醒”，先建立接收端，再开测试 PR，让已配置机制自行发现。主动派审可作为获准的正常路径，但须如实记为“实现 Agent 主动派审”，不把它标成评审服务自行触发。每次推送后以新 head 再验证。

**Cursor 正式 Review 的可复现路径**

1. 评审方重读 PR head、说明、diff、仓库规则和验收证据，完成独立审查。
2. 查看本次实际工具 schema。可以用已获准的正式 Review 动作；若原生行内评审功能也能生成正式 Review，可使用该功能。`ManagePullRequest.post_comment` 的行内模式已在 2026-11-30 的 [wx-rss-skill PR #1](https://github.com/theroybotx/wx-rss-skill/pull/1#pullrequestreview-6107952802) 验证；工具及参数仍以本次入口实际提供的为准。
3. 使用行内模式时，定位真实 diff 中适用的文件和行，写入包含首行身份、完整所审 SHA、审查结论及依据的评论；写入前再次核对 head。不要为产生 Review 而制造缺陷、修改代码或提交空结论。
4. 从 GitHub 读取 `pulls/{pr}/reviews`，核对可信作者、已提交状态、`commit_id == head.sha`；再读 `pulls/{pr}/comments`，以 `pull_request_review_id` 找到关联结论。正文为空的 `COMMENTED` Review 可以由关联行内结论提供实质内容；[本次关联结论](https://github.com/theroybotx/wx-rss-skill/pull/1#discussion_r4735828151)即为例证。普通 `issues/{pr}/comments` 仍不是正式 Review。
5. 按仓库规则判断能否放行。`COMMENTED` 不等于 `APPROVED`；分支保护要求批准时还须满足该要求。未提交的 `PENDING`、旧 SHA 或缺乏完整结论均不能作为完成证据。记录 Review ID、关联评论 ID、作者和完整 SHA。
6. 若现有获准功能不能完成，报告具体动作、真实错误及已验证替代入口。不得只因缺少某个工具名称就要求增权，也不得用只读 CLI、另取 token 或由实现方代交来冒充独立评审。

### 4.2 建立目标仓的结果接收

评审派发与结果回传是两项配置。仅设置评审服务，或只复制 Skill，都不会自动建立回到原任务的订阅。

1. **确认接收端能力。** 先读取所选连接器/平台的当前事件 schema 或官方说明。分别记录 GitHub 能发出的事件和该接收端实际支持的事件、子类型、机器人开关与过滤条件。不要凭事件名称猜测平台支持。
2. **保存获准订阅。** 在接收端为目标仓启用 `pull_request_review.submitted`，包含机器人评审，指向能够继续执行的原任务或接续任务。使用现有 GitHub App 订阅，或在仓库 **Settings → Webhooks** 配置已获准的接收端。不要同时建立重复消费者；自建接收端验证签名，并按 delivery ID 去重。
3. **核对过滤范围。** 用仓库 ID 和当前全名核对目标；PR、作者、标题或标签过滤必须匹配本次授权。作者从 GitHub 返回值解析，不猜用户名。支持字段时，将 `enable_reviews`、`include_bot_reviews` 显式设为真；需要且已获准接收新评论或新提交时，再开启对应的 `enable_comments`、`enable_commit_updates`。字段名以当前 schema 为准，不能把本段当作跨平台通用 API。
4. **回读配置。** 记录订阅标识、启用状态、精确过滤条件、机器人覆盖、接收任务、创建/核对时间和负责恢复的人。意外停用先查原因；不要未经核实反复重建订阅。仓库级 Webhooks 列表为空不代表没有 GitHub App 订阅；读取失败也不代表没有配置。
5. **验证真实投递与接续。** 收到真实候选事件后重读 PR。正式 Review 比对 `commit_id` 与 `head.sha`；Codex Summary 核对可信作者、评论 ID、`code_review.commit_sha` 及 `status: completed`。记录事件/运行标识、接收时间、被唤醒任务和读取结果。普通回执、接收器 HTTP 200、启用状态或主动轮询都不能替代真实唤醒证据。
6. **验证最后一个完成信号。** 按下面的事件表处理 Review、Codex Summary 与 CI 到达顺序。条件齐备后由实现方继续合并，或按本次明确限制报告终态；不能收到一次事件后只查询一次便永远停止。

| 所需变化 | GitHub 来源 | 接收端必须核对什么 |
| --- | --- | --- |
| PR 打开/转为就绪、head 更新 | `pull_request` 的 opened / ready_for_review / synchronize | 是否覆盖新提交；发现后按新 SHA 派审 |
| 正式 Review | `pull_request_review.submitted` | 是否包含指定机器人；确认关联结论与 head |
| Codex Summary 创建/原地编辑 | `issue_comment.created/edited` | 创建与编辑分别验证；创建回执不能代替完成编辑 |
| PR 行内评论/回复变化 | `pull_request_review_comment.created/edited` | 创建、回复和编辑的实际覆盖范围 |
| CI 最后完成 | `check_run`、`check_suite` 或实际 CI 事件 | 是否覆盖当前工作流及最终完成状态，不能假定 PR 事件会再次发生 |
| 非 PR 的 Issue 正文/评论 | `issues`、`issue_comment` | 是否支持非 PR 对象，不能用 PR 监听宣称已覆盖 |

例如，2026-11-30 本次 ChatGPT Automations 的 GitHub schema 支持 PR 事件、新建评论、正式评审及可选机器人/提交更新，但不支持评论编辑、非 PR Issue 和 CI 完成；这是当日能力记录，接入时须重新发现，不写成永久限制。

**缺失事件的兜底必须能够再次执行。** 在授权内选择支持该信号的已有接收端，或登记一个实际可运行的复查任务，写明执行者、对象范围、下次运行、最大等待/停止条件与恢复入口。频率和时延须符合平台能力。复查时重读当前 head 的所有门槛，按仓库/对象/head/版本去重；它是复查，不是 webhook。无法建立接收或复查时，将该项标为阻塞或部分通过，不能承诺“无人值守”。不要仅写“继续等待”、让 Roy 转告结果，或只做本轮有界复读而不登记下一次执行。

### 4.3 从试跑转入长期接入

- 先按用户授权确定是单次试跑、单 PR 跟进，还是仓库长期接入，记录范围与停用条件。只有单 PR 授权时，不扩大到全仓。
- 长期接入的订阅覆盖获准的后续 PR，并明确实际实现方/评审方组合。测试 PR 合并只结束该 PR 的处理，不停用仓库订阅。一次性试跑订阅完成后可以停用，但不能据此称新仓长期接入完成。
- 从试跑切换到长期范围时，保存并回读长期订阅、验证它覆盖新的获准 PR，再按去重策略停用重复试跑订阅。记录谁恢复停用/失效的入口。仓库改名、迁移、默认分支或接收任务变化时，重新核对仓库 ID、过滤条件和真实投递。
- 事件不携带新的授权。接续任务核实原任务范围、实际实现方和人工决定例外；仓库监听不等于可合并所有外部 PR。保留用户取消或撤销权限的处理方式。

### Issue 和评论的独立评审

为每种计划使用的「实际产出方 → 独立评审方」组合分别登记派审入口。实现方写完或实质编辑 Issue 后，由接入的服务处理 GitHub `issues.opened/edited`，或由实现 Agent 在写完后通过获准入口主动派审。Cursor 在 GitHub 上支持从 Issue 指名调起 Cloud Agent；记录使用哪种方式。Issue 正文按标题和正文内容指纹，或标题与 `lastEditedAt`（初次用 `createdAt`）核对。新增评论会改变 Issue 的 `updatedAt`。30 分钟没结论时查原对象和派单记录，60 分钟向接入负责人报告一次，由其恢复入口。功能任务等待对方的结论。接收 PR Review 完成事件只覆盖回传环节。[Cursor Cloud Agents](https://cursor.com/docs/cloud-agent) · [Cursor Automations](https://cursor.com/docs/cloud-agent/automations)

依第 4.2 节核对实际能力：接收 `issue_comment.created/edited` 时区分普通 Issue 与 PR 会话；PR 行内评论和回复用 `pull_request_review_comment.created/edited`。不支持的信号必须登记可执行的复查或其他获准入口。将新增或改写的实质内容交给另一方。按原对象 ID 和内容版本去重，只登记接单回执和已处理结论。对 Cursor 和 Codex 互审分别验证两个方向。对 Grok 等额外入口，按登记的转交或直接实现能力验证。各组合分别留下 Issue 正文、Issue 评论、PR 会话和行内回复的原链接、版本、对方身份与结论。注明哪些触发依赖实现 Agent 主动派审，哪些已验证为无人提醒触发。

## 5. 按项目接入 CI 和 GitHub Actions

1. 查看目标仓已有的检查和分支规则。若使用 GitHub Actions，在 **Settings → Actions → General** 核对允许的 Actions、默认权限及适用的外部贡献者限制；其他 CI 提供方可直接沿用。
2. 对照项目真实验收命令，在测试 PR 上验证现有工作流；如需新增 CI，由接入 Agent 按项目已采用的测试命令，在目标仓的独立 PR 中配置 `.github/workflows/`。常规读取代码的测试 job 可从 `permissions: { contents: read }` 起步，仅给真正执行写操作的 job 增权。自动评审本身无需新建 Actions workflow。[Actions 权限](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token)
3. 在 **Settings → Rules → Rulesets** 或既有分支保护中核对默认分支、必过检查名称、所需批准和 squash 设置。先让检查在 PR 上跑出真实名称，再将其列为必过项。GitHub 规则要求 `APPROVED` 时，正文写“通过”的 `COMMENTED` Review 仍需另行满足该规则。[分支保护](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
4. 在同一 head 上核对 check runs 和 commit statuses。已登记无 CI 且两者均为 0，按无 CI 记录；预期有 CI 时，推送后暂时为 0 表示还要等。重跑时看各检查的最新结果，按 Skill 的“返工、CI、合并与发布”处理失败、跳过及冲突。

## 6. 执行真实验收并留证

接入状态使用“未配置 / 已配置待验证 / 部分通过 / 范围内通过 / 阻塞”。只有本次声明范围内的必要能力均有证据，才能标为范围内通过；缺项须指明能力、原因、负责人和继续入口。不得把旧仓的成功、创建订阅或一次人工查询写成新仓的完整接入验收。

在本次授权的目标仓从最新默认分支开低风险测试 PR，记录 PR 链接和完整 head。试跑若仅限评审、通知或须经 Roy 确认，把限制记在该次试跑项下。走查后续普通 PR 的派单和仓库配置时，核对两处是否沿用团队默认值。只有 Roy 明确指定的例外才写入等候确认的要求。

| 检查 | 通过证据 |
| --- | --- |
| 任务入口与角色 | 同仓分别核对 Cursor 实现、Codex 实现时的评审分工。若使用 Grok，转交时核对承接方和派审记录，直接实现时核对已验证的独立评审方。缺少证据的组合标为待验证，已通过的组合可继续使用。 |
| 独立评审 | 指定评审身份提交的正式 Review，其 `commit_id` 等于当前 head。由 Codex 独立评审且无发现时，也可按 Skill 用同 SHA 的已完成 Summary。 |
| 新提交复审 | 首轮完成后追加一次无害提交；记录新旧两个 SHA。新一轮须有绑定新 SHA 的完成信号。 |
| 回传与续接 | 未由人转述的真实评审事件唤醒指定任务，重读作者及当前 SHA；记录事件/运行标识与 Review/Summary ID。分别验证 CI 最后完成、Summary 原地编辑等信号；若用兜底复查，保留其实际唤醒记录并标明路径。 |
| CI 与验收 | 保存该 head 的实际测试结果及检查链接，或记录已登记无 CI 且两项均为 0。 |
| 长期接入 | 记录已启用的仓库订阅和停用条件；获准的新 PR 能被发现并继续处理，测试 PR 结束不误停长期订阅。仅做单次试跑时标明不适用。 |
| 合并 | 试跑范围含合并且所有条件满足后，由实现方以已受评的完整 head SHA 合并。若 Roy 明确指定本次试跑须由他决定，先核实他对该 PR 的决定。登记最终合并 SHA，再按授权清理试跑分支。生产发布单独授权。 |

优先用现有授权连接器读取同样的字段；也可通过有权读取该私有仓的 GitHub CLI，在试跑 PR 上核对 GitHub 原始字段。把 `repo`、`pr`、`review` 换成此轮记录的值。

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

将最终结果写回接入记录：声明范围、配置状态、各项证据、当前限制和下一执行入口。授权范围包含合并时，没有最终合并 SHA 就不能标为该路径完整通过。Skill 更新后逐仓登记固定安装版本与受影响入口的复验结果，不自动改其他仓。

应用能看到仓库、接收器返回 200、GitHub 上出现表情，都只能证明对应的一步。哪一项未完成，就在接入记录写明该项、实际观察和负责人。需撤销接入时，仅移除本次新增的订阅、应用仓库授权或规则，并按其配置变更记录恢复。
