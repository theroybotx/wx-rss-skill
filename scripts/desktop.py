#!/usr/bin/python3
"""Observe and operate identified WeChat windows on the current Linux X11 desktop."""

import argparse
import ctypes as C
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def output(*args):
    return subprocess.check_output(args, text=True, env={**os.environ, "LC_ALL": "C"})


def unconfirmed(reason, message, **details):
    return {"status": "unconfirmed", "reason": reason, "message": message, **details}


def session_problem():
    if os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland":
        return unconfirmed(
            "wayland",
            "当前使用 Wayland。请保存工作后自行注销，在 Ubuntu 登录界面的齿轮菜单中选择可用的 Xorg 会话，"
            "再登录同一用户。在图形终端用 echo \"$XDG_SESSION_TYPE\" 确认为 x11，从该终端启动已授权宿主后重试。",
        )
    if not os.environ.get("DISPLAY"):
        return unconfirmed(
            "no_display",
            "当前 Shell 没有 DISPLAY。请在目标 Ubuntu 桌面以运行微信的普通用户打开图形终端，"
            "确认 echo \"$DISPLAY\" 有输出且 xwininfo -root -stats 成功。从该终端启动已授权宿主，"
            "或将远端执行连接到这个现有会话后重试。",
        )


NATIVE = {"wechat", "weixin"}
CLASSES = NATIVE | {"wechatappex", "com.tencent.wechatappex"}


def windows():
    rows = []
    for line in output("xwininfo", "-root", "-tree").splitlines():
        match = re.match(r'\s*(0x[\da-f]+) .*?\("([^"]+)" "([^"]+)"\)\s+(\d+)x(\d+)', line, re.IGNORECASE)
        if match and match[3].lower() in CLASSES and min(int(match[4]), int(match[5])) >= 60:
            try:
                visible = "Map State: IsViewable" in output("xwininfo", "-id", match[1], "-stats")
            except subprocess.CalledProcessError:
                continue  # A transient popup disappeared during enumeration.
            rows.append(
                {
                    "id": match[1].lower(),
                    "app": match[3],
                    "width": int(match[4]),
                    "height": int(match[5]),
                    "visible": visible,
                }
            )
    return rows


def geometry(wid):
    info = output("xwininfo", "-id", wid)
    if "Map State: IsViewable" not in info:
        raise ValueError("Window is no longer visible; list again")
    return [
        int(re.search(label + r":\s+(-?\d+)", info)[1])
        for label in ("Absolute upper-left X", "Absolute upper-left Y", "Width", "Height")
    ]


def valid_url(value):
    u = urlsplit(value)
    if u.scheme != "https" or u.netloc != "mp.weixin.qq.com" or re.search(r"[\s<>\\]", value):
        return False
    if re.fullmatch(r"/s/[A-Za-z0-9_-]+", u.path):
        return True
    return u.path in ("/s", "/s/") and {"__biz", "mid", "idx"} <= parse_qs(u.query).keys()


def missing_desktop_dependencies():
    missing = []
    if not shutil.which("xprop"):
        missing.append("xprop（x11-utils）")
    try:
        import gi

        for namespace in ("Gtk", "Gdk", "GdkX11"):
            gi.require_version(namespace, "3.0")
    except (ImportError, ValueError):
        missing.append("系统 Python 的 GTK 3 绑定（python3-gi、gir1.2-gtk-3.0）")
    for library, package in (("libX11.so.6", "libx11-6"), ("libXtst.so.6", "libxtst6")):
        try:
            C.CDLL(library)
        except OSError:
            missing.append(f"{library}（{package}）")
    return missing


