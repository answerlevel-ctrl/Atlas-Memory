#!/usr/bin/env python3
"""Free-tier YouTube research collector.

Collects public metadata/captions, samples low-resolution visual frames where
available, runs local OCR, and writes an auditable Markdown report.
It does NOT claim that a model visually understood the frames.
"""
from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research" / "youtube"
RAW = OUT / "raw"
FRAMES = OUT / "frames"
for p in (OUT, RAW, FRAMES):
    p.mkdir(parents=True, exist_ok=True)

TOPICS = [
    "AI data center electricity grid power demand",
    "semiconductor manufacturing physics EUV HBM",
    "new scientific discoveries materials energy biology",
    "artificial intelligence scientific research critical analysis",
    "great fiction writing scene construction causality literature",
]
MAX_PER_TOPIC = 2
MAX_VIDEO_SECONDS = 900


def run(args: list[str], timeout: int = 180) -> subprocess.CompletedProcess:
    return subprocess.run(args, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=timeout)


def safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value)[:90]


def ytdlp_json(url: str) -> dict | None:
    p = run(["yt-dlp", "--dump-single-json", "--skip-download",
             "--no-warnings", url], timeout=120)
    if p.returncode:
        return None
    try:
        return json.loads(p.stdout)
    except json.JSONDecodeError:
        return None


