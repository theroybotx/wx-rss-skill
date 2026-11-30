# Ubuntu 桌面操作

首版支持 Ubuntu amd64 的 X11 图形会话。需要普通用户 Shell、微信自己的窗口访问权限以及查看本地图片的能力。远程 Shell 应连接目标用户的现有桌面。脚本会从该用户的 systemd 会话读取 DISPLAY 和 XAUTHORITY。使用 Wayland 或仅有无桌面容器时，向用户说明当前缺少的能力。

## 安装 skill 与首次调用

解压后保留 `wechat-article-reader/SKILL.md` 与同目录下的脚本。Codex 可将整目录放入用户技能目录。其他宿主若未提供相同的技能发现机制，选择获准运行本机命令的个人会话，传入解压后的 `SKILL.md` 地址。脚本需要由登录微信的普通用户执行。移动端或远程客户端也要连接到这台桌面。

例如，首次可说“读取这个 SKILL.md，在微信中找到 CVer 最新的头条并给我原文链接”。也可以说“在 CVer 里找最近一篇讲空间智能的文章，分析作者的论据，把原文保存为 Markdown”。宿主需要能查看截图，或提供能观察同一桌面的工具。

## 依赖、安装与启动

桌面辅助脚本使用系统 `/usr/bin/python3`、GTK 3 的 PyGObject、X11 工具和 ImageMagick。Ubuntu 对应软件包包括 `python3-gi`、`gir1.2-gtk-3.0`、`x11-utils`、`libxtst6`、`imagemagick`。首次下载微信需要 Node.js 20.18.1 或以上、npm、curl。导出需要 Python 3.10 或以上。OpenCLI 以 npm 分发；测试版本为 2.0.3。若系统尚未提供，可执行下列用户级安装。将用户级 bin 目录加入当前 PATH。

```bash
npm install --global --prefix "$HOME/.local" --ignore-scripts @jackwener/opencli@2.0.3
export PATH="$HOME/.local/bin:$PATH"
scripts/setup-wechat
scripts/desktop.py list
```

`setup-wechat --download-only DIRECTORY` 只下载和验证安装包。首次启动可使用桌面应用菜单中的微信。在从 Shell 启动的进程会随命令结束被回收的宿主，可用 `systemd-run --user --collect /usr/bin/wechat`。已有会话收在托盘时，执行 `scripts/desktop.py show` 或点击微信托盘图标显示主窗口。

## 看见控件再操作

下列变量代表当前窗口和从截图量取的坐标。默认截图宽 900 像素，点击与滚动按同一宽度换算。调整截图宽度时，在点击命令上传入相同的 `--width`。裁剪截图的坐标原点位于裁剪区域左上角，点击前换算回完整窗口。每次布局或窗口变化后重新查看。截图输出必须是新文件。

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

OpenCLI 的网页导出需要可用的浏览器连接。默认 Browser Bridge 未连接或文章出现微信验证页时，仅凭命令退出码无法确认导出。导出脚本检查返回的文章状态和实际生成的文件。缺少浏览器连接时，直接走已经登录的微信客户端 HTML 回退即可。

前台权限、扫码和系统认证由宿主按自己的机制提供。桌面权限不足时，报告失败的动作。公众号搜索和阅读无需读取聊天数据库、转移 Cookie 或关闭系统安全设置。
