#!/usr/bin/env python3
"""Build a daily full-equity universe and simulate diversified portfolios for 10,000 synthetic guests.

KOSPI/KOSDAQ: Financial Services Commission KRX Listed Stock Information API.
NASDAQ: Nasdaq Trader official nasdaqlisted.txt symbol directory.
This is an intention simulator, not an execution or price/return forecast.
"""
from __future__ import annotations
import argparse, csv, json, os, random, sys, urllib.parse, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUEST_DIR = ROOT / "data" / "news_guests"
KRX_URL = "https://apis.data.go.kr/1160100/GetKrxListedInfoService_V3/getItemInfo_V3"
NASDAQ_URL = "https://www.nasdaqtrader.com/dynamic/symdir/nasdaqlisted.txt"
MARKETS = {"KOSPI", "KOSDAQ", "NASDAQ"}

def fetch(url: str, timeout: int = 40) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Atlas-NewsGuestSimulator/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return res.read()

def load_guests():
    guests = []
    for p in sorted(GUEST_DIR.glob("guests_*.jsonl")):
        with p.open(encoding="utf-8") as f:
            guests.extend(json.loads(line) for line in f if line.strip())
    if len(guests) != 10000 or len({g.get("guest_id") for g in guests}) != 10000:
        raise ValueError(f"Expected 10,000 unique personas; got {len(guests)}")
    return guests

def _first(d, *keys):
    for k in keys:
        if d.get(k) not in (None, ""):
            return str(d[k]).strip()
    return ""

def load_krx(service_key: str):
    if not service_key:
        raise RuntimeError("DATA_GO_KR_SERVICE_KEY secret is required; refusing to substitute a sample/partial universe")
    all_rows, page, total = [], 1, None
    while total is None or len(all_rows) < total:
        params = urllib.parse.urlencode({
            "serviceKey": service_key, "numOfRows": 1000, "pageNo": page,
            "resultType": "json"
        })
        raw = fetch(KRX_URL + "?" + params)
        payload = json.loads(raw.decode("utf-8-sig"))
        response = payload.get("response", payload)
        body = response.get("body", {})
        items = body.get("items", {})
        items = items.get("item", []) if isinstance(items, dict) else items
        if isinstance(items, dict): items = [items]
        if not items:
            break
        all_rows.extend(items)
        try: total = int(body.get("totalCount", len(all_rows)))
        except (TypeError, ValueError): total = len(all_rows)
        page += 1
        if page > 1000: raise RuntimeError("KRX pagination safety limit exceeded")
    output = []
    for x in all_rows:
        market_raw = _first(x, "mrktCtg", "market", "MKT_NM")
        market = "KOSPI" if market_raw.upper() in {"KOSPI", "유가증권", "STK"} else "KOSDAQ" if market_raw.upper() in {"KOSDAQ", "코스닥"} else None
        if not market: continue
        ticker = _first(x, "srtnCd", "shortCode", "ISU_SRT_CD")
        name = _first(x, "itmsNm", "itemName", "ISU_ABBRV")
        isin = _first(x, "isinCd", "isinCode")
        if not ticker or not name: continue
        output.append({"market": market, "ticker": ticker.zfill(6), "name": name,
                       "isin": isin, "security_type": "KRX_LISTED_SECURITY",
                       "sector": "미분류", "source": "FSC_KRX_LISTED_INFO"})
    return output

def load_nasdaq():
    text = fetch(NASDAQ_URL).decode("utf-8-sig", errors="replace")
    lines = [line for line in text.splitlines() if line and not line.startswith("File Creation Time")]
    reader = csv.DictReader(lines, delimiter="|")
    output = []
    for x in reader:
        ticker = (x.get("Symbol") or "").strip()
        name = (x.get("Security Name") or "").strip()
        if not ticker or not name or ticker == "Symbol": continue
        if (x.get("Test Issue") or "N").strip().upper() == "Y": continue
        if (x.get("ETF") or "N").strip().upper() == "Y": continue
        # Keep equity-like securities; remove warrants, rights, units, notes and preferred units.
        low = name.lower()
        if any(term in low for term in ("warrant", "right", "unit", " debenture", " senior note", " etf")): continue
        if not any(term in low for term in ("common stock", "ordinary shares", "american depositary", "ads", "adr", "class a", "class b", "class c", "common shares", "reit")):
            continue
        output.append({"market": "NASDAQ", "ticker": ticker, "name": name,
                       "isin": "", "security_type": "NASDAQ_EQUITY_LIKE",
                       "sector": "미분류", "source": "NASDAQ_TRADER_SYMBOL_DIRECTORY"})
    return output

def build_universe(service_key: str):
    rows = load_krx(service_key) + load_nasdaq()
    dedup = {}
    for row in rows: dedup[(row["market"], row["ticker"])] = row
    rows = sorted(dedup.values(), key=lambda x: (x["market"], x["ticker"]))
    counts = Counter(x["market"] for x in rows)
    missing = MARKETS - set(counts)
    if missing: raise RuntimeError(f"Universe incomplete for {sorted(missing)}; counts={dict(counts)}")
    return rows

def load_event(path):
    if not path: return {}
    return json.loads(Path(path).read_text(encoding="utf-8"))

