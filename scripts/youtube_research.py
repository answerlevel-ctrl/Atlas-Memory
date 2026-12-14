#!/usr/bin/env python3
"""Auditable YouTube research collector: collection is not understanding."""
from __future__ import annotations
import json, re, subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT, RAW, FRAMES = ROOT/"research"/"youtube", ROOT/"research"/"youtube"/"raw", ROOT/"research"/"youtube"/"frames"
for d in (OUT, RAW, FRAMES): d.mkdir(parents=True, exist_ok=True)
TOPICS = [
 "AI data center electricity grid power demand",
 "semiconductor manufacturing physics EUV HBM",
 "new scientific discoveries materials energy biology",
 "artificial intelligence scientific research critical analysis",
 "great fiction writing scene construction causality literature",
]
PER_TOPIC, MAX_VIDEOS, MAX_VIDEO_SECONDS, DIAG_LIMIT = 3, 12, 900, 5000

def run(args: list[str], timeout: int = 180) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as exc:
        out, err = exc.stdout or "", exc.stderr or ""
        if isinstance(out, bytes): out = out.decode("utf-8", errors="replace")
        if isinstance(err, bytes): err = err.decode("utf-8", errors="replace")
        return subprocess.CompletedProcess(args, 124, out, (err + f"\nTIMEOUT after {timeout}s")[-DIAG_LIMIT:])

def tail(s: str) -> str: return (s or "")[-DIAG_LIMIT:]
def safe_name(s: str) -> str: return re.sub(r"[^A-Za-z0-9._-]+", "_", s)[:90]

def get_metadata(url: str) -> tuple[dict[str, Any] | None, str]:
    cmd = ["yt-dlp","--dump-single-json","--skip-download","--extractor-retries","2","--retries","2","--socket-timeout","20",url]
    error = ""
    for attempt in range(2):
        p = run(cmd, 150)
        if p.returncode == 0:
            try: return json.loads(p.stdout), ""
            except json.JSONDecodeError as e: error = "JSON decode: "+str(e)+"\n"+tail(p.stderr)
        else: error = tail(p.stderr) or f"yt-dlp exit code {p.returncode}"
    return None, error

