# YouTube Research Archive

Daily GitHub Actions runs write:
- `YYYY-MM-DD.md`: auditable collection log.
- `latest.json`: structured metadata and evidence index.
- `raw/`: downloaded public caption files and normalized transcript text.
- `frames/`: sampled low-resolution keyframes when a short excerpt can be obtained.

## Evidence levels
1. Search result: discovered, not studied.
2. Metadata: title/channel/date/duration/view count.
3. Captions: transcript text retrieved; not equivalent to watching.
4. Frames/OCR: selected visual evidence and text OCR; not semantic visual understanding.
5. Human/AI review: only mark as completed after a reviewer actually inspects the transcript and frames and checks claims against primary sources.

## Limits
This free-only workflow uses GitHub Actions, yt-dlp, FFmpeg and Tesseract. It does not call a paid AI API, train model weights, or autonomously perform multimodal reasoning in GitHub Actions. GitHub Actions artifacts retain sampled frames for 14 days; daily Markdown/JSON logs are committed to this repository.