def make_portfolios(guests, universe, event, seed):
    rng = random.Random(seed)
    by_market = {m: [s for s in universe if s["market"] == m] for m in MARKETS}
    rows = []
    for g in guests:
        risk = max(0, min(100, float(g.get("risk_tolerance", 50)))) / 100
        literacy = max(0, min(100, float(g.get("financial_literacy", 50)))) / 100
        attention = max(0, min(100, float(g.get("news_attention", 50)))) / 100
        debt = max(0, min(100, float(g.get("debt_stress", 50)))) / 100
        assets = max(0, float(g.get("financial_assets_krw", 0)))
        cash_pref = max(0, min(1, float(g.get("base_cash_preference", .5))))
        invest_prob = max(0, min(.95, (.15 + .45*risk + .20*literacy + .20*attention)*(1-.65*debt)*(1-cash_pref)))
        if rng.random() >= invest_prob:
            rows.append({"guest_id": g["guest_id"], "market": "CASH_OR_NO_TRADE", "ticker": "", "name": "",
                         "action": "no_trade", "allocation_krw": 0, "portfolio_weight": 0,
                         "reason": "risk_cash_or_debt_filter", "synthetic": True})
            continue
        # 1-8 holdings; lower-risk/low-literacy guests usually hold fewer and keep more cash.
        max_names = 1 + int(7 * (0.25*risk + 0.35*literacy + 0.40*attention))
        n = rng.randint(1, max(1, min(8, max_names)))
        accessible = []
        for market, pool in by_market.items():
            if not pool: continue
            access = (0.35 + .55*risk) if market == "KOSDAQ" else (0.55 if market == "NASDAQ" else 0.65)
            if rng.random() < access: accessible.extend(pool)
        if not accessible: accessible = by_market["KOSPI"][:]
        chosen = rng.sample(accessible, min(n, len(accessible)))
        budget = int((assets * min(.08, .01 + .07*risk) * (1-cash_pref) * (1-debt*.7)) // 10000 * 10000)
        if budget <= 0:
            rows.append({"guest_id": g["guest_id"], "market": "CASH_OR_NO_TRADE", "ticker": "", "name": "",
                         "action": "no_trade", "allocation_krw": 0, "portfolio_weight": 0,
                         "reason": "zero_scenario_budget", "synthetic": True})
            continue
        weights = [rng.random() + .05 for _ in chosen]
        total = sum(weights)
        remaining = budget
        for i, (stock, weight) in enumerate(zip(chosen, weights)):
            amount = remaining if i == len(chosen)-1 else int(budget*weight/total // 10000 * 10000)
            amount = max(0, amount); remaining -= amount
            rows.append({"guest_id": g["guest_id"], "market": stock["market"], "ticker": stock["ticker"],
                         "name": stock["name"], "action": "buy_intent", "allocation_krw": amount,
                         "portfolio_weight": round(amount/budget, 6), "reason": "synthetic_persona_and_news",
                         "synthetic": True})
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261217)
    ap.add_argument("--event", default="")
    ap.add_argument("--output", type=Path, default=ROOT/"reports"/"news_simulation")
    ap.add_argument("--service-key", default=os.environ.get("DATA_GO_KR_SERVICE_KEY", ""))
    a = ap.parse_args()
    guests = load_guests()
    universe = build_universe(a.service_key)
    portfolios = make_portfolios(guests, universe, load_event(a.event), a.seed)
    a.output.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    stem = f"full_universe_{stamp}"
    with (a.output/f"{stem}_universe.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w=csv.DictWriter(f, fieldnames=list(universe[0])); w.writeheader(); w.writerows(universe)
    with (a.output/f"{stem}_portfolios.csv").open("w", newline="", encoding="utf-8-sig") as f:
        fields=["guest_id","market","ticker","name","action","allocation_krw","portfolio_weight","reason","synthetic"]
        w=csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(portfolios)
    summary={"simulation":"atlas_full_equity_universe_v1","generated_utc":stamp,"seed":a.seed,
             "guest_count":len(guests),"universe_count":len(universe),
             "universe_by_market":dict(Counter(x["market"] for x in universe)),
             "portfolio_rows":len(portfolios),
             "investing_guests":len({x["guest_id"] for x in portfolios if x["action"]=="buy_intent"}),
             "selected_unique_stocks":len({(x["market"],x["ticker"]) for x in portfolios if x["ticker"]}),
             "allocations_krw":sum(x["allocation_krw"] for x in portfolios),
             "stocks":[{"market":m,"ticker":t,"name":n,"investors":c,
                        "allocation_krw":sum(x["allocation_krw"] for x in portfolios if (x["market"],x["ticker"],x["name"])==(m,t,n))}
                       for (m,t,n),c in sorted(Counter((x["market"],x["ticker"],x["name"]) for x in portfolios if x["ticker"]).items())],
             "limitations":["All personas and allocations are synthetic; no real orders or executions.",
                            "KRX source API updates daily but may lag one business day.",
                            "NASDAQ official directory is filtered to equity-like securities; ETFs, test issues, warrants, rights and units are excluded.",
                            "Sector/fundamental/price/valuation data are not yet attached; this run models persona-driven selection only.",
                            "A complete universe is only claimed when all three market feeds return non-empty data."]}
    (a.output/f"{stem}_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__ == "__main__": main()