def main() -> None:
    now = datetime.now(timezone.utc); day = now.strftime("%Y-%m-%d")
    entries: dict[str, dict[str,str]] = {}; errors: list[dict[str,str]] = []; raw_count = 0
    for topic in TOPICS:
        p = run(["yt-dlp","--flat-playlist","--dump-single-json","--playlist-end",str(PER_TOPIC),"ytsearch"+str(PER_TOPIC)+":"+topic],180)
        if p.returncode:
            errors.append({"stage":"search","topic":topic,"error":tail(p.stderr) or f"exit {p.returncode}"}); continue
        try: payload = json.loads(p.stdout)
        except json.JSONDecodeError as e:
            errors.append({"stage":"search_json","topic":topic,"error":str(e)}); continue
        for item in payload.get("entries") or []:
            vid = item.get("id")
            if vid:
                raw_count += 1
                entries.setdefault(vid,{"topic":topic,"url":item.get("url") or "https://www.youtube.com/watch?v="+vid})

    records: list[dict[str,Any]] = []
    for vid, found in list(entries.items())[:MAX_VIDEOS]:
        url = found["url"]; info, meta_error = get_metadata(url)
        if not info:
            records.append({"id":vid,"url":url,"topic":found["topic"],"status":"metadata_failed","error":meta_error})
            errors.append({"stage":"metadata","video_id":vid,"error":meta_error}); continue
        title = info.get("title") or vid; stem = safe_name(vid+"_"+title)
        duration = info.get("duration"); subdir = RAW/stem; subdir.mkdir(parents=True,exist_ok=True)
        rec: dict[str,Any] = {
          "id":vid,"url":url,"title":title,"channel":info.get("channel") or info.get("uploader"),
          "duration_seconds":duration,"published":info.get("upload_date"),"views":info.get("view_count"),
          "topic":found["topic"],"description":(info.get("description") or "")[:1800],
          "status":"metadata_collected",
          "stages":{"metadata":"success","captions":"not_attempted","frames":"not_attempted"}
        }
        sub = run(["yt-dlp","--skip-download","--write-subs","--write-auto-subs","--sub-langs","ko,en",
                   "--sub-format","vtt","--extractor-retries","2","--retries","2",
                   "-o",str(subdir/"%(id)s.%(ext)s"),url],180)
        vtts = sorted(subdir.glob("*.vtt"))
        if vtts:
            txt = vtts[0].read_text(encoding="utf-8",errors="replace")
            txt = re.sub(r"^WEBVTT.*?(?=\n\n)","",txt,flags=re.S)
            txt = re.sub(r"\d{2}:\d{2}:\d{2}\.\d{3} --> .*","",txt)
            txt = re.sub(r"<[^>]+>","",txt); txt = re.sub(r"\{\\an\d+\}","",txt)
            txt = re.sub(r"\n{2,}","\n",txt).strip()
            tp = subdir/"transcript.txt"; tp.write_text(txt,encoding="utf-8")
            rec["caption_file"] = str(tp.relative_to(ROOT)); rec["caption_chars"] = len(txt)
            rec["stages"]["captions"]="success"; rec["status"]="caption_collected"
        else:
            err = tail(sub.stderr) or "No public Korean/English captions returned."
            rec["caption_error"]=err; rec["stages"]["captions"]="unavailable_or_failed"
            errors.append({"stage":"captions","video_id":vid,"error":err})
        if isinstance(duration,(int,float)) and 20 <= duration <= MAX_VIDEO_SECONDS:
            video = subdir/"sample.mp4"
            dl = run(["yt-dlp","-f","worst[height<=360]/worst","--download-sections","*0-"+str(min(90,int(duration))),
                      "--force-keyframes-at-cuts","--no-part","-o",str(video),url],300)
            if dl.returncode == 0 and video.exists() and video.stat().st_size:
                fd = FRAMES/stem; fd.mkdir(parents=True,exist_ok=True)
                ff = run(["ffmpeg","-y","-i",str(video),"-vf","fps=1/15,scale=640:-1","-frames:v","6",str(fd/"frame-%02d.jpg")],120)
                shots = sorted(fd.glob("*.jpg"))
                if shots and ff.returncode == 0:
                    rec["keyframes"]=[str(x.relative_to(ROOT)) for x in shots]
                    rec["stages"]["frames"]="success"; rec["status"]+="_frames_sampled"
                    ocrs=[]
                    for shot in shots:
                        o=run(["tesseract",str(shot),"stdout"],30)
                        if o.returncode==0 and o.stdout.strip(): ocrs.append(o.stdout.strip())
                    if ocrs: rec["frame_ocr"]="\n---\n".join(ocrs)[:4000]
                else:
                    err=tail(ff.stderr) or "ffmpeg produced no frames."
                    rec["frame_error"]=err; rec["stages"]["frames"]="failed"
                    errors.append({"stage":"frame_extraction","video_id":vid,"error":err})
                video.unlink(missing_ok=True)
            else:
                err=tail(dl.stderr) or "Video sample download failed."
                rec["frame_error"]=err; rec["stages"]["frames"]="failed"
                errors.append({"stage":"frame_download","video_id":vid,"error":err})
        else: rec["stages"]["frames"]="skipped_duration_unknown_or_over_limit"
        records.append(rec)

    summary={
      "generated_utc":now.isoformat(),"search_topics":len(TOPICS),"raw_search_results":raw_count,
      "unique_candidates":len(entries),"processed":len(records),
      "metadata_success":sum(r.get("stages",{}).get("metadata")=="success" for r in records),
      "metadata_failed":sum(r.get("status")=="metadata_failed" for r in records),
      "captions_success":sum(r.get("stages",{}).get("captions")=="success" for r in records),
      "frames_success":sum(r.get("stages",{}).get("frames")=="success" for r in records),
      "error_count":len(errors),"records":records}
    (OUT/"latest.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT/(day+"-errors.json")).write_text(json.dumps(errors,ensure_ascii=False,indent=2),encoding="utf-8")
    lines=["# YouTube Research Log — "+day,"",
      "> 수집 성공과 학습 완료를 구분한다. 자막/프레임 확보는 영상 전체 시청이나 이해를 뜻하지 않는다.","",
      "## 실행 요약","",f"- 검색 주제: {len(TOPICS)}",f"- 검색 결과 항목: {raw_count}",
      f"- 고유 후보: {len(entries)}",f"- 처리 대상: {len(records)}",
      f"- 메타데이터 성공/실패: {summary['metadata_success']}/{summary['metadata_failed']}",
      f"- 자막 확보: {summary['captions_success']}",f"- 프레임 확보: {summary['frames_success']}",
      f"- 기록된 오류: {len(errors)}",f"- 오류 상세: {day}-errors.json","","## 영상별 기록",""]
    for r in records:
        lines += ["### "+(r.get("title") or r["id"]),"",
          f"- 채널: {r.get('channel','미확인')}",f"- 주제: {r.get('topic','미분류')}",
          f"- URL: {r['url']}",f"- 게시일/길이/조회수: {r.get('published','미확인')} / {r.get('duration_seconds','미확인')}초 / {r.get('views','미확인')}",
          f"- 상태: {r.get('status')}",f"- 단계: {json.dumps(r.get('stages',{}),ensure_ascii=False)}",
          f"- 자막: {r.get('caption_file','없음')}",f"- 프레임: {len(r.get('keyframes',[]))}장",""]
        for label,key in [("메타데이터 오류","error"),("자막 오류/미제공","caption_error"),("프레임 오류","frame_error")]:
            if r.get(key): lines += ["**"+label+"**","",r[key],""]
        if r.get("frame_ocr"): lines += ["**화면 OCR 추출**","",r["frame_ocr"][:1800],""]
        if r.get("caption_file"): lines += ["자막 파일: "+r["caption_file"],""]
        lines += ["---",""]
    lines += ["## 해석 한계","",
      "- 검색, 공개 메타데이터, 접근 가능한 자막, 일부 저해상도 프레임과 OCR을 수집한다.",
      "- 프레임/OCR은 영상의 의미 이해나 과학적 주장 검증이 아니다.",
      "- 비전 모델 분석, 논문 대조, 주장 검증, 산업 분석은 별도 단계가 필요하다.",
      "- 실패를 성공으로 계산하지 않으며 원인 로그를 보존한다.",""]
    (OUT/(day+".md")).write_text("\n".join(lines),encoding="utf-8")

if __name__=="__main__": main()
