"""Print a stable content version for a GitHub issue or comment from stdin."""

import hashlib
import json
import sys


def content_fields(kind, record):
    if not isinstance(record, dict) or "body" not in record:
        raise ValueError("expected a GitHub object with a body")

    body = record["body"]
    if kind == "issue" and body is None:
        body = ""
    if not isinstance(body, str):
        raise ValueError("expected a string body")

    if kind == "comment":
        return [kind, body]
    title = record.get("title")
    if not isinstance(title, str):
        raise ValueError("expected a string title")
    return [kind, title, body]


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("issue", "comment"):
        print("usage: review_version.py issue|comment < object.json", file=sys.stderr)
        return 2

    try:
        record = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        fields = content_fields(sys.argv[1], record)
    except (ValueError, RecursionError):
        print("invalid GitHub JSON or required fields", file=sys.stderr)
        return 1

    encoded = json.dumps(fields, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    print(hashlib.sha256(encoded).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