def preflight(search_window, login_window):
    """Cross-check a fresh, non-image observation against visible native windows."""
    problem = session_problem()
    if problem:
        return problem
    try:
        rows = windows()
    except FileNotFoundError:
        return unconfirmed(
            "missing_xwininfo",
            "找不到窗口查询工具 xwininfo。请在目标 Ubuntu 的软件包管理工具中安装 x11-utils，或请管理员安装。"
            "从同一图形终端用 command -v xwininfo 和 xwininfo -root -stats 验证后重试。",
        )
    except (OSError, ValueError, subprocess.SubprocessError):
        return unconfirmed(
            "x11_query_failed",
            "X11 窗口查询失败。请在目标桌面以运行微信的同一普通用户打开图形终端，"
            "确认 echo \"$DISPLAY\" 有输出，运行 xwininfo -root -stats。查询成功后从该终端启动已授权宿主，"
            "或将远端执行重新连接到同一桌面后重试。若图形终端也失败，请核对 X11 会话，必要时保存工作、"
            "重新登录该 Xorg 桌面或请桌面管理员恢复访问，再运行同一查询。",
        )
    launcher = shutil.which("wechat") or shutil.which("weixin") or shutil.which("wechat", path="/usr/bin")
    if not (rows or launcher or search_window or login_window):
        return {
            "status": "not_installed",
            "message": "请自行从微信 Linux 官网 https://linux.weixin.qq.com/ 安装微信后重试。",
        }
    visible = [r["id"] for r in rows if r["visible"] and r["app"].lower() in NATIVE]
    if login_window and search_window is None and login_window.lower() in visible:
        return {"status": "login_required", "message": "请自行打开微信客户端，扫码登录后重试。"}
    if search_window and login_window is None and search_window.lower() in visible:
        missing = missing_desktop_dependencies()
        if missing:
            return unconfirmed(
                "missing_desktop_dependency",
                "请自行在目标 Ubuntu 桌面准备这些查文组件：" + "、".join(missing)
                + "。从同一图形终端重跑 scripts/desktop.py preflight，确认当前搜索栏并复查依赖后重试。",
                missing=missing,
            )
        return {"status": "ready", "window": search_window.lower()}
    return unconfirmed(
        "window_unconfirmed",
        "请自行显示已授权的微信主窗口，确认当前搜索栏是否可用。重新运行 scripts/desktop.py preflight，"
        "用当次对应的可见主窗口 ID 核对后重试。",
        windows=visible,
    )


