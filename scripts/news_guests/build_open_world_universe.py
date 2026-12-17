#!/usr/bin/env python3
"""Build the best available official equity universe for the open-world simulation.

When the Korean FSC/KRX API key is absent, continue with Nasdaq Trader's official
symbol directory rather than skipping the entire world simulation. Missing markets
are recorded explicitly; a partial universe is never labeled complete.
"""
from __future__ import annotations
import argparse, csv, json, os, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.news_guests.simulate_full_universe import load_krx, load_nasdaq

def load_committed_korea_universe():
    path = ROOT / "data" / "news_guests" / "korea_listed_equities.csv"
    if not path.exists():
        raise FileNotFoundError(f"Committed Korean universe not found: {path}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    rows = [r for r in rows if r.get("market") in {"KOSPI", "KOSDAQ"}
            and r.get("ticker") and r.get("name")]
    if not rows:
        raise RuntimeError("Committed Korean universe is empty")
    return rows

def build(service_key: str):
    rows=[]
    krx_status="not_attempted"
    if service_key:
        try:
            krx=load_krx(service_key)
            rows.extend(krx)
            krx_status="official_api_success" if krx else "official_api_empty"
        except Exception as exc:
            # Fall back to a dated, attributed DART/KRX-derived snapshot.
            krx_status=f"official_api_failed_using_snapshot: {type(exc).__name__}: {exc}"
            rows.extend(load_committed_korea_universe())
    else:
        krx_status="using_committed_DART_KRX_snapshot_2026-12-14; API key absent"
        rows.extend(load_committed_korea_universe())
    nasdaq=load_nasdaq()
    rows.extend(nasdaq)
    dedup={(r["market"],r["ticker"]):r for r in rows}
    rows=sorted(dedup.values(),key=lambda x:(x["market"],x["ticker"]))
    counts=dict(Counter(r["market"] for r in rows))
    missing=sorted({"KOSPI","KOSDAQ","NASDAQ"}-set(counts))
    if not rows:
        raise RuntimeError("No official exchange listings could be collected")
    korean_source = ("FSC KRX Listed Information API" if service_key and krx_status.startswith("official_api_success")
        else "DART/KRX-derived attributed snapshot extracted 2026-12-14")
    return rows, {"source":korean_source + " + Nasdaq Trader symbol directory",
        "korean_snapshot_date":"2026-12-14" if "snapshot" in krx_status else None,
        "market_counts":counts,"missing_markets":missing,
        "complete_three_market_universe":not missing,"krx_status":krx_status,
        "nasdaq_status":"success" if nasdaq else "empty",
        "limitations":["If KRX credentials are unavailable, use the committed DART/KRX-derived KOSPI/KOSDAQ snapshot (2026-12-14); this is not a live feed.",
        "NASDAQ Trader directory is not a substitute for NYSE listings.",
        "Listing universe does not contain verified company fundamentals, sectors, prices or valuations."]}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,default=ROOT/"reports"/"open_world"/"input")
    a=ap.parse_args()
    rows,status=build(os.environ.get("DATA_GO_KR_SERVICE_KEY",""))
    a.output.mkdir(parents=True,exist_ok=True)
    with (a.output/"open_world_universe.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (a.output/"universe_status.json").write_text(json.dumps(status,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"rows":len(rows),**status},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
