#!/usr/bin/env python3
"""Convert a ChatGPT conversations.json export into readable Markdown files.

Usage:
  python scripts/import_chatgpt_export.py raw/conversations.json --out conversations/imported

The script does not upload data or call external services.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def slugify(value: str) -> str:
    value = re.sub(r"[^\w가-힣-]+", "-", value.strip().lower())
    value = re.sub(r"-+", "-", value).strip("-")
    return (value[:70] or "untitled")


def as_text(content: Any) -> str:
    if not isinstance(content, dict):
        return ""
    parts = content.get("parts")
    if isinstance(parts, list):
        out = []
        for part in parts:
            if isinstance(part, str):
                out.append(part)
            elif isinstance(part, dict):
                text = part.get("text")
                if isinstance(text, str):
                    out.append(text)
        return "\n".join(x for x in out if x.strip()).strip()
    text = content.get("text")
    return text.strip() if isinstance(text, str) else ""


def timestamp(value: Any) -> tuple[float, str]:
    try:
        number = float(value)
        dt = datetime.fromtimestamp(number, tz=timezone.utc)
        return number, dt.isoformat()
    except (TypeError, ValueError, OSError, OverflowError):
        return 0.0, "시간 정보 없음"


def extract_messages(conversation: dict[str, Any]) -> list[dict[str, str]]:
    mapping = conversation.get("mapping")
    messages = []
    if isinstance(mapping, dict):
        for node in mapping.values():
            if not isinstance(node, dict):
                continue
            message = node.get("message")
            if not isinstance(message, dict):
                continue
            author = message.get("author") or {}
            role = author.get("role", "unknown") if isinstance(author, dict) else "unknown"
            if role not in {"user", "assistant", "system", "developer"}:
                continue
            text = as_text(message.get("content"))
            if not text:
                continue
            ts, iso = timestamp(message.get("create_time"))
            messages.append({"ts": ts, "time": iso, "role": role, "text": text})
    else:
        # Defensive fallback for simplified exports.
        for message in conversation.get("messages", []):
            if not isinstance(message, dict):
                continue
            ts, iso = timestamp(message.get("create_time"))
            messages.append({
                "ts": ts,
                "time": iso,
                "role": str(message.get("role", "unknown")),
                "text": str(message.get("text", "")),
            })
    messages.sort(key=lambda item: item["ts"])
    return messages


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, default=Path("conversations/imported"))
    args = parser.parse_args()

    data = json.loads(args.source.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise SystemExit("Expected conversations.json to contain a JSON array.")

    args.out.mkdir(parents=True, exist_ok=True)
    written = 0
    for index, conv in enumerate(data, start=1):
        if not isinstance(conv, dict):
            continue
        title = str(conv.get("title") or f"대화-{index}")
        conv_id = str(conv.get("id") or f"unknown-{index}")
        created = timestamp(conv.get("create_time"))[1]
        messages = extract_messages(conv)
        if not messages:
            continue

        safe_id = re.sub(r"[^a-zA-Z0-9_-]", "", conv_id)[:24] or str(index)
        date = created[:10] if created[:10] != "시간 정보" else "undated"
        filename = f"{date}-{slugify(title)}-{safe_id}.md"
        path = args.out / filename

        lines = [
            f"# {title}",
            "",
            "- 기록 상태: RAW_EXPORT_CONVERTED",
            f"- 원본 대화 ID: `{conv_id}`",
            f"- 생성 시각(UTC): {created}",
            f"- 메시지 수: {len(messages)}",
            "",
            "> ChatGPT 내보내기 JSON에서 자동 변환한 사본이다. 원본 JSON을 대체하지 않는다.",
            "",
        ]
        for msg in messages:
            role = {"user": "사용자", "assistant": "ChatGPT", "system": "시스템", "developer": "개발자"}.get(msg["role"], msg["role"])
            lines.extend([f"## {role} · {msg['time']}", "", msg["text"], ""])
        path.write_text("\n".join(lines), encoding="utf-8")
        written += 1

    print(f"Converted {written} conversations into {args.out}")


if __name__ == "__main__":
    main()
