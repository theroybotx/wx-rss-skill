import json
import os
import re
import runpy
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
XID = "0x123"
NATIVE = (XID, "WeChat", True)


class PreflightTest(unittest.TestCase):
    def check(self, *arguments, rows=(), launcher=True, display=":synthetic",
              session_type="x11", x11_denied=False, missing=()):
        # Run the first script command in the actual user entry point.
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        command = re.search(r"\bscripts/[\w.-]+(?: [\w-]+)?", skill).group().split()
        self.assertEqual(command, ["scripts/desktop.py", "preflight"])
        script = ROOT / command[0]
        argv = [str(script), *command[1:], *arguments]

        tree = [f'{wid} "Synthetic": ("fixture" "{app}") 900x800' for wid, app, _ in rows]
        replies = {("xwininfo", "-root", "-tree"): "\n".join(tree)}
        for wid, _, visible in rows:
            state = "IsViewable" if visible else "IsUnMapped"
            replies["xwininfo", "-id", wid, "-stats"] = f"Map State: {state}"

        dependency_checks = []

        def query(args, **_):
            self.assertIn(tuple(args), replies, f"unexpected preflight command: {args}")
            if "xwininfo" in missing:
                raise FileNotFoundError("xwininfo")
            if x11_denied:
                raise subprocess.CalledProcessError(1, args)
            return replies[tuple(args)]

        def which(name, *, path=None):
            if name == "xprop":
                dependency_checks.append(name)
                return None if name in missing else "/synthetic/bin/xprop"
            self.assertIn(name, {"wechat", "weixin"})
            return "/synthetic/bin/wechat" if launcher and name == "wechat" else None

        def require_typelib(name, version):
            self.assertIn(name, {"Gtk", "Gdk", "GdkX11"})
            self.assertEqual(version, "3.0")
            dependency_checks.append(name)
            if name in missing:
                raise ValueError(name)

        def load_library(name):
            self.assertIn(name, {"libX11.so.6", "libXtst.so.6"})
            dependency_checks.append(name)
            if name in missing:
                raise OSError(name)
            return object()  # No X11 or Xtst functions may be called by preflight.

        stdout = StringIO()
        env = {"DISPLAY": display, "XDG_SESSION_TYPE": session_type, "PATH": "/synthetic/bin"}
        gi = None if "gi" in missing else SimpleNamespace(require_version=require_typelib)
        with (patch.dict(os.environ, env, clear=True),
              patch.dict(sys.modules, {"gi": gi}),
              patch.object(sys, "argv", argv),
              patch("shutil.which", side_effect=which),
              patch("subprocess.check_output", side_effect=query),
              patch("subprocess.Popen", side_effect=AssertionError("unexpected child process")),
              patch("ctypes.CDLL", side_effect=load_library),
              redirect_stdout(stdout)):
            code = 0
            try:
                runpy.run_path(str(script), run_name="__main__")
            except SystemExit as exc:
                code = exc.code
        payload = json.loads(stdout.getvalue())
        self.assertEqual(code == 0, payload["status"] == "ready", payload)
        if payload["status"] != "ready" and payload.get("reason") != "missing_desktop_dependency":
            self.assertEqual(dependency_checks, [])
        return payload

    def test_confirmed_search_on_visible_native_window(self):
        # A running client also proves installation for nonstandard launcher paths.
        for launcher in (True, False):
            with self.subTest(launcher=launcher):
                result = self.check("--search-window", XID, rows=[NATIVE], launcher=launcher)
                self.assertEqual(result["status"], "ready")
                self.assertEqual(result["window"], XID)

    def test_client_missing(self):
        result = self.check(launcher=False)
        self.assertEqual(result["status"], "not_installed")
        self.assertIn("https://linux.weixin.qq.com/", result["message"])
        self.assertIn("重试", result["message"])

    def test_login_screen_including_expired_session(self):
        # The same native XID may show search and later return to the login screen.
        self.assertEqual(self.check("--search-window", XID, rows=[NATIVE])["status"], "ready")
        result = self.check("--login-window", XID, rows=[NATIVE])
        self.assertEqual(result["status"], "login_required")
        for word in ("打开", "扫码", "重试"):
            self.assertIn(word, result["message"])

    def test_unconfirmed_observations_stop(self):
        cases = [
            ("closed", [], []),
            ("visible window without observed controls", [NATIVE], []),
            ("stale XID", [NATIVE], ["--search-window", "0x234"]),
            ("reader alone", [(XID, "WeChatAppEx", True)], ["--search-window", XID]),
            ("tray", [(XID, "WeChat", False)], ["--search-window", XID]),
            ("conflicting controls", [NATIVE], ["--search-window", XID, "--login-window", XID]),
        ]
        for scenario, rows, args in cases:
            with self.subTest(scenario=scenario):
                result = self.check(*args, rows=rows)
                self.assertEqual(result["status"], "unconfirmed")
                self.assertEqual(result["reason"], "window_unconfirmed")
                self.assertIn("确认当前搜索栏", result["message"])
                self.assertIn("重试", result["message"])

    def test_missing_display_never_starts_a_desktop_session(self):
        for launcher in (True, False):
            with self.subTest(launcher=launcher):
                result = self.check(display="", launcher=launcher)
                self.assertEqual(result["status"], "unconfirmed")
                self.assertEqual(result["reason"], "no_display")
                for detail in ("图形终端", "$DISPLAY", "xwininfo -root -stats", "重试"):
                    self.assertIn(detail, result["message"])

    def test_wayland_reports_xorg_recovery_even_with_xwayland_display(self):
        result = self.check(session_type="wayland")
        self.assertEqual(result["reason"], "wayland")
        for detail in ("Xorg", "$XDG_SESSION_TYPE", "x11", "重试"):
            self.assertIn(detail, result["message"])

    def test_missing_xwininfo_names_ubuntu_package_and_manual_check(self):
        result = self.check(missing=["xwininfo"])
        self.assertEqual(result["reason"], "missing_xwininfo")
        for detail in ("x11-utils", "command -v xwininfo", "xwininfo -root -stats", "重试"):
            self.assertIn(detail, result["message"])

    def test_inaccessible_desktop_cannot_rule_out_a_running_client(self):
        result = self.check(launcher=False, x11_denied=True)
        self.assertEqual(result["status"], "unconfirmed")
        self.assertEqual(result["reason"], "x11_query_failed")
        for detail in ("同一普通用户", "xwininfo -root -stats", "重试"):
            self.assertIn(detail, result["message"])

    def test_missing_desktop_dependencies_after_search_confirmation(self):
        for component, package in (("xprop", "x11-utils"), ("gi", "python3-gi"),
                                   ("GdkX11", "gir1.2-gtk-3.0"), ("libX11.so.6", "libx11-6"),
                                   ("libXtst.so.6", "libxtst6")):
            with self.subTest(missing=component):
                result = self.check("--search-window", XID, rows=[NATIVE], missing=[component])
                self.assertEqual(result["status"], "unconfirmed")
                self.assertEqual(result["reason"], "missing_desktop_dependency")
                for detail in (package, "preflight", "重试"):
                    self.assertIn(detail, result["message"])

    def test_retired_setup_commands_are_absent(self):
        self.assertFalse((ROOT / "scripts" / "setup-wechat").exists())
        files = [ROOT / name for name in ("SKILL.md", "README.md", "references/linux.md")]
        files.extend((ROOT / ".github" / "workflows").glob("*.yml"))
        files.extend(path for path in (ROOT / "scripts").iterdir() if path.is_file())
        for path in files:
            with self.subTest(path=path):
                source = path.read_text(encoding="utf-8")
                for command in ("setup-wechat", "--download-only", "desktop.py show",
                                "StatusNotifierItem.Activate", "systemd-run --user --collect /usr/bin/wechat"):
                    self.assertNotIn(command, source)


if __name__ == "__main__":
    unittest.main()
