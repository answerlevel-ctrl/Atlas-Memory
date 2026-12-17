#!/usr/bin/env python3
"""Incrementally build evidence-backed Korean listed-company profiles from OpenDART.

A profile is marked verified only when the DART company overview and a primary
business-report document were both retrieved and the business section was found.
No generated business claims, inferred products, or synthetic financial values.
"""
from __future__ import annotations
import argparse, csv, html, json, os, re, sys, time, zipfile, io
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
UNIVERSE = ROOT / "data/news_guests/korea_listed_equities.csv"
DEFAULT_OUT = ROOT / "data/company_profiles/verified_profiles.jsonl"
STATUS = ROOT / "data/company_profiles/build_status.json"
BASE = "https://opendart.fss.or.kr/api"
USER_AGENT = "Atlas-Memory research contact: public-data research project"

def get_bytes(url: str, timeout: int = 45) -> bytes:
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=timeout) as response:
        return response.read()

def api_json(endpoint: str, params: dict, api_key: str, allow_empty: bool = False) -> dict:
    query = urlencode({"crtfc_key": api_key, **params})
    payload = json.loads(get_bytes(f"{BASE}/{endpoint}?{query}").decode("utf-8"))
    if payload.get("status") == "013" and allow_empty:
        return payload
    if payload.get("status") != "000":
        raise RuntimeError(f"OpenDART {endpoint}: {payload.get('status')} {payload.get('message')}")
    return payload

