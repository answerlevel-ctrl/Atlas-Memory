#!/usr/bin/env python3
"""Export the Conversation Archive issue into dated, versioned Markdown files.

This archives only comments explicitly written to the GitHub issue. It does not
and cannot read ChatGPT conversations on its own.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = os.environ["GITHUB_REPOSITORY"]
TOKEN = os.environ["GITHUB_TOKEN"]
ISSUE_NUMBER = int(os.environ.get("ARCHIVE_ISSUE_NUMBER", "1"))
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "memory" / "archive"
API = f"https://api.github.com/repos/{REPO}/issues/{ISSUE_NUMBER}"


def get_json(url: str):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {TOKEN}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "Atlas-Memory-Archive",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> None:
    issue = get_json(API)
    if issue.get("title") != "Conversation Archive":
        raise SystemExit(f"Unexpected issue title: {issue.get('title')!r}")

    comments = []
    page = 1
    while True:
        batch = get_json(f"{API}/comments?per_page=100&page={page}")
        if not batch:
            break
        comments.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    comments.sort(key=lambda item: (item.get("created_at", ""), item.get("id", 0)))
    grouped = defaultdict(list)
    for item in comments:
        created = datetime.fromisoformat(item["created_at"].replace("Z", "+00:00"))
        month = created.astimezone(timezone.utc).strftime("%Y-%m")
        grouped[month].append(item)

    OUT.mkdir(parents=True, exist_ok=True)
    for month, entries in grouped.items():
        lines = [
            f"# Conversation Archive — {month}",
            "",
            f"Source: {issue['html_url']}",
            f"Comments exported: {len(entries)}",
            "",
            "> Exported from GitHub issue comments. This is not a full ChatGPT chat export.",
            "",
        ]
        for item in entries:
            created = item["created_at"].replace("T", " ").replace("Z", " UTC")
            user = item.get("user", {}).get("login", "unknown")
            lines.extend([
                "---",
                "",
                f"## {created} — @{user} (comment {item['id']})",
                "",
                item.get("body") or "_Empty comment._",
                "",
            ])
        (OUT / f"{month}.md").write_text("\n".join(lines), encoding="utf-8")

    index_lines = [
        "# Conversation Archive Index",
        "",
        f"- Source issue: {issue['html_url']}",
        f"- Total comments: {len(comments)}",
        "- Export scope: comments explicitly saved to the issue; not all ChatGPT conversations.",
        "",
        "## System files",
        "",
        "- [Operating rules](OPERATING_RULES.md)",
        "- [Conversation memory guide](README.md)",
        "- [YouTube research workflow](../.github/workflows/youtube-research.yml)",
        "- [YouTube research collector](../scripts/youtube_research.py)",
        "",
        "## Monthly exports",
        "",
    ]
    for month in sorted(grouped):
        index_lines.append(f"- [{month}](archive/{month}.md) — {len(grouped[month])} records")
    if not grouped:
        index_lines.append("- No comments have been archived yet.")
    (ROOT / "memory" / "INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")

    print(f"Exported {len(comments)} comments across {len(grouped)} month(s).")


if __name__ == "__main__":
    main()
