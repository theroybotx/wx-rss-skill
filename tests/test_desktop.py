import runpy
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "desktop.py"
WINDOW = "0x123"
OLD_LINK = "https://mp.weixin.qq.com/s/previous_article"
NEW_LINK = "https://mp.weixin.qq.com/s/current_article"


class ScreenshotDependencyTest(unittest.TestCase):
    def test_only_screenshot_requires_imagemagick(self):
        main = runpy.run_path(str(SCRIPT))["main"]
        window = {"id": WINDOW, "app": "WeChatAppEx", "visible": True}
        with (patch.dict("os.environ", {"DISPLAY": ":synthetic", "XDG_SESSION_TYPE": "x11"}),
              patch.dict(main.__globals__, windows=lambda: [window], geometry=lambda _: (0, 0, 900, 800)),
              patch.object(sys, "argv", [str(SCRIPT), "shot", WINDOW, "unused.png"]),
              patch("shutil.which", return_value=None) as which,
              patch("subprocess.check_output", side_effect=AssertionError("unexpected capture")),
              self.assertRaises(ValueError) as error):
            main()
        which.assert_called_once_with("import")
        for detail in ("ImageMagick", "宿主", "command -v import"):
            self.assertIn(detail, str(error.exception))


class CopyLinkTest(unittest.TestCase):
    def run_copy_link(self, copied_link, stdout):
        current_text = OLD_LINK
        elapsed = 0

        def set_text(value, _length):
            nonlocal current_text
            current_text = value

        def click_button(_connection, _button, pressed, _delay):
            if not pressed and copied_link is not None:
                set_text(copied_link, -1)

        def sleep(seconds):
            nonlocal elapsed
            elapsed += seconds

        clipboard = SimpleNamespace(set_text=set_text, wait_for_text=lambda: current_text)
        display = Mock()
        gi = ModuleType("gi")
        gi.require_version = Mock()
        repository = ModuleType("gi.repository")
        repository.Gdk = SimpleNamespace(Display=SimpleNamespace(get_default=lambda: display), SELECTION_CLIPBOARD=1)
        repository.GdkX11 = Mock()
        repository.Gtk = SimpleNamespace(Clipboard=SimpleNamespace(get=lambda *_: clipboard),
                                         events_pending=lambda: False)
        xlib = Mock()
        xlib.XOpenDisplay.return_value = 1
        xtest = Mock(XTestFakeButtonEvent=click_button)
        geometry = """Map State: IsViewable
Absolute upper-left X: 0
Absolute upper-left Y: 0
Width: 900
Height: 800
"""
        replies = {
            ("xwininfo", "-root", "-tree"): f'{WINDOW} "Article": ("reader" "WeChatAppEx") 900x800',
            ("xwininfo", "-id", WINDOW, "-stats"): geometry,
            ("xwininfo", "-id", WINDOW): geometry,
            ("xprop", "-root", "_NET_ACTIVE_WINDOW"): f"_NET_ACTIVE_WINDOW(WINDOW): window id # {WINDOW}",
        }

        with (patch.dict(sys.modules, {"gi": gi, "gi.repository": repository}),
              patch.dict("os.environ", {"DISPLAY": ":synthetic", "XDG_SESSION_TYPE": "x11"}),
              patch.object(sys, "argv", [str(SCRIPT), "copy-link", WINDOW, "300", "400"]),
              patch("subprocess.check_output", side_effect=lambda args, **_: replies[args]),
              patch("ctypes.CDLL", side_effect=[xlib, xtest]),
              patch("time.monotonic", side_effect=lambda: elapsed),
              patch("time.sleep", side_effect=sleep),
              redirect_stdout(stdout)):
            runpy.run_path(str(SCRIPT), run_name="__main__")

    def test_failed_copy_does_not_return_previous_article(self):
        stdout = StringIO()
        with self.assertRaises(SystemExit) as error:
            self.run_copy_link(None, stdout)
        self.assertTrue(error.exception.code)
        self.assertEqual(stdout.getvalue(), "")

    def test_success_returns_the_link_copied_by_the_click(self):
        for copied in (NEW_LINK, OLD_LINK):
            with self.subTest(copied=copied):
                stdout = StringIO()
                self.run_copy_link(copied, stdout)
                self.assertEqual(stdout.getvalue(), f"{copied}\n")


if __name__ == "__main__":
    unittest.main()