def clean_xml_text(data: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        xml_files = [n for n in zf.namelist() if n.lower().endswith((".xml", ".html", ".htm"))]
        if not xml_files:
            raise ValueError("DART document ZIP contains no XML/HTML document")
        chunks=[]
        for name in xml_files:
            raw=zf.read(name)
            try:
                root=ET.fromstring(raw)
                text=" ".join(x.strip() for x in root.itertext() if x and x.strip())
            except ET.ParseError:
                text=raw.decode("utf-8",errors="replace")
            text=html.unescape(re.sub(r"<[^>]+>", " ", text))
            text=re.sub(r"\s+", " ", text).strip()
            if text: chunks.append(text)
        return "\n".join(chunks)

def extract_business_section(text: str) -> str:
    # DART annual/quarterly report headings vary; require a recognizable heading.
    patterns=[r"사업의\s*내용", r"II\.\s*사업의\s*내용", r"Ⅱ\.\s*사업의\s*내용"]
    starts=[]
    for pat in patterns:
        starts.extend(m.start() for m in re.finditer(pat,text))
    if not starts: return ""
    # The first occurrence is often the table of contents; prefer the final
    # full section heading in the filing text.
    start=max(starts)
    tail=text[start:]
    # Cap raw excerpt; do not synthesize a paraphrase or silently merge unrelated sections.
    return tail[:18000].strip()

def load_existing(path: Path) -> dict:
    profiles={}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip(): continue
            p=json.loads(line)
            profiles[(p["market"],p["ticker"])]=p
    return profiles

def build(api_key: str, limit: int, market: str, out: Path, pause: float) -> dict:
    if not api_key:
        result={"status":"blocked_missing_api_key","required_secret":"OPENDART_API_KEY",
                "profiles_written":0,"message":"No API key supplied; no profile claims were fabricated."}
        STATUS.parent.mkdir(parents=True,exist_ok=True)
        STATUS.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
        return result
    with UNIVERSE.open(encoding="utf-8-sig",newline="") as f:
        companies=list(csv.DictReader(f))
    companies=[c for c in companies if c.get("corp_code") and (not market or c["market"]==market)]
    profiles=load_existing(out)
    pending=[c for c in companies if (c["market"],c["ticker"]) not in profiles or
             profiles[(c["market"],c["ticker"])].get("verification_status")!="verified"]
    pending=pending[:limit]
    today=date.today()
    begin=(today-timedelta(days=5*365)).strftime("%Y%m%d")
    end=today.strftime("%Y%m%d")
    counts={"verified":0,"no_business_report":0,"business_section_missing":0,"errors":0}
    errors=[]
    for n,c in enumerate(pending,1):
        key=(c["market"],c["ticker"])
        try:
            overview=api_json("company.json",{"corp_code":c["corp_code"]},api_key)
            disclosures=api_json("list.json",{"corp_code":c["corp_code"],"bgn_de":begin,
                "end_de":end,"pblntf_ty":"A","pblntf_detail_ty":"A001",
                "last_reprt_at":"Y","sort":"date","sort_mth":"desc",
                "page_no":"1","page_count":"5"},api_key,allow_empty=True).get("list",[])
            reports=[d for d in disclosures if d.get("rcept_no")]
            if not reports:
                counts["no_business_report"]+=1
                continue
            report=reports[0]
            raw=get_bytes(f"{BASE}/document.xml?{urlencode({'crtfc_key':api_key,'rcept_no':report['rcept_no']})}")
            document=clean_xml_text(raw)
            section=extract_business_section(document)
            if not section:
                counts["business_section_missing"]+=1
                continue
            profile={
                "schema_version":"atlas_company_profile_v1",
                "market":c["market"],"ticker":c["ticker"],
                "corp_code":c["corp_code"],
                "company_name":overview.get("corp_name") or c["name"],
                "company_name_english":overview.get("corp_name_eng",""),
                "business_description":section,
                "business_description_type":"verbatim_extracted_primary_filing_excerpt",
                "key_facts":[],
                "industry_code":overview.get("induty_code",""),
                "industry_code_system":"DART_company_overview_induty_code",
                "founded_date":overview.get("est_dt",""),
                "headquarters_address":overview.get("adres",""),
                "website":overview.get("hm_url",""),
                "ir_website":overview.get("ir_url",""),
                "ceo":overview.get("ceo_nm",""),
                "fiscal_year_end_month":overview.get("acc_mt",""),
                "latest_business_report":{"receipt_no":report["rcept_no"],
                    "report_name":report.get("report_nm",""),
                    "filing_date":report.get("rcept_dt","")},
                "source_url":f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={report['rcept_no']}",
                "company_overview_source":"https://opendart.fss.or.kr/api/company.json",
                "as_of":today.isoformat(),
                "verification_status":"verified",
                "verification_method":"OpenDART company.json + latest annual business report document.xml; business section extracted",
                "limitations":["Raw filing excerpt; not an analyst summary.",
                    "No segment/revenue figures are asserted unless separately extracted and reconciled.",
                    "Industry code is the DART-provided code; classification label not inferred."]
            }
            profiles[key]=profile
            counts["verified"]+=1
        except Exception as exc:
            counts["errors"]+=1
            errors.append({"ticker":c["ticker"],"market":c["market"],
                           "error":f"{type(exc).__name__}: {exc}"[:500]})
        if pause: time.sleep(pause)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("w",encoding="utf-8") as f:
        for k in sorted(profiles):
            f.write(json.dumps(profiles[k],ensure_ascii=False)+"\n")
    result={"status":"completed_with_errors" if counts["errors"] else "completed",
        "universe_count":len(companies),"previous_profiles":len(profiles)-counts["verified"],
        "attempted_this_run":len(pending),"counts_this_run":counts,
        "total_profiles_saved":len(profiles),"remaining_unprofiled":max(0,len(companies)-len(profiles)),
        "api_source":"OpenDART official APIs","as_of":today.isoformat(),
        "errors":errors[:30]}
    STATUS.parent.mkdir(parents=True,exist_ok=True)
    STATUS.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--api-key",default=os.getenv("OPENDART_API_KEY",""))
    p.add_argument("--limit",type=int,default=50)
    p.add_argument("--market",choices=["KOSPI","KOSDAQ"],default="")
    p.add_argument("--output",type=Path,default=DEFAULT_OUT)
    p.add_argument("--pause",type=float,default=0.2)
    a=p.parse_args()
    if a.limit<1 or a.limit>500: raise ValueError("--limit must be 1..500")
    print(json.dumps(build(a.api_key,a.limit,a.market,a.output,a.pause),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
