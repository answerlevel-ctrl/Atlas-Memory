#!/usr/bin/env python3
"""Reconcile the curated issuer seed against KRX KIND's live listed-company master.

Usage:
  python scripts/company_universe/validate_krx_universe.py
  python scripts/company_universe/validate_krx_universe.py --delisted-file /path/to/krx_delisted.xlsx

The script never silently deletes a profile. Non-matches are moved to a dated
quarantine report; only rows explicitly matched to the supplied official
KRX delisted export are classified as delisted.
"""
from __future__ import annotations
import argparse, json, re
from datetime import datetime
from io import BytesIO
from pathlib import Path
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "data/company_universe/krx_company_profiles_seed.jsonl"
OUT = ROOT / "data/company_universe"
KIND = "https://kind.krx.co.kr/corpgeneral/corpList.do"
HEADERS = {"User-Agent": "Mozilla/5.0 AtlasCompanyUniverse/1.0"}

def norm_code(value):
    digits = re.sub(r"\\D", "", str(value))
    return digits.zfill(6) if digits else ""

def norm_name(value):
    s = re.sub(r"\\s+", "", str(value or ""))
    return s.replace("(주)", "").replace("㈜", "").upper()

def fetch_active(market_type, market_label):
    response = requests.get(KIND, params={
        "method": "download", "marketType": market_type, "searchType": "13"
    }, headers=HEADERS, timeout=45)
    response.raise_for_status()
    tables = pd.read_html(BytesIO(response.content), header=0)
    if not tables:
        raise RuntimeError(f"No KRX table returned for {market_label}")
    df = tables[0]
    code_col = next((c for c in df.columns if "종목코드" in str(c)), None)
    name_col = next((c for c in df.columns if "회사명" in str(c)), None)
    if code_col is None or name_col is None:
        raise RuntimeError(f"Unexpected KRX columns for {market_label}: {list(df.columns)}")
    out = {}
    for _, row in df.iterrows():
        code = norm_code(row[code_col])
        name = str(row[name_col]).strip()
        if code and len(code) == 6:
            out[code] = {"ticker": code, "name": name, "market": market_label}
    if not out:
        raise RuntimeError(f"KRX returned zero active records for {market_label}; refusing empty audit")
    return out

def load_delisted(path):
    if not path:
        return {}
    p = Path(path)
    if p.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(p)
    elif p.suffix.lower() == ".csv":
        df = pd.read_csv(p)
    else:
        raise ValueError("delisted-file must be KRX CSV/XLS/XLSX export")
    code_col = next((c for c in df.columns if "종목코드" in str(c)), None)
    name_col = next((c for c in df.columns if "종목명" in str(c) or "회사명" in str(c)), None)
    if code_col is None:
        raise RuntimeError("Delisted export has no 종목코드 column")
    result = {}
    for _, row in df.iterrows():
        code = norm_code(row[code_col])
        if code:
            result[code] = {"ticker": code, "name": str(row[name_col]).strip() if name_col else "", "status": "KRX_CONFIRMED_DELISTED"}
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--delisted-file", help="Optional official KRX delisted-securities CSV/XLS/XLSX export")
    args = ap.parse_args()
    active = {}
    active.update(fetch_active("stockMkt", "KOSPI"))
    active.update(fetch_active("kosdaqMkt", "KOSDAQ"))
    delisted = load_delisted(args.delisted_file)
    profiles = [json.loads(line) for line in SEED.read_text(encoding="utf-8").splitlines() if line.strip()]
    audit = {"as_of": datetime.now().astimezone().isoformat(), "source": KIND,
             "active_master_count": len(active), "profile_count": len(profiles),
             "active": [], "name_changed": [], "market_changed": [],
             "confirmed_delisted": [], "not_in_active_master": [], "duplicate_tickers": []}
    quarantine = []
    seen = set()
    for row in profiles:
        code = norm_code(row.get("ticker"))
        if code in seen:
            audit["duplicate_tickers"].append(row)
            quarantine.append({**row, "audit_status": "DUPLICATE_TICKER"})
            continue
        seen.add(code)
        if code in active:
            live = active[code]
            result = {**row, "krx_current_name": live["name"], "krx_current_market": live["market"],
                      "listing_status": "KRX_ACTIVE_CODE_MATCH"}
            if norm_name(row.get("name")) != norm_name(live["name"]):
                audit["name_changed"].append({"ticker": code, "seed_name": row.get("name"), "krx_name": live["name"]})
                result["name_review_required"] = True
            if row.get("market") != live["market"]:
                audit["market_changed"].append({"ticker": code, "seed_market": row.get("market"), "krx_market": live["market"]})
                result["market_review_required"] = True
            audit["active"].append(code)
        elif code in delisted:
            result = {**row, "listing_status": "KRX_CONFIRMED_DELISTED", "delisting_record": delisted[code]}
            audit["confirmed_delisted"].append(code)
            quarantine.append(result)
            continue
        else:
            result = {**row, "listing_status": "NOT_IN_ACTIVE_MASTER_UNRESOLVED"}
            audit["not_in_active_master"].append(code)
            quarantine.append(result)
            continue
    stamp = datetime.now().astimezone().strftime("%Y%m%d")
    (OUT / f"krx_listing_audit_{stamp}.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    (OUT / f"krx_quarantine_{stamp}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\\n" for x in quarantine), encoding="utf-8")
    print(json.dumps({k: len(v) if isinstance(v, list) else v for k, v in audit.items()}, ensure_ascii=False))

if __name__ == "__main__":
    main()