def main() -> None:
    now = datetime.now(timezone.utc)
    day = now.strftime("%Y-%m-%d")
    entries: dict[str, dict] = {}

    for topic in TOPICS:
        search = run(["yt-dlp", "--flat-playlist", "--dump-single-json",
                      "--playlist-end", str(MAX_PER_TOPIC),
                      "ytsearch" + str(MAX_PER_TOPIC) + ":" + topic], timeout=180)
        if search.returncode:
            continue
        try:
            payload = json.loads(search.stdout)
        except json.JSONDecodeError:
            continue
        for item in payload.get("entries") or []:
            vid = item.get("id")
            if not vid:
                continue
            entries.setdefault(vid, {"topic": topic, "url": "https://www.youtube.com/watch?v=" + vid})

    records = []
    for vid, found in list(entries.items())[:8]:
        url = found["url"]
        info = ytdlp_json(url)
        if not info:
            records.append({"id": vid, "url": url, "status": "metadata_failed"})
            continue
        title = info.get("title") or vid
        stem = safe_name(vid + "_" + title)
        duration = info.get("duration")
        record = {
            "id": vid, "url": url, "title": title,
            "channel": info.get("channel") or info.get("uploader"),
            "duration_seconds": duration,
            "published": info.get("upload_date"),
            "views": info.get("view_count"),
            "topic": found["topic"],
            "description": (info.get("description") or "")[:1800],
            "status": "metadata_only",
        }

        # Fetch caption tracks only; do not bypass login, age, region, or other restrictions.
        subdir = RAW / stem
        subdir.mkdir(parents=True, exist_ok=True)
        sub = run([
            "yt-dlp", "--skip-download", "--write-subs", "--write-auto-subs",
            "--sub-langs", "ko,en", "--sub-format", "vtt",
            "--no-warnings", "-o", str(subdir / "%(id)s.%(ext)s"), url
        ], timeout=180)
        caption_files = list(subdir.glob("*.vtt"))
        if caption_files:
            caption = caption_files[0]
            text = caption.read_text(encoding="utf-8", errors="replace")
            text = re.sub(r"^WEBVTT.*?(?=\n\n)", "", text, flags=re.S)
            text = re.sub(r"\d{2}:\d{2}:\d{2}\.\d{3} --> .*", "", text)
            text = re.sub(r"<[^>]+>", "", text)
            text = re.sub(r"\{\\an\d+\}", "", text)
            text = re.sub(r"\n{2,}", "\n", text)
            (subdir / "transcript.txt").write_text(text, encoding="utf-8")
            record["caption_file"] = str((subdir / "transcript.txt").relative_to(ROOT))
            record["caption_chars"] = len(text)
            record["status"] = "caption_collected"
        else:
            record["caption_note"] = "No public ko/en caption track retrieved."

        # Sample a short low-resolution excerpt for visual evidence.
        # This is only a frame collection step; no vision model is invoked here.
        if isinstance(duration, (int, float)) and 20 <= duration <= MAX_VIDEO_SECONDS:
            video = subdir / "sample.mp4"
            dl = run([
                "yt-dlp", "-f", "worst[height<=360]/worst",
                "--download-sections", "*0-" + str(min(90, int(duration))),
                "--force-keyframes-at-cuts", "--no-part",
                "-o", str(video), url
            ], timeout=240)
            if dl.returncode == 0 and video.exists():
                frame_dir = FRAMES / stem
                frame_dir.mkdir(parents=True, exist_ok=True)
                ff = run([
                    "ffmpeg", "-y", "-i", str(video), "-vf",
                    "fps=1/15,scale=640:-1", "-frames:v", "6",
                    str(frame_dir / "frame-%02d.jpg")
                ], timeout=120)
                shots = sorted(frame_dir.glob("*.jpg"))
                if shots:
                    record["keyframes"] = [str(x.relative_to(ROOT)) for x in shots]
                    ocr_text = []
                    for shot in shots:
                        o = run(["tesseract", str(shot), "stdout"], timeout=30)
                        if o.stdout.strip():
                            ocr_text.append(o.stdout.strip())
                    if ocr_text:
                        record["frame_ocr"] = "\n---\n".join(ocr_text)[:4000]
                    record["status"] += "_frames_sampled"
                video.unlink(missing_ok=True)
        records.append(record)

    (OUT / "latest.json").write_text(
        json.dumps({"generated_utc": now.isoformat(), "records": records},
                   ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lines = [
        "# YouTube Research Log — " + day, "",
        "> 자동 수집 로그. 자막 수집은 영상 시청이나 화면 이해와 동일하지 않다.",
        "> 프레임/OCR은 시각 자료 후보를 모으는 단계이며, 의미 해석은 별도 검토가 필요하다.", "",
        "## 수집 통계", "",
        f"- 검색 주제: {len(TOPICS)}",
        f"- 고유 영상 후보: {len(entries)}",
        f"- 상세 메타데이터 처리: {len(records)}",
        f"- 자막 수집: {sum(bool(r.get('caption_file')) for r in records)}",
        f"- 프레임 샘플링: {sum(bool(r.get('keyframes')) for r in records)}", "",
        "## 영상별 기록", ""
    ]
    for r in records:
        lines += [
            "### " + (r.get("title") or r["id"]), "",
            f"- 채널: {r.get('channel', '미확인')}",
            f"- 주제: {r.get('topic', '미분류')}",
            f"- URL: {r['url']}",
            f"- 게시일: {r.get('published', '미확인')}",
            f"- 길이(초): {r.get('duration_seconds', '미확인')}",
            f"- 조회수: {r.get('views', '미확인')}",
            f"- 처리 상태: {r.get('status')}",
            f"- 자막 파일: {r.get('caption_file', '없음')}",
            f"- 프레임: {len(r.get('keyframes', []))}장",
            f"- OCR: {'있음' if r.get('frame_ocr') else '없음'}",
            ""
        ]
        if r.get("frame_ocr"):
            lines += ["**화면 OCR 추출:**", "", r["frame_ocr"][:1800], ""]
        if r.get("caption_file"):
            lines += [f"**자막 원문:** `{r['caption_file']}`", ""]
        lines += ["---", ""]
    lines += [
        "## 다음 단계 / 정직성 체크", "",
        "- 이 실행은 유튜브 검색 결과·공개 메타데이터·공개 자막·일부 저해상도 프레임을 수집한다.",
        "- 자막/프레임 확보 여부를 실제 영상 전체 시청으로 표현하지 않는다.",
        "- OCR은 도표의 의미나 실험의 타당성을 검증하지 않는다.",
        "- AI 비전 모델을 호출하지 않았으므로 화면에 대한 지능적 해석은 완료되지 않았다.",
        "- 주장 검증, 논문 대조, 산업 분석 및 새로운 가설은 보고서 작성 단계에서 별도 수행한다.",
        ""
    ]
    (OUT / (day + ".md")).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
