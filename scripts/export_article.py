#!/usr/bin/env python3
"""Export a verified WeChat Official Account article as a standalone Markdown file."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


class ExportFailure(ValueError):
    def __init__(self, reason, url, detail):
        super().__init__(detail)
        self.result = {"status": "failed", "reason": reason, "url": url, "detail": detail}


ACCESS_NOTICES = {
    "verification_required": ("环境异常", "完成验证后即可继续访问"),
    "paid_preview": ("支付后阅读全文", "付费后阅读全文", "剩余内容需付费后阅读"),
    "deleted": ("该内容已被发布者删除",),
    "unavailable": ("此内容因违规无法查看", "此内容暂时无法查看"),
    "incomplete": ("内容加载失败", "点击展开全文", "展开阅读全文", "[内容截断]"),
}
ACCESS_DETAILS = {
    "verification_required": "微信文章需要验证，已停止本次读取。",
    "paid_preview": "当前只能阅读付费预览，未生成全文文件。请通过原文链接查看可读范围。",
    "deleted": "原文显示内容已被发布者删除，未生成全文文件。",
    "unavailable": "微信提示原文当前不可查看，未生成全文文件。",
    "incomplete": "正文未加载完整或已被截断，未生成全文文件。",
}
PAID_LABEL = "本文为付费内容"


def export_tool(name, url):
    path = shutil.which(name)
    if not path:
        raise ExportFailure(
            "missing_dependency", url,
            f"执行导出的环境缺少 {name}。请自行配置后在同一终端用 command -v {name} 确认，再重试；"
            "已核对的纯文本仍可导出。",
        )
    return path


def article_key(url):
    if not url or re.search(r"[\s<>\\\x00-\x1f]", url):
        raise ValueError("原文链接含无效字符")
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or parts.netloc.lower() != "mp.weixin.qq.com":
        raise ValueError("需要 mp.weixin.qq.com 官方文章链接")
    if re.fullmatch(r"/s/[\w-]+", parts.path, flags=re.ASCII):
        return parts.path
    params = parse_qs(parts.query)
    if parts.path in {"/s", "/s/"}:
        keys = ("__biz", "mid", "idx")
        if all(len(params.get(k, [])) == 1 for k in keys):
            return json.dumps([params[k][0] for k in keys], ensure_ascii=False)
    raise ValueError("未识别的微信文章地址，需要 /s/短链或含 __biz、mid、idx 的 /s 链接")


@dataclass
class Article:
    title: str
    account: str
    date: str
    author: str
    url: str
    body: str

    def render(self):
        lines = [f"# {self.title}", "", f"> 公众号: {self.account}"]
        if self.author:
            lines.append(f"> 署名: {self.author}")
        lines += [f"> 发布时间: {self.date}", f"> 原文链接: {self.url}", "", "---", "", self.body]
        return "\n".join(lines) + "\n"


def published(value):
    value = re.sub(
        r"(\d{4})年(\d{1,2})月(\d{1,2})日",
        lambda m: f"{m[1]}-{int(m[2]):02}-{int(m[3]):02}",
        value.strip(),
    )
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:[ T]\d\d:\d\d(?::\d\d)?(?:Z|[+-]\d\d:\d\d)?)?", value):
        raise ValueError("需要从原文核对的发布日期，可含具体时间")
    datetime.fromisoformat(value.replace("Z", "+00:00"))
    return value.replace("T", " ")


def read_download(text):
    # OpenCLI writes a heading and blockquote metadata above a horizontal rule.
    pieces = re.split(r"(?m)^---[ \t]*$", text, maxsplit=1)
    if len(pieces) != 2 or not pieces[0].startswith("# "):
        raise ValueError("OpenCLI Markdown 缺少文章标题或正文分隔符")
    header, body = pieces
    lines = header.splitlines()
    fields = dict(re.findall(r"(?m)^>\s*(公众号|作者|署名|发布时间|原文链接)\s*[:：]\s*([^\n]+)", header))
    return Article(
        lines[0][2:].strip(),
        fields.get("公众号", "").strip(),
        fields.get("发布时间", "").strip(),
        fields.get("署名", fields.get("作者", "")).strip(),
        fields.get("原文链接", "").strip(),
        body.strip("\n"),
    )


def download(url, executable):
    with tempfile.TemporaryDirectory(prefix="wechat-article-") as stage:
        cmd = [
            executable,
            "weixin",
            "download",
            "--url",
            url,
            "--output",
            stage,
            "--download-images",
            "false",
            "--verification-timeout",
            "0",
            "--window",
            "background",
            "--site-session",
            "ephemeral",
            "--keep-tab",
            "false",
            "-f",
            "json",
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=False)
        files = list(Path(stage).rglob("*.md"))
        try:
            payload = json.loads(result.stdout)
        except json.JSONDecodeError:
            payload = None
        rows = payload.get("data") if isinstance(payload, dict) else payload
        status = None
        if isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict):
            status = rows[0].get("status")
        if isinstance(status, str) and "wechat verification" in status.lower():
            raise ExportFailure("verification_required", url, ACCESS_DETAILS["verification_required"])
        if status in ("failed — no content", "failed — no title"):
            raise ExportFailure("incomplete", url, "网页未返回可核对的文章。请在仍已确认的微信原文窗口查看"
                                "实际提示及可读范围。")
        if result.returncode or status != "success" or len(files) != 1:
            detail = (result.stderr.strip() or result.stdout.strip())[-1200:]
            error = payload.get("error") if isinstance(payload, dict) else None
            if ((isinstance(error, dict) and error.get("code") == "BROWSER_CONNECT")
                    or "BROWSER_CONNECT" in result.stderr or "browser bridge extension not connected" in detail.lower()):
                raise ExportFailure(
                    "browser_unavailable", url,
                    "OpenCLI 无法连接浏览器。请打开已授权的浏览器；使用 Browser Bridge 时确认扩展已启用，"
                    "再重试。也可从已核对的微信文章窗口读取正文。",
                )
            raise ValueError("OpenCLI 未导出单篇文章，可从已登录客户端核对正文。 " + detail)
        path = files[0]
        if path.is_symlink() or not path.resolve().is_relative_to(Path(stage).resolve()):
            raise ValueError("OpenCLI 导出文件不在临时目录中")
        return read_download(path.read_text(encoding="utf-8-sig"))


def clipboard_html(path, url, executable):
    converter = Path(__file__).with_name("clipboard_markdown.cjs")
    labels = [label for group in ACCESS_NOTICES.values() for label in group] + [PAID_LABEL]
    with path.open("rb") as html:
        result = subprocess.run(
            ["node", str(converter), executable, url, json.dumps(labels, ensure_ascii=False)],
            stdin=html,
            text=True,
            capture_output=True,
            timeout=60,
            check=False,
        )
    if result.returncode:
        raise ValueError("HTML 转换失败。 " + result.stderr[-1200:].strip())
    data = json.loads(result.stdout)
    article = Article(data["title"], data["account"], data["date"], data["author"], url, data["body"])
    return article, data["scoped"], data["notices"]


def visible(line):
    """Ignore common inline Markdown only when comparing visible boundary text."""
    line = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", line)
    line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
    line = re.sub(r"^(?:\s*(?:#{1,6}|>|[-+*]|\d+[.)])\s+)+", "", line)
    return line.replace("**", "").replace("__", "").replace("\x60", "").strip()


def check_access(article, url, notices):
    labels = set(notices)
    labels.add(article.title.strip())
    # Compare complete UI labels; mentioning payment in prose or quoting a notice is allowed.
    for line in article.body.splitlines():
        if not line.lstrip().startswith((">", "`")):
            labels.add(visible(line).replace(r"\[", "[").replace(r"\]", "]"))
    for reason, markers in ACCESS_NOTICES.items():
        if not labels.isdisjoint(markers):
            raise ExportFailure(reason, url, ACCESS_DETAILS[reason])
    if PAID_LABEL in labels and (not article.body.strip() or visible(article.body) == PAID_LABEL):
        raise ExportFailure("paid_preview", url, ACCESS_DETAILS["paid_preview"])
    if not article.body.strip():
        raise ExportFailure("incomplete", url, "未取得可核对的正文，未生成全文文件。")


def verified_body(body, start, end, desktop, url):
    lines = body.splitlines()
    starts = [
        i
        for i, line in enumerate(lines)
        if visible(line).startswith(start) or line.strip().startswith(start)
    ]
    ends = [
        i for i, line in enumerate(lines) if visible(line).endswith(end) or line.strip().endswith(end)
    ]
    if not starts or not ends:
        raise ExportFailure("incomplete", url, "正文缺少独立核对的首尾，无法确认完整性，未生成全文文件。")
    if desktop:
        if len(starts) != 1 or len(ends) != 1 or starts[0] > ends[0]:
            raise ValueError("正文首尾缺失、重复或顺序不符，请核对文章并选择唯一边界")
        return "\n".join(lines[starts[0] : ends[0] + 1])
    content = [i for i, line in enumerate(lines) if visible(line) and line.strip() not in {"---", "***"}]
    if (
        starts[0] > ends[-1]
        or (content and (starts[0] > content[0] or ends[-1] < content[-1]))
    ):
        raise ValueError("提取到的正文首尾与独立核对的原文不符")
    return body


def publish(article, output):
    output.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(article_key(article.url).encode()).hexdigest()[:16]
    name = f"{article.date[:10]}-{article.account}-{article.title}"
    name = re.sub(r'[\x00-\x1f<>:"/\\|?*]', "_", name).encode()[:210].decode(errors="ignore").rstrip(" .")
    path = output / f"{name}--{digest}.md"
    data = article.render().encode()
    fd = os.open(output, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        for previous in output.glob(f"*--{digest}.md"):
            if previous.is_symlink() or not previous.is_file():
                raise ValueError(f"同标识路径不是常规文件，请核对 {previous}")
            old = read_download(previous.read_text(encoding="utf-8"))
            if article_key(old.url) != article_key(article.url):
                raise ValueError(f"不同链接的文件标识冲突，请核对 {previous}")
            old.url = article.url
            if old != article:
                raise ValueError(f"同一来源已存在，内容或元数据有变，请核对 {previous}")
            return previous, "reused"
        with tempfile.NamedTemporaryFile(dir=output, prefix=".article-", delete=False) as tmp:
            pending = Path(tmp.name)
            try:
                tmp.write(data)
                tmp.flush()
                os.fsync(tmp.fileno())
                if pending.read_bytes() != data:
                    raise ValueError("临时文件读回核对失败")
                os.link(pending, path)
                os.fsync(fd)
            finally:
                pending.unlink(missing_ok=True)
        if path.read_bytes() != data:
            raise ValueError(f"导出文件读回核对失败，请检查 {path}")
        return path, "created"
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--output-dir", type=Path, default=Path.cwd())
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--text-file", type=Path, help="桌面逐段核对的 UTF-8 正文或 Markdown")
    source.add_argument("--html-file", type=Path, help="微信客户端复制的 text/html，保留图片链接与结构")
    parser.add_argument("--title", default="", help="详情页标题")
    parser.add_argument("--account", default="", help="详情页公众号")
    parser.add_argument("--author", default="", help="可见署名，和公众号分别记录")
    parser.add_argument("--date", default="", help="详情页发布时间，如 2026-11-30 08:30")
    parser.add_argument("--start", default="", help="从原文独立核对的首行开头")
    parser.add_argument("--end", default="", help="从原文独立核对的末行结尾")
    args = parser.parse_args()
    key = article_key(args.url)
    clip_outside = bool(args.text_file)
    notices = ()
    if args.text_file:
        article = Article(
            args.title,
            args.account,
            args.date,
            args.author,
            args.url,
            args.text_file.read_text(encoding="utf-8-sig").strip("\n"),
        )
    else:
        executable = export_tool("opencli", args.url)
        export_tool("node", args.url)
        if args.html_file:
            article, scoped, notices = clipboard_html(args.html_file, args.url, executable)
            clip_outside = not scoped
        else:
            article = download(args.url, executable)
        if article_key(article.url) != key:
            raise ValueError("OpenCLI 导出链接与所请求的文章不符")
    check_access(article, args.url, notices)
    if not args.text_file:
        for field in ("title", "account", "author"):
            expected = getattr(args, field)
            found = getattr(article, field)
            if expected and found and expected.strip() != found:
                raise ValueError(f"提取到的 {field} 与详情页不符")
            setattr(article, field, found or expected)
        if args.date and article.date:
            expected = published(args.date)
            found = published(article.date)
            shorter, longer = sorted((found, expected), key=len)
            if found != expected and not (len(shorter) in {10, 16} and longer.startswith(shorter)):
                raise ValueError("提取到的发布时间与详情页不符")
            article.date = longer
        article.date = article.date or args.date
        article.url = args.url

    article.date = published(article.date)
    article.title = article.title.strip()
    article.account = article.account.strip()
    article.author = article.author.strip()
    if not article.title or not article.account:
        raise ValueError("缺少核对过的标题或公众号")
    if any(
        len(value.splitlines()) != 1
        for value in (article.title, article.account, article.date, article.author or "-")
    ):
        raise ValueError("标题、公众号、署名和日期必须为单行文本")
    info = {"title": article.title, "account": article.account, "date": article.date, "url": article.url}
    if not args.start.strip() or not args.end.strip():
        body_lines = [visible(line) for line in article.body.splitlines() if visible(line)]
        print(
            json.dumps(
                dict(
                    info,
                    status="needs_verification",
                    first=body_lines[0][:120] if body_lines else "",
                    last=body_lines[-1][-120:] if body_lines else "",
                    detail="请从原文核对首尾后提供 --start 和 --end",
                ),
                ensure_ascii=False,
            )
        )
        return 3
    article.body = verified_body(article.body, args.start.strip(), args.end.strip(), clip_outside, args.url)
    path, status = publish(article, args.output_dir.resolve())
    print(json.dumps(dict(info, status=status, path=str(path)), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ExportFailure as exc:
        print(json.dumps(exc.result, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"status": "failed", "detail": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
