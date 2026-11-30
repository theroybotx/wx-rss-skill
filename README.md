# wx-rss-skill

让有桌面访问权限的 Agent 在 Linux 微信中查找公众号文章。可以按标题、关键词或最近一次推送选文，返回微信原文链接、分析文章，或把正文保存为 Markdown。完成后关闭本次打开的搜索和文章标签，保留微信登录及用户原有的标签。

## 使用

需要 Ubuntu amd64 的 X11 桌面，以及能在同一用户会话中运行 Shell、查看截图的 Agent。已在 Ubuntu 24.04 上用 Codex 和 Grok Bot 实测。首次使用时，技能可通过 OpenCLI 下载腾讯官方微信安装包，由系统安装，再由用户扫码确认登录。后续调用复用已有会话。

克隆时使用技能名作为本地目录名，便于宿主识别。

```bash
git clone https://github.com/theroybotx/wx-rss-skill.git wechat-article-reader
```

将该目录放入宿主的技能目录，或让 Agent 读取目录里的 `SKILL.md`。[技能入口](SKILL.md) · [依赖与安装步骤](references/linux.md)

- “给我 CVer 最新一篇的微信原文链接。” 默认取最近一次推送的头条，跳过置顶文章。
- “把这个公众号最新一期的所有文章列出来。” 返回同一批推送中的每篇文章。
- “在 CVer 找最近一篇讲空间智能的文章，分析作者的论据，把正文存成 Markdown。” 输出原文文件，并在回复里给出分析。

## 运行测试

在仓库根目录运行。测试使用合成文章和剪贴板数据，无需微信账号。完整运行 HTML 转换测试需要 Node.js 和 npm 安装的 OpenCLI 2.0.3；缺少任一项时，这项测试会跳过。

```bash
bash -n scripts/setup-wechat
node --check scripts/clipboard_markdown.cjs
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```
