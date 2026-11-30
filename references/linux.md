# Ubuntu 桌面操作

首版支持 Ubuntu amd64 的 X11 图形会话。普通用户 Shell 须能通过现有的 `DISPLAY` 访问同一用户已授权的桌面。远程 Shell 也需满足这一条件。使用 Wayland、无桌面容器或没有窗口访问权限时，请说明当前缺少的能力。

## 安装 skill 与首次调用

解压后保留 `wechat-article-reader/SKILL.md` 与同目录下的脚本。Codex 可将整目录放入用户技能目录。其他宿主若未提供相同的技能发现机制，选择获准运行本机命令的个人会话，传入解压后的 `SKILL.md` 地址。脚本需要由登录微信的普通用户执行。移动端或远程客户端也要连接到这台桌面。

例如，首次可说“读取这个 SKILL.md，在微信中找到 CVer 最新的头条并给我原文链接”。也可以说“在 CVer 里找最近一篇讲空间智能的文章，分析作者的论据，把原文保存为 Markdown”。

## 桌面检查失败时

从根目录运行 `scripts/desktop.py preflight`。`not_installed` 时，请用户自行从[微信 Linux 官网](https://linux.weixin.qq.com/)安装后重试。`login_required` 时，请用户自行打开微信客户端，扫码登录后重试。`unconfirmed` 时按具体原因处理。

请用户在**运行微信的 Ubuntu 电脑**上，以同一普通用户打开图形桌面的终端。以下命令只查看会话类型、显示地址、探测工具和根窗口信息。

```bash
printenv XDG_SESSION_TYPE
printenv DISPLAY
command -v xwininfo
xwininfo -root -stats
```

图形终端应显示 `x11`、非空的 `DISPLAY` 和 `xwininfo` 路径，最后一条应能返回根窗口信息。请在 Agent 的执行终端复查同一组命令。

| 检查结果 | 用户可以怎样恢复 |
| --- | --- |
| `wayland` | 若已有获准的 Xorg 会话，可连接该会话。若需切换，请先保存工作并自行注销桌面，在 Ubuntu 登录页选择用户，若齿轮菜单提供 **Ubuntu on Xorg**，选中后登录。在新终端复查会话类型和根窗口。[Ubuntu 会话选择说明](https://documentation.ubuntu.com/release-notes/22.04/) |
| `no_display` 或仅图形终端查询成功 | 用同一普通用户从查询成功的图形终端启动已授权的本地执行端，或在宿主中重新选择这个已有桌面并按提示授权。远端调用须连接这里的执行端；纯云端或无桌面容器若选不到目标桌面，请改用获授权的本地执行端。再从 Agent 终端查询根窗口。 |
| `missing_xwininfo` | 请用户自行通过 Ubuntu 软件来源准备 `x11-utils`，再运行 `command -v xwininfo` 和根窗口查询。 |
| `x11_query_failed` | 当前进程没能读取目标显示。若本机图形终端也失败，先确认会话是 X11 且能找到 `xwininfo`。必要时请用户保存工作后重新登录已有的 Xorg 桌面，或请桌面管理员恢复该账号的正常会话，再复查。若只有 Agent 端失败，按上面的本地执行端接入方法处理。 |
| `window_unconfirmed` | 根窗口可读后，若微信收进托盘，请用户自行显示主窗口并确认搜索栏可用。用当前非图像观察或用户对同一可见窗口的明确确认，按 [Skill 入口](../SKILL.md) 核对窗口 ID。 |
| `missing_desktop_dependency` | 按返回的组件名和下表准备桌面工具，在同一 Agent 终端复查。 |

恢复后在 Agent 终端重新运行 `scripts/desktop.py preflight`。检查使用普通用户权限；不要猜测并覆盖 `DISPLAY`、复制授权凭据或放开 X11 的访问控制，也不要通过试点窗口或截图测试权限。

## 按任务准备依赖

只检查本次要用的路径。提示缺件时，请用户或管理员在目标机自行准备对应组件，再从同一执行终端复查。

| 操作 | 需要的组件及复查方法 |
| --- | --- |
| 确认桌面、查找和复制链接 | 初始探测使用 `/usr/bin/python3` 和 `xwininfo`。确认搜索栏后，窗口输入和剪贴板还需 `xprop`（`x11-utils`）、GTK 3 的 Python 绑定与 GdkX11（`python3-gi`、`gir1.2-gtk-3.0`）、`libx11-6` 和 `libxtst6`。用 `command -v xprop` 复查工具，重新确认当前搜索栏和窗口 ID 后运行 `scripts/desktop.py preflight --search-window "$window"` 复查库。使用 `shot` 时才需要 ImageMagick 的 `import`，用 `command -v import` 检查即可。 |
| 已核对的纯文本导出（`--text-file`） | 需要 Python 3.10 或以上，用 `python3 --version` 复查。无需 Node.js、OpenCLI 或浏览器。 |
| 本地 HTML 转换（`--html-file`） | 另需 PATH 中已有 Node.js 及 OpenCLI（测试版本 2.0.3）。用 `node --version` 和 `command -v opencli` 复查，然后再次转换本地文件；无需浏览器连接。 |
| 网页获取正文 | 除 Node.js 和 OpenCLI，还需其可用的浏览器连接。用户可在自己的浏览器连接就绪后重试。同一已授权客户端中若仍能核对原文，也可改走本地 HTML 或已核对的纯文本。 |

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

导出后读回 JSON 和实际文件核对。遇到安全验证立即停止操作。付费预览、已删除或正文未加载完整时，按 [Skill 入口](../SKILL.md) 说明已核实的可见范围，保留原文链接。
