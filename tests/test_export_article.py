import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "export_article.py"
URL = "https://mp.weixin.qq.com/s/test_article-ID"
TITLE = "测试：同名/文章"
ACCOUNT = "测试公众号"
DATE = "2026-11-29 17:32"
BODY = (
    "## 正文开头\n\n这是一段。\n\n- 第一项\n- 第二项\n\n"
    "> 引用保留。\n\n![图](https://example.org/image.png)\n\n**最后一段。**"
)


class ExportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        self.out = self.work / "文章"
        self.text = self.work / "选文.md"
        self.text.write_text(f"文章导航\n{BODY}\n写留言\n", encoding="utf-8")
        self.headers = ["--title", TITLE, "--account", ACCOUNT, "--date", DATE, "--author", "可见署名"]
        self.edges = ["--start", "正文开头", "--end", "最后一段。"]

    def cli(self, args, url=URL, env=None):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--url", url, "--output-dir", str(self.out), *args],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )
        return result.returncode, json.loads(result.stdout or result.stderr)

    def desktop(self, *extra, url=URL):
        return self.cli(["--text-file", str(self.text), *self.headers, *self.edges, *extra], url=url)

    def adapter(self, body=BODY, url=URL, status="success"):
        fixture = self.work / "download.md"
        fixture.write_text(
            f"# {TITLE}\n> 公众号: {ACCOUNT}\n> 发布时间: {DATE}\n> 原文链接: {url}\n\n---\n\n{body}\n",
            encoding="utf-8",
        )
        fake = self.work / "opencli"
        fake.write_text(
            """#!/usr/bin/env python3
import json, os, sys, shutil
from pathlib import Path
args = sys.argv[1:]
assert args[:2] == ['weixin', 'download']
assert args[args.index('--download-images')+1] == 'false'
assert args[args.index('--verification-timeout')+1] == '0'
assert args[args.index('--keep-tab')+1] == 'false'
article = Path(args[args.index('--output')+1]) / '嵌套目录' / '文章.md'
article.parent.mkdir()
shutil.copyfile(os.environ['FIXTURE'], article)
print(json.dumps({'ok': True, 'data': [{'status': os.environ['STATUS']}]}))
""",
            encoding="utf-8",
        )
        fake.chmod(0o700)
        return dict(
            os.environ,
            PATH=str(self.work) + os.pathsep + os.environ["PATH"],
            FIXTURE=str(fixture),
            STATUS=status,
        )

    def test_desktop_preserves_structure_metadata_and_omits_controls(self):
        status, result = self.desktop()
        self.assertEqual(status, 0, result)
        path = Path(result["path"])
        self.assertEqual(result["status"], "created")
        self.assertIn(f"{DATE[:10]}-{ACCOUNT}-", path.name)
        content = path.read_text()
        for s in (BODY, URL, TITLE, ACCOUNT, DATE, "可见署名"):
            self.assertIn(s, content)
        self.assertNotIn("写留言", content)
        self.assertNotIn("文章导航", content)

    def test_concurrent_retries_and_similar_titles(self):
        with ThreadPoolExecutor(max_workers=4) as workers:
            results = list(workers.map(lambda _: self.desktop(), range(8)))
        self.assertEqual([item["status"] for _, item in results].count("created"), 1)
        self.assertEqual([item["status"] for _, item in results].count("reused"), 7)
        path = results[0][1]["path"]
        _, same = self.desktop(url=URL + "?scene=1#wechat_redirect")
        self.assertEqual(same["path"], path)
        _, other = self.desktop(url=URL + "2")
        self.assertNotEqual(other["path"], path)
        self.assertEqual(len(list(self.out.iterdir())), 2)

    def test_edited_export_is_preserved(self):
        _, result = self.desktop()
        path = Path(result["path"])
        edited = path.read_text() + "\n编辑\n"
        path.write_text(edited)
        status, _ = self.desktop()
        self.assertEqual(status, 1)
        self.assertEqual(path.read_text(), edited)

    def test_absent_or_ambiguous_endpoints_do_not_write(self):
        for text in (
            "正文开头\n第一段",
            "最后一段。\n正文开头",
            "正文开头\n复制按钮\n正文开头\n最后一段。",
        ):
            with self.subTest(body=text):
                self.text.write_text(text)
                self.assertEqual(self.desktop()[0], 1)
                self.assertFalse(self.out.exists())

    def test_adapter_retains_markdown_and_matches_independent_endpoints(self):
        env = self.adapter()
        code, result = self.cli(self.headers + self.edges, env=env)
        self.assertEqual(code, 0, result)
        self.assertIn(BODY, Path(result["path"]).read_text())

    def test_unverified_output_requests_boundaries(self):
        code, result = self.cli([], env=self.adapter())
        self.assertEqual(code, 3, result)
        self.assertEqual(result["status"], "needs_verification")
        self.assertEqual(result["last"], "最后一段。")
        self.assertFalse(self.out.exists())

    def test_browser_verification_stops_without_desktop_fallback(self):
        status = "failed — WeChat verification did not clear within 0s; open the page in Chrome, complete verification, then retry"
        code, result = self.cli(self.edges, env=self.adapter(status=status))
        self.assertEqual(code, 1)
        self.assertEqual(result["detail"], "微信文章需要验证，已停止本次读取。")
        self.assertEqual((result["reason"], result["url"]), ("verification_required", URL))
        self.assertFalse(self.out.exists())

    def test_access_notices_take_precedence_over_missing_metadata(self):
        for label, reason in (
            ("完成验证后即可继续访问", "verification_required"),
            ("剩余内容需付费后阅读", "paid_preview"),
            ("本文为付费内容", "paid_preview"),
            ("该内容已被发布者删除", "deleted"),
            ("[内容截断]", "incomplete"),
            ("此内容因违规无法查看", "unavailable"),
        ):
            with self.subTest(reason=reason):
                self.text.write_text(label, encoding="utf-8")
                code, result = self.cli(["--text-file", str(self.text)])
                self.assertEqual(code, 1)
                self.assertEqual((result["status"], result["reason"], result["url"]), ("failed", reason, URL))
                self.assertFalse(self.out.exists())

    def test_accessible_paid_article_and_ordinary_mentions_can_be_saved_without_export_tools(self):
        self.text.write_text("本文为付费内容\n正文开头\n作者讨论安全验证、文章删除和付费。\n> 付费后阅读全文\n最后一段。")
        code, result = self.cli(["--text-file", str(self.text), *self.headers, *self.edges],
                                env=dict(os.environ, PATH=str(self.work)))
        self.assertEqual(code, 0, result)
        self.assertIn("作者讨论安全验证", Path(result["path"]).read_text())

    def test_missing_export_tools_are_actionable_only_for_html_and_web(self):
        env = dict(os.environ, PATH=str(self.work))
        for tool in ("opencli", "node"):
            with self.subTest(tool=tool):
                for source in ([], ["--html-file", str(self.text)]):
                    code, result = self.cli(source, env=env)
                    self.assertEqual(code, 1)
                    self.assertEqual(result["reason"], "missing_dependency")
                    self.assertIn("command -v " + tool, result["detail"])
                    self.assertFalse(self.out.exists())
                if tool == "opencli":
                    (self.work / "opencli").symlink_to(sys.executable)

    def test_browser_connection_failure_has_recovery_guidance(self):
        fake = self.work / "opencli"
        fake.write_text("#!/bin/sh\necho '{\"ok\":false,\"error\":{\"code\":\"BROWSER_CONNECT\"}}'\nexit 1\n")
        fake.chmod(0o700)
        (self.work / "node").symlink_to(sys.executable)
        code, result = self.cli([], env=dict(os.environ, PATH=str(self.work)))
        self.assertEqual(code, 1)
        self.assertEqual(result["reason"], "browser_unavailable")
        self.assertIn("浏览器", result["detail"])
        self.assertFalse(self.out.exists())

    def test_partial_gated_failed_and_wrong_source_never_publish(self):
        for body, status, url in (
            (BODY[:-6], "success", URL),
            ("环境异常\n去验证", "success", URL),
            (BODY, "failed", URL),
            (BODY, "success", URL + "2"),
        ):
            with self.subTest(body=body, status=status, url=url):
                code, result = self.cli(self.edges, env=self.adapter(body, url, status))
                self.assertEqual(code, 1, result)
                self.assertFalse(self.out.exists())

    @unittest.skipUnless(shutil.which("opencli") and shutil.which("node"), "HTML conversion uses OpenCLI")
    def test_scoped_html_respects_visible_gate_outside_article(self):
        html = self.work / "preview.html"
        body = '<div id="js_content"><p>正文开头</p><p>最后一段。</p></div>'
        for gate in ('<button>支付后阅读全文</button>', '<p>剩余内容需付费后阅读</p>'):
            with self.subTest(gate=gate):
                html.write_text(f'<div id="js_article"><h1 id="activity-name">{TITLE}</h1>{body}{gate}</div>')
                code, result = self.cli(["--html-file", str(html), *self.headers, *self.edges])
                self.assertEqual(code, 1)
                self.assertEqual((result["reason"], result["url"]), ("paid_preview", URL))
                self.assertFalse(self.out.exists())
        html.write_text(body + '<div style="display:none"><button>支付后阅读全文</button></div>'
                        '<div><blockquote><a>支付后阅读全文</a></blockquote></div>'
                        '<aside><p>剩余内容需付费后阅读</p></aside>')
        code, result = self.cli(["--html-file", str(html), *self.headers, *self.edges])
        self.assertEqual(code, 0, result)

    @unittest.skipUnless(shutil.which("opencli") and shutil.which("node"), "HTML conversion uses OpenCLI")
    def test_html_keeps_images_links_lists_and_removes_page_controls(self):
        html = self.work / "clipboard.html"
        html.write_text(
            f"""<h1 id="activity-name">{TITLE}</h1><a id="js_name">{ACCOUNT}</a>
            <div id="js_content"><img data-src="https://example.org/cover.png">
            <h2>正文开头</h2><p>段落与<a href="https://example.org/item">链接</a>。</p>
            <script>injected()</script><a href="javascript:injected()">安全文字</a>
            <ul><li>列表项</li></ul><blockquote>引用</blockquote>
            <p aria-hidden="true">隐藏控件</p><p><b>最后一段。</b><img alt="图标" data-src="//example.org/end.gif"></p>
            </div><p>留言和写评论</p>""",
            encoding="utf-8",
        )
        args = ["--html-file", str(html), *self.headers, *self.edges]
        code, result = self.cli(args)
        self.assertEqual(code, 0, result)
        content = Path(result["path"]).read_text()
        for retained in (
            "## 正文开头",
            "[链接](https://example.org/item)",
            "-   列表项",
            "> 引用",
            "https://example.org/cover.png",
            "![图标](https://example.org/end.gif)",
        ):
            self.assertIn(retained, content)
        for omitted in ("injected", "隐藏控件", "留言和写评论"):
            self.assertNotIn(omitted, content)
        code, _ = self.cli(args + ["--title", "不符的标题"])
        self.assertEqual(code, 1)
        code, _ = self.cli(args + ["--end", "列表项"])
        self.assertEqual(code, 1)

    def test_written_markdown_cannot_inject_metadata(self):
        code, _ = self.desktop("--title", "两行\n> 署名: 伪造")
        self.assertEqual(code, 1)
        self.assertFalse(self.out.exists())

    def test_host_and_long_share_link_identity(self):
        for url in [
            "https://mp.weixin.qq.com.evil.test/s/id",
            "https://x@mp.weixin.qq.com/s/id",
            "https://mp.weixin.qq.com/mp/verify",
        ]:
            self.assertEqual(self.desktop(url=url)[0], 1)
        url = "https://mp.weixin.qq.com/s?__biz=abc&mid=123&idx=2&sn=abc"
        code, result = self.desktop(url=url)
        self.assertEqual(code, 0, result)
        code, duplicate = self.desktop(url=url + "&scene=2")
        self.assertEqual(duplicate["path"], result["path"])


if __name__ == "__main__":
    unittest.main()