def write_private(path, data):
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as out:
        out.write(data)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("list")
    check = sub.add_parser("preflight", help="check prerequisites without starting or operating WeChat")
    check.add_argument(
        "--search-window", metavar="XID", help="native window observed with a usable post-login search field"
    )
    check.add_argument(
        "--login-window", metavar="XID", help="native window observed requiring login or reauthentication"
    )
    for action in ("shot", "click", "key", "paste", "scroll", "copy-link", "selection"):
        q = sub.add_parser(action)
        q.add_argument("window", help="current WeChat window XID from list")
        if action in ("shot", "selection"):
            q.add_argument("file", type=Path, help="new private output file")
        if action == "shot":
            q.add_argument(
                "--overlay", action="store_true", help="capture a popup over the focused window"
            )
            q.add_argument("--crop", nargs=4, type=int, metavar=("X", "Y", "W", "H"))
        if action in ("shot", "click", "scroll", "copy-link"):
            q.add_argument(
                "--width", type=int, default=900, help="screenshot width / click coordinate scale"
            )
        if action in ("click", "scroll", "copy-link"):
            q.add_argument("x", type=int)
            q.add_argument("y", type=int)
        if action == "scroll":
            q.add_argument("steps", type=int, help="positive moves down")
        if action in ("key", "paste"):
            q.add_argument("value", help="e.g. Ctrl+w or query text")
        if action == "selection":
            q.add_argument(
                "--html-file", type=Path, help="new file for rich clipboard HTML if provided by WeChat"
            )
            q.add_argument("--contains", required=True, help="expected public article title")
    args = p.parse_args()
    if args.action == "preflight":
        result = preflight(args.search_window, args.login_window)
        print(json.dumps(result, ensure_ascii=False))
        if result["status"] != "ready":
            sys.exit(1)
        return
    problem = session_problem()
    if problem:
        raise ValueError(problem["message"])
    rows = windows()
    if args.action == "list":
        print(json.dumps(rows))
        return
    if args.window.lower() not in {row["id"].lower() for row in rows}:
        raise ValueError("Target is not a visible WeChat application window")
    app = next(r["app"].lower() for r in rows if r["id"] == args.window.lower())
    if args.action in ("selection", "copy-link") and app not in (
        "wechatappex",
        "com.tencent.wechatappex",
    ):
        raise ValueError("Select the verified public article reader window")
    if args.action == "key" and args.value == "Ctrl+w" and app in ("wechat", "weixin"):
        raise ValueError("Close only an owned reader tab, use Escape in the main window")
    x, y, w, h = geometry(args.window)
    if args.action == "shot":
        if not shutil.which("import"):
            raise ValueError(
                "截图需要 ImageMagick 的 import 命令。可用宿主已有的观察能力查看已确认的搜索或文章窗口；"
                "如需使用此命令，请自行准备 imagemagick，以 command -v import 确认后重试。"
            )
        if args.width < 1 or args.width > 8192:
            raise ValueError("Invalid screenshot width")
        cmd = ["import", "-window", args.window]
        if args.overlay:
            if output("xprop", "-root", "_NET_ACTIVE_WINDOW").split()[-1] != args.window:
                raise ValueError("Overlay capture requires the target in the foreground")
            cmd = ["import", "-window", "root", "-crop", f"{w}x{h}{x:+}{y:+}", "+repage"]
        if args.crop:
            a, b, c, d = args.crop
            if min(a, b) < 0 or min(c, d) < 1 or a + c > w or b + d > h:
                raise ValueError("Crop outside window")
            cmd.extend(["-crop", f"{c}x{d}+{a}+{b}", "+repage"])
        cmd.extend(["-resize", f"{args.width}x", "png:-"])
        write_private(args.file, subprocess.check_output(cmd))
        return
    import gi

    gi.require_version("Gdk", "3.0")
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gdk, GdkX11, Gtk

    display = Gdk.Display.get_default()
    if not display:
        raise ValueError("Cannot connect to the target X11 display")
    window = GdkX11.X11Window.foreign_new_for_display(display, int(args.window, 16))
    xlib = C.CDLL("libX11.so.6")
    xt = C.CDLL("libXtst.so.6")
    xlib.XOpenDisplay.restype = C.c_void_p
    conn = C.c_void_p(xlib.XOpenDisplay(None))
    if not conn:
        raise ValueError("XOpenDisplay failed")

    def key(chord):
        codes = []
        for name in chord.split("+"):
            name = {
                "Ctrl": "Control_L",
                "Shift": "Shift_L",
                "Alt": "Alt_L",
                "Enter": "Return",
                "Esc": "Escape",
            }.get(name, name)
            code = xlib.XKeysymToKeycode(conn, xlib.XStringToKeysym(name.encode()))
            if not code:
                raise ValueError("Unknown key " + name)
            codes.append(code)
        for code in codes:
            xt.XTestFakeKeyEvent(conn, code, 1, 0)
        for code in reversed(codes):
            xt.XTestFakeKeyEvent(conn, code, 0, 0)
        xlib.XSync(conn, 0)

    # Menus and Qt transient popups can take an input grab. Preserve that grab.
    if args.action in ("click", "scroll", "key", "paste", "selection", "copy-link"):
        active = output("xprop", "-root", "_NET_ACTIVE_WINDOW").strip().split()[-1]
        if active != args.window:
            transient = output("xprop", "-id", args.window, "WM_TRANSIENT_FOR")
            if (
                active and transient.strip().endswith(active)
            ) or "Override Redirect State: yes" in output("xwininfo", "-id", args.window, "-stats"):
                if active not in {r["id"] for r in rows if r["visible"]}:
                    raise ValueError("Popup no longer belongs to the foreground task")
            else:
                window.focus(0)
                display.sync()
                time.sleep(0.15)
                current = output("xprop", "-root", "_NET_ACTIVE_WINDOW").strip().split()[-1]
                if current != args.window:
                    raise ValueError("Window did not receive focus")
    if args.action in ("click", "scroll", "copy-link"):
        if args.width < 1:
            raise ValueError("Invalid coordinate scale")
        px, py = round(args.x * w / args.width), round(args.y * w / args.width)
        if not (0 <= px < w and 0 <= py < h):
            raise ValueError("Point outside window")
        if args.action == "copy-link":
            clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
            clipboard.set_text("", -1)
            display.sync()
        xt.XTestFakeMotionEvent(conn, -1, x + px, y + py, 0)
        button = 1 if args.action != "scroll" else (5 if args.steps > 0 else 4)
        times = 1 if args.action != "scroll" else min(abs(args.steps), 30)
        for _ in range(times):
            xt.XTestFakeButtonEvent(conn, button, 1, 0)
            xt.XTestFakeButtonEvent(conn, button, 0, 0)
        xlib.XSync(conn, 0)
        if args.action == "copy-link":
            until = time.monotonic() + 2
            while time.monotonic() < until:
                while Gtk.events_pending():
                    Gtk.main_iteration_do(False)
                value = (clipboard.wait_for_text() or "").strip()
                if valid_url(value):
                    print(value)
                    return
                time.sleep(0.05)
            raise ValueError("Copy Link did not supply a fresh official article URL")
        return
    if args.action == "key":
        key(args.value)
        return
    clip = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
    if args.action == "paste":
        clip.set_text(args.value, -1)
        key("Ctrl+v")
        # Keep selection ownership alive while the native app requests the text.
        until = time.monotonic() + 0.55
        while time.monotonic() < until:
            while Gtk.events_pending():
                Gtk.main_iteration_do(False)
            time.sleep(0.01)
    else:
        clip.set_text("", -1)
        key("Ctrl+a")
        key("Ctrl+c")
        time.sleep(0.25)
        value = clip.wait_for_text() or ""
        if not args.contains.strip() or args.contains not in value:
            raise ValueError("Article selection did not contain expected title")
        write_private(args.file, value.encode("utf-8"))
        if args.html_file:
            data = clip.wait_for_contents(Gdk.Atom.intern("text/html", False))
            if data and data.get_length() > 0:
                write_private(args.html_file, bytes(data.get_data()))
            else:
                print("WeChat supplied plain text only.", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
