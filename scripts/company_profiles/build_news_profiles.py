#!/usr/bin/env python3
"""Build company knowledge from public news RSS, not regulatory filings.

Google News RSS is used as a discovery/index layer. Store article metadata and
short publisher-provided snippets only; never copy full articles. One article
creates awareness evidence; two or more distinct publishers/articles are needed
before the profile can teach business understanding.
"""
from __future__ import annotations
import argparse, csv, html, json, re, time, urllib.parse, urllib.request, urllib.error, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
UNIVERSE=ROOT/"data/news_guests/korea_listed_equities.csv"
DEFAULT_OUT=ROOT/"data/company_profiles/news_profiles.jsonl"
STATUS=ROOT/"data/company_profiles/news_build_status.json"
FEED="https://news.google.com/rss/search"

def fetch_feed(company, timeout=20):
    query=f'"{company["name"]}" when:30d'
    url=FEED+"?"+urllib.parse.urlencode({"q":query,"hl":"ko","gl":"KR","ceid":"KR:ko"})
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 Atlas-Memory public news research"})
    raw=None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req,timeout=timeout) as response: raw=response.read()
            break
        except urllib.error.HTTPError as exc:
            if exc.code != 429 or attempt == 3: raise
            time.sleep((5,15,30)[attempt])
    if raw is None: return []
    root=ET.fromstring(raw)
    rows=[]
    for item in root.findall(".//item"):
        title=(item.findtext("title") or "").strip()
        link=(item.findtext("link") or "").strip()
        desc=html.unescape(re.sub(r"<[^>]+>"," ",item.findtext("description") or ""))
        desc=re.sub(r"\s+"," ",desc).strip()
        source_node=item.find("source")
        publisher=(source_node.text or "").strip() if source_node is not None else ""
        pubdate=(item.findtext("pubDate") or "").strip()
        if title and link:
            rows.append({"title":title[:500],"snippet":desc[:700],"url":link,
                         "publisher":publisher[:160],"published_at":pubdate})
    return rows

def load_existing(path):
    out={}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                p=json.loads(line); out[(p["market"],p["ticker"])]=p
    return out

def build(limit=50, market="", out=DEFAULT_OUT, pause=1.0):
    with UNIVERSE.open(encoding="utf-8-sig",newline="") as f: companies=list(csv.DictReader(f))
    companies=[c for c in companies if not market or c["market"]==market]
    existing=load_existing(out)
    pending=[c for c in companies if (c["market"],c["ticker"]) not in existing or
             not existing[(c["market"],c["ticker"])].get("understanding_eligible",False)]
    pending=pending[:limit]
    stats={"queried":0,"with_news":0,"awareness_only":0,"understanding_eligible":0,"errors":0}
    errors=[]
    for c in pending:
        key=(c["market"],c["ticker"])
        try:
            articles=fetch_feed(c)
            prior=existing.get(key,{})
            # Reject broad market stories and ticker-number collisions: the company name must appear in the article title or snippet.
            relevant=lambda a: c["name"].replace(" ","") in (a.get("title","")+a.get("snippet","")).replace(" ","")
            merged={a["url"]:a for a in prior.get("articles",[]) if relevant(a)}
            for a in articles:
                if relevant(a): merged[a["url"]]=a
            # Limit evidence to newest 12; distinct article URLs are retained.
            evidence=list(merged.values())[-12:]
            evidence.sort(key=lambda x:x.get("published_at",""),reverse=True)
            if evidence:
                publishers={x.get("publisher") for x in evidence if x.get("publisher")}
                p={"schema_version":"atlas_company_news_profile_v1","market":c["market"],
                   "ticker":c["ticker"],"company_name":c["name"],"sector":c.get("sector",""),
                   "evidence_type":"public_news_articles","verification_status":"news_evidenced",
                   "evidence_count":len(evidence),"distinct_publishers":len(publishers),
                   "understanding_eligible":len(evidence)>=2 and len(publishers)>=2,
                   "business_description":" | ".join(x["title"]+" — "+x["snippet"] for x in evidence[:6]),
                   "key_facts":[x["title"]+" — "+x["snippet"] for x in evidence[:6]],
                   "articles":evidence,"source_url":evidence[0]["url"],
                   "source_urls":[x["url"] for x in evidence],
                   "as_of":datetime.now(timezone.utc).isoformat(),
                   "limitations":["News-derived evidence, not an audited company description.",
                     "Headline/snippet may contain errors or ambiguity; claims require cross-checking.",
                     "A single article supports awareness only; understanding requires at least two distinct articles.",
                     "Publisher snippets are short excerpts; full article text is not stored."]}
                existing[key]=p
                stats["with_news"]+=1
                if len(evidence)>=2 and len(publishers)>=2: stats["understanding_eligible"]+=1
                else: stats["awareness_only"]+=1
            else:
                existing.pop(key,None)
            stats["queried"]+=1
        except Exception as exc:
            stats["errors"]+=1; errors.append({"ticker":c["ticker"],"name":c["name"],"error":f"{type(exc).__name__}: {exc}"[:300]})
        if pause: time.sleep(pause)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("w",encoding="utf-8") as f:
        for k in sorted(existing): f.write(json.dumps(existing[k],ensure_ascii=False)+"\n")
    result={"status":"completed_with_errors" if stats["errors"] else "completed",
            "source":"Google News RSS search results; publisher attribution retained",
            "universe_count":len(companies),"attempted_this_run":len(pending),
            "stats_this_run":stats,"total_profiles_saved":len(existing),
            "profiles_with_news":sum(1 for p in existing.values() if p.get("evidence_count",0)>=1),
            "profiles_understanding_eligible":sum(1 for p in existing.values() if p.get("understanding_eligible")),
            "remaining_without_two_independent_publishers":sum(1 for c in companies if (c["market"],c["ticker"]) not in existing or not existing[(c["market"],c["ticker"])].get("understanding_eligible")),
            "as_of":datetime.now(timezone.utc).isoformat(),"errors":errors[:30]}
    STATUS.parent.mkdir(parents=True,exist_ok=True); STATUS.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--limit",type=int,default=50); ap.add_argument("--market",choices=["KOSPI","KOSDAQ"],default="")
    ap.add_argument("--output",type=Path,default=DEFAULT_OUT); ap.add_argument("--pause",type=float,default=1.0)
    a=ap.parse_args()
    if a.limit<1 or a.limit>250: raise ValueError("--limit must be 1..250")
    print(json.dumps(build(a.limit,a.market,a.output,a.pause),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
