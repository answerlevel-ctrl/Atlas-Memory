#!/usr/bin/env python3
"""Merge KRX KIND/official security-master exports with optional vendor screener exports.

The script intentionally treats KRX as the identity/listing authority and
Investing.com (or other market-data vendor) as enrichment only. It does not
infer an active listing from a vendor row.
"""
from __future__ import annotations
import argparse, json, re
from datetime import datetime
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
DEFAULT_SEED=ROOT/"data/company_universe/krx_company_profiles_seed.jsonl"
OUT=ROOT/"data/company_universe"

def read_table(path):
    p=Path(path)
    if p.suffix.lower() in (".xlsx",".xls"):
        return pd.read_excel(p,dtype=str).fillna("")
    if p.suffix.lower()==".csv":
        for enc in ("utf-8-sig","cp949","utf-8"):
            try:return pd.read_csv(p,dtype=str,encoding=enc).fillna("")
            except UnicodeDecodeError:continue
    raise ValueError(f"Unsupported table format: {p}")

def key(s):
    return re.sub(r"[^0-9A-Z]","",str(s).upper())

def find_col(df, hints):
    for c in df.columns:
        ck=key(c)
        if any(key(h) in ck for h in hints): return c
    return None

def code6(v):
    digits=re.sub(r"\D","",str(v))
    if not digits:return ""
    return digits[-6:].zfill(6)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--kind-file",required=True,help="KRX KIND listed-company Excel/CSV export")
    ap.add_argument("--vendor-file",help="Optional Investing.com screener CSV/Excel export")
    ap.add_argument("--seed",default=str(DEFAULT_SEED))
    args=ap.parse_args()
    kind=read_table(args.kind_file)
    code_col=find_col(kind,["종목코드","단축코드","ticker","symbol"])
    name_col=find_col(kind,["회사명","종목명","name"])
    market_col=find_col(kind,["시장구분","시장","market"])
    industry_col=find_col(kind,["업종","sector","industry"])
    product_col=find_col(kind,["주요제품","제품","products"])
    if not code_col or not name_col:
        raise RuntimeError(f"Could not identify KRX code/name columns: {list(kind.columns)}")
    official={}
    for _,r in kind.iterrows():
        code=code6(r[code_col])
        if not code:continue
        official[code]={
          "ticker":code,"krx_name":str(r[name_col]).strip(),
          "krx_market":str(r[market_col]).strip() if market_col else "",
          "krx_industry":str(r[industry_col]).strip() if industry_col else "",
          "krx_major_products":str(r[product_col]).strip() if product_col else ""
        }
    if not official:raise RuntimeError("KRX file yielded zero codes; refusing to write output")
    vendor={}
    if args.vendor_file:
        vdf=read_table(args.vendor_file)
        vcode=find_col(vdf,["symbol","ticker","종목코드"])
        if vcode:
            for _,r in vdf.iterrows():
                code=code6(r[vcode])
                if code:vendor[code]={str(c):str(r[c]).strip() for c in vdf.columns if str(r[c]).strip()}
    seed_path=Path(args.seed)
    current=[json.loads(x) for x in seed_path.read_text(encoding="utf-8").splitlines() if x.strip()] if seed_path.exists() else []
    old={x["ticker"]:x for x in current if x.get("ticker")}
    merged=[]
    discrepancies=[]
    for code,official_row in official.items():
        prior=old.get(code,{})
        row={**prior,
             "ticker":code,
             "name":official_row["krx_name"],
             "market":official_row["krx_market"] or prior.get("market",""),
             "industry":prior.get("industry") or official_row["krx_industry"],
             "products":prior.get("products") or official_row["krx_major_products"],
             "listing_status":"KRX_ACTIVE_MASTER_MATCH",
             "krx_verified_at":datetime.now().astimezone().isoformat(),
             "krx_source_file":Path(args.kind_file).name,
             "synthetic":False}
        if prior and prior.get("name") and prior["name"]!=official_row["krx_name"]:
            discrepancies.append({"ticker":code,"field":"name","profile":prior["name"],"krx":official_row["krx_name"]})
        if code in vendor:
            row["vendor_snapshot"]=vendor[code]
        merged.append(row)
    missing=[{**x,"listing_status":"NOT_IN_KRX_ACTIVE_MASTER_QUARANTINE"} for code,x in old.items() if code not in official]
    stamp=datetime.now().astimezone().strftime("%Y%m%d")
    (OUT/f"issuer_master_{stamp}.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in merged),encoding="utf-8")
    (OUT/f"issuer_quarantine_{stamp}.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in missing),encoding="utf-8")
    (OUT/f"issuer_discrepancies_{stamp}.json").write_text(json.dumps(discrepancies,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"krx_active_master":len(official),"matched_profiles":sum(1 for x in merged if x["ticker"] in old),"new_official_issuers":sum(1 for x in merged if x["ticker"] not in old),"quarantined_old_profiles":len(missing),"name_discrepancies":len(discrepancies),"vendor_rows":len(vendor)},ensure_ascii=False))

if __name__=="__main__":main()
