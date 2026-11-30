# wx-rss-skill

让有桌面访问权限的 Agent 在 Linux 微信中查找公众号文章。可以按标题、关键词或最近一次推送选文，返回微信原文链接、分析文章，或把正文保存为 Markdown。完成后关闭本次打开的搜索和文章标签，保留微信登录及用户原有的标签。

## 使用

需要 Ubuntu amd64 的 X11 桌面，以及获准在同一用户会话中运行 Shell、查看文章窗口的 Agent。Skill 先只读检查，只在已有、已登录的微信会话中查文。若检查发现未安装，会提示你自行从微信 Linux 官网安装后重试；若未登录或登录已过期，会提示你自行打开客户端并扫码登录后重试。若桌面可访问，但微信主窗口收在托盘或搜索栏状态不明，请自行显示主窗口，确认搜索栏可用后重试。

遇到 Wayland、缺少工具或 Agent 连不上桌面时，可对照图形终端和 Agent 的执行终端排查。查原文链接和保存已核对的纯文本均无需 OpenCLI 或浏览器。若文章只开放预览，结果会标明可核实的范围并附原文链接。[Ubuntu 桌面排查](references/linux.md#桌面检查失败时) · [各导出方式的依赖](references/linux.md#按任务准备依赖)

克隆时使用技能名作为本地目录名，便于宿主识别。

```bash
git clone https://github.com/theroybotx/wx-rss-skill.git wechat-article-reader
```

将该目录放入宿主的技能目录，或让 Agent 读取目录里的 `SKILL.md`。[技能入口](SKILL.md) · [Linux 桌面要求与命令](references/linux.md)

- “给我 CVer 最新一篇的微信原文链接。” 默认取最近一次推送的头条，跳过置顶文章。
- “把这个公众号最新一期的所有文章列出来。” 返回同一批推送中的每篇文章。
- “在 CVer 找最近一篇讲空间智能的文章，分析作者的论据，把正文存成 Markdown。” 输出原文文件，并在回复里给出分析。

## 运行测试

在仓库根目录运行。测试使用模拟的窗口和登录状态、合成文章及剪贴板数据，无需微信账号。HTML 转换测试需要 PATH 中已有 Node.js 和 OpenCLI 2.0.3，缺少依赖时会跳过。CI 提供这两项依赖。

```bash
node --check scripts/clipboard_markdown.cjs
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```
