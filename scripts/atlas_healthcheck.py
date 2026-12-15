#!/usr/bin/env python3
"""Diagnose Atlas Memory without exporting or printing personal conversation content.

The report contains only operational metadata. Public repositories are blocked
from storing personal memory unless the owner changes repository visibility.
"""
from __future__ import annotations
import json, os, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO=os.environ["GITHUB_REPOSITORY"]
TOKEN=os.environ["GITHUB_TOKEN"]
ROOT=Path(__file__).resolve().parents[1]
MEM=ROOT/"memory"

def get_json(url: str):
    req=urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "Atlas-Memory-Healthcheck",
    })
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def main() -> int:
    now=datetime.now(timezone.utc).isoformat()
    repo=get_json(f"https://api.github.com/repos/{REPO}")
    issue=get_json(f"https://api.github.com/repos/{REPO}/issues/1")
    comments=0
    page=1
    while True:
        batch=get_json(f"https://api.github.com/repos/{REPO}/issues/1/comments?per_page=100&page={page}")
        comments += len(batch)
        if len(batch)<100: break
        page += 1

    records=MEM/"records.jsonl"
    valid_records=0
    invalid_records=0
    if records.exists():
        for line in records.read_text(encoding="utf-8").splitlines():
            if not line.strip(): continue
            try:
                item=json.loads(line)
                if not isinstance(item,dict) or not item.get("record_id") or not item.get("content"):
                    invalid_records += 1
                else:
                    valid_records += 1
            except json.JSONDecodeError:
                invalid_records += 1

    checks = {
        "github_token_available": bool(TOKEN),
        "repository_accessible": bool(repo.get("full_name")==REPO),
        "archive_issue_is_expected": issue.get("title")=="Conversation Archive",
        "repository_private": bool(repo.get("private")),
        "records_jsonl_valid": invalid_records==0,
        "knowledge_index_exists": (MEM/"KNOWLEDGE_INDEX.md").exists(),
    }
    blocked = not checks["repository_private"]
    failed = [name for name,ok in checks.items() if not ok]
    readiness = "BLOCKED_PRIVACY" if blocked else ("READY" if not failed else "NEEDS_REPAIR")
    report = [
        "# Atlas Memory — Operational Verification", "",
        f"- Checked at (UTC): {now}",
        f"- Repository: {REPO}",
        f"- Readiness: **{readiness}**",
        f"- Issue #1 title valid: {checks['archive_issue_is_expected']}",
        f"- Repository private: {checks['repository_private']}",
        f"- Explicit archive comments found: {comments}",
        f"- Valid structured records: {valid_records}",
        f"- Invalid structured records: {invalid_records}",
        f"- Knowledge index exists: {checks['knowledge_index_exists']}",
        "", "## Checks", "",
    ]
    report += [f"- {'PASS' if ok else 'FAIL'} — {name}" for name,ok in checks.items()]
    report += ["", "## Limits", "",
        "- This check does not access ChatGPT conversation history.",
        "- It does not call a paid AI API or require OPENAI_API_KEY.",
        "- It does not copy comment bodies or personal content into this report.",
        "- A public repository is not safe for personal-memory storage; make it private before enabling personal archive intake.",
        "- A successful Actions run is not proof that ChatGPT automatically sends messages to GitHub.",
        ""]
    MEM.mkdir(exist_ok=True)
    (MEM/"HEALTH.md").write_text("\n".join(report),encoding="utf-8")
    print(json.dumps({"readiness":readiness,"checks":checks,"comments":comments,
                      "valid_records":valid_records,"invalid_records":invalid_records},ensure_ascii=False))
    return 2 if failed else 0

if __name__=="__main__":
    raise SystemExit(main())
