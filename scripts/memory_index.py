#!/usr/bin/env python3
"""Build a searchable, append-only memory index from explicitly tagged issue comments.

This does NOT read ChatGPT conversations. It only processes comments deliberately
submitted to the configured GitHub issue using the <MEMORY> ... </MEMORY> format.
"""
from __future__ import annotations
import hashlib, json, os, re, urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO=os.environ["GITHUB_REPOSITORY"]
TOKEN=os.environ["GITHUB_TOKEN"]
ISSUE=int(os.environ.get("ARCHIVE_ISSUE_NUMBER","1"))
ROOT=Path(__file__).resolve().parents[1]
MEM=ROOT/"memory"
RECORDS=MEM/"records.jsonl"
FIELDS=("date","type","project","confidence","verification","source","content")
VALID_TYPES={"decision","preference","project","research","correction","prediction","open_question"}

def api(url):
    req=urllib.request.Request(url,headers={"Authorization":f"Bearer {TOKEN}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"})
    with urllib.request.urlopen(req,timeout=30) as r: return json.loads(r.read().decode())

def parse(body, meta):
    out=[]
    for block in re.findall(r"<MEMORY>\s*(.*?)\s*</MEMORY>",body,re.S|re.I):
        values={}
        for line in block.splitlines():
            if ":" not in line: continue
            k,v=line.split(":",1); k=k.strip().lower()
            if k in FIELDS: values[k]=v.strip()
        if not values.get("content") or not values.get("type"): continue
        if values["type"] not in VALID_TYPES: continue
        values.setdefault("date",meta.get("created_at","")[:10])
        values.setdefault("project","general")
        values.setdefault("confidence","medium")
        values.setdefault("verification","unverified")
        values.setdefault("source",meta.get("html_url",""))
        values["source_comment_id"]=meta.get("id")
        values["source_author"]=meta.get("user",{}).get("login","unknown")
        canonical="|".join(str(values.get(k,"")) for k in ("type","project","content"))
        values["record_id"]=hashlib.sha256(canonical.encode()).hexdigest()[:16]
        out.append(values)
    return out

def main():
    MEM.mkdir(exist_ok=True)
    existing=[]
    if RECORDS.exists():
        for line in RECORDS.read_text(encoding="utf-8").splitlines():
            try: existing.append(json.loads(line))
            except json.JSONDecodeError: raise SystemExit("Invalid existing JSONL; refusing to overwrite.")
    known={x.get("record_id") for x in existing}
    comments=[]; page=1
    while True:
        batch=api(f"https://api.github.com/repos/{REPO}/issues/{ISSUE}/comments?per_page=100&page={page}")
        if not batch: break
        comments.extend(batch)
        if len(batch)<100: break
        page+=1
    added=[]
    for c in sorted(comments,key=lambda x:(x.get("created_at",""),x.get("id",0))):
        for r in parse(c.get("body",""),c):
            if r["record_id"] not in known:
                added.append(r); known.add(r["record_id"])
    if added:
        with RECORDS.open("a",encoding="utf-8") as f:
            for r in added: f.write(json.dumps(r,ensure_ascii=False,sort_keys=True)+"\n")
    all_records=existing+added
    all_records.sort(key=lambda x:(x.get("date",""),x.get("record_id","")))
    lines=["# Atlas Knowledge Index","","Generated from explicitly tagged <MEMORY> entries in GitHub Issue #1.","","This is a structured index, not an automatic transcript of ChatGPT conversations.",""]
    for r in all_records:
        lines += [f"## {r.get('date')} · {r.get('type')} · {r.get('project')}",
                  f"- ID: `{r.get('record_id')}`",
                  f"- Confidence: {r.get('confidence')} | Verification: {r.get('verification')}",
                  f"- Content: {r.get('content')}",
                  f"- Source: {r.get('source')}", ""]
    (MEM/"KNOWLEDGE_INDEX.md").write_text("\n".join(lines),encoding="utf-8")
    query=os.environ.get("RETRIEVAL_QUERY","").strip().lower()
    matches=[]
    if query:
        terms=[t for t in re.findall(r"[\w가-힣]+",query) if len(t)>1]
        for r in all_records:
            hay=" ".join(str(r.get(k,"")) for k in FIELDS).lower()
            score=sum(1 for t in terms if t in hay)
            if score: matches.append((score,r))
        matches.sort(key=lambda x:(-x[0],x[1].get("date","")))
    retrieval=["# Atlas Retrieval Result","",f"Query: {query or '(none; index build only)'}","",f"Records indexed: {len(all_records)}",f"New records: {len(added)}",""]
    for score,r in matches[:20]:
        retrieval += [f"## Score {score} · {r.get('date')} · {r.get('project')}",r.get("content",""),f"Source: {r.get('source')}",""]
    (MEM/"RETRIEVAL.md").write_text("\n".join(retrieval),encoding="utf-8")
    print(json.dumps({"comments_scanned":len(comments),"records_total":len(all_records),"records_added":len(added),"query":query,"matches":len(matches)},ensure_ascii=False))

if __name__=="__main__": main()
