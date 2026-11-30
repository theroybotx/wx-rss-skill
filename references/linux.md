# Ubuntu 桌面操作

首版支持 Ubuntu amd64 的 X11 图形会话。普通用户 Shell 须能通过现有的 `DISPLAY` 访问同一用户已授权的桌面。远程 Shell 也需满足这一条件。使用 Wayland、无桌面容器或没有窗口访问权限时，请说明当前缺少的能力。

## 安装 skill 与首次调用

解压后保留 `wechat-article-reader/SKILL.md` 与同目录下的脚本。Codex 可将整目录放入用户技能目录。其他宿主若未提供相同的技能发现机制，选择获准运行本机命令的个人会话，传入解压后的 `SKILL.md` 地址。脚本需要由登录微信的普通用户执行。移动端或远程客户端也要连接到这台桌面。

例如，首次可说“读取这个 SKILL.md，在微信中找到 CVer 最新的头条并给我原文链接”。也可以说“在 CVer 里找最近一篇讲空间智能的文章，分析作者的论据，把原文保存为 Markdown”。

## 桌面依赖与会话检查

桌面辅助脚本使用系统 `/usr/bin/python3`、GTK 3 的 PyGObject、X11 工具和 ImageMagick。Ubuntu 对应软件包包括 `python3-gi`、`gir1.2-gtk-3.0`、`x11-utils`、`libxtst6`、`imagemagick`。正文导出需要 Python 3.10 或以上。网页正文获取和本地 HTML 转换还需要 PATH 中已有的 OpenCLI（测试版本 2.0.3）和 Node.js。

在根目录执行 `scripts/desktop.py preflight`。先读取返回的状态。若有候选主窗口，只依据宿主当前提供的非图像界面信息或用户当下对该窗口的明确确认，按 [Skill 入口](../SKILL.md) 的说明传入对应窗口 ID。仅在 `ready` 后进行下文的查文操作。

- `not_installed` 时结束本次任务，请用户自行从[微信 Linux 官网](https://linux.weixin.qq.com/)安装后重试。
- `login_required` 表示已确认当前为登录页或登录已过期，请用户自行打开微信客户端，扫码登录后重试。
- `unconfirmed` 表示尚不能确认已登录。主窗口隐藏或证据不明时，请用户自行显示已授权主窗口，确认搜索栏可用后重试。检查时不截图、不点托盘，也不收集凭据或二维码。

## 看见控件再操作

以下命令仅用于已确认会话中的搜索页和文章窗口。遇到登录页、过期或验证提示立即停止，收尾时也不得继续截图或输入。下列变量代表已确认的目标窗口和从截图量取的坐标。默认截图宽 900 像素，点击与滚动按同一宽度换算。调整截图宽度时，在点击命令上传入相同的 `--width`。裁剪截图的坐标原点位于裁剪区域左上角，点击前换算回完整窗口。每次布局或窗口变化后重新核对目标。截图输出必须是新文件。

```bash
work=$(mktemp -d)
scripts/desktop.py list
scripts/desktop.py shot "$window" "$work/view.png"
scripts/desktop.py click "$window" "$x" "$y"
scripts/desktop.py paste "$window" "$query"
scripts/desktop.py key "$window" Return
scripts/desktop.py scroll "$window" "$x" "$y" 4
```

主窗口的搜索建议可能是独立 Qt 弹窗，重新 list 后针对该弹窗操作。公众号页面和文章标签通常同属一个 WeChatAppEx 窗口。菜单浮层若未出现在窗口截图上，可对前台文章窗口用 `shot --overlay` 观察。看清“复制链接”菜单项后执行 `scripts/desktop.py copy-link "$window" "$x" "$y"`。它先清除旧剪贴板再点击，只返回本次复制的新地址。执行 `paste`、复制链接和复制正文会使用桌面剪贴板。

```bash
scripts/desktop.py selection "$window" "$work/page.txt" --contains "$title" --html-file "$work/page.html"
scripts/export_article.py --url "$url" --output-dir "$dir" --html-file "$work/page.html" \
  --title "$title" --account "$account" --date "$published" --start "$first" --end "$last"
```

OpenCLI 的网页导出需要可用的浏览器连接。导出脚本检查返回的文章状态和实际生成的文件。如果 Browser Bridge 未连接，可在仍能确认已登录的文章窗口中读取并转换正文 HTML。遇到验证页时停止并告知用户。
