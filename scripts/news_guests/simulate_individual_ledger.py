#!/usr/bin/env python3
"""Build a 10,000-person, one-row-per-person hypothetical action and allocation ledger."""
from __future__ import annotations
import argparse, csv, json, random, sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.news_guests.simulate_news import load_guests, simulate as simulate_news
from scripts.news_guests.simulate_virtual_markets import simulate as simulate_markets
DEFAULT_EVENT=ROOT/"data/news_events/kr_market_mix_2026-12-17.json"
MODEL_VERSION="atlas_person_ledger_v1"

def hypothetical_budget_krw(g):
    """Scenario only: min(1% assets, 5%*assets*(1-cash preference)*risk*(1-debt stress))."""
    assets=max(0,int(g.get("financial_assets_krw",0) or 0))
    cash=float(g.get("base_cash_preference",1.0))
    risk=float(g.get("risk_tolerance",0))/100
    debt=float(g.get("debt_stress",100))/100
    if not 0<=cash<=1 or not 0<=risk<=1 or not 0<=debt<=1:
        raise ValueError(f"Out-of-range budget input for {g.get('guest_id')}")
    raw=min(assets*.01,assets*.05*(1-cash)*risk*(1-debt))
    return int(raw//10000)*10000

def build_ledger(guests,event,seed=20261217):
    if len(guests)!=10000 or len({g["guest_id"] for g in guests})!=10000:
        raise ValueError("Ledger requires exactly 10,000 unique guests")
    behavior,bs=simulate_news(guests,event,seed,3,8)
    markets,ms=simulate_markets(guests,event,seed)
    market_by={}
    for r in markets: market_by.setdefault(r["guest_id"],[]).append(r)
    rng=random.Random(seed^0xA71A5); by_id={r["guest_id"]:r for r in behavior}
    fx=float(event.get("market_snapshot",{}).get("usd_krw_close",1344.8))
    if fx<=0: raise ValueError("Positive USD/KRW reference required")
    out=[]
    for g in guests:
        b=by_id[g["guest_id"]]; action=b["action"]; candidates=market_by.get(g["guest_id"],[])
        market=company=ticker=sector=""; amount=0; status="no_purchase"
        if action=="buy" and candidates:
            chosen=rng.choice(candidates)
            market,company,ticker,sector=(chosen[k] for k in ("market","company","ticker","sector"))
            amount=hypothetical_budget_krw(g)
            status="hypothetical_buy_allocation" if amount>0 else "buy_intent_zero_budget"
        elif action=="buy": status="buy_intent_no_market_candidate"
        elif action=="sell": status="sell_intent_unpriced_no_verified_holdings"
        elif action=="save": status="cash_preference_not_a_security_sale"
        currency="USD" if market=="NASDAQ" else ("KRW" if market else "")
        native=round(amount/fx,2) if currency=="USD" else (amount if currency=="KRW" else 0)
        out.append({"guest_id":g["guest_id"],"behavior":action,"allocation_status":status,
          "market":market,"asset_name":company,"ticker":ticker,"sector":sector,
          "buy_or_sell":"buy_scenario" if amount>0 else ("sell_intent_unpriced" if action=="sell" else "none"),
          "hypothetical_amount_native":native,"currency":currency,
          "hypothetical_amount_krw_equivalent":amount,"age":g.get("age"),"occupation":g.get("occupation"),
          "financial_assets_krw":g.get("financial_assets_krw"),"base_cash_preference":g.get("base_cash_preference"),
          "debt_stress":g.get("debt_stress"),"risk_tolerance":g.get("risk_tolerance"),
          "financial_literacy":g.get("financial_literacy"),"news_attention":g.get("news_attention"),
          "source_trust":g.get("source_trust"),"loss_aversion":g.get("loss_aversion"),
          "investing_experience":g.get("investing_experience"),"news_id":event.get("news_id"),"seed":seed,
          "behavior_model":bs["simulation"],"ledger_model":MODEL_VERSION,
          "amount_basis":"hypothetical_scenario_not_cash_not_order_not_execution",
          "fx_reference_usdkrw":fx if market=="NASDAQ" else ""})
    summary={"model":MODEL_VERSION,"news_id":event.get("news_id"),"seed":seed,
      "guest_count":len(out),"unique_guest_ids":len({r["guest_id"] for r in out}),
      "actions":dict(Counter(r["behavior"] for r in out)),
      "allocation_status":dict(Counter(r["allocation_status"] for r in out)),
      "unique_buyers_with_positive_scenario_amount":len({r["guest_id"] for r in out if r["hypothetical_amount_krw_equivalent"]>0}),
      "buy_scenario_rows":sum(r["hypothetical_amount_krw_equivalent"]>0 for r in out),
      "hypothetical_buy_amount_krw":sum(r["hypothetical_amount_krw_equivalent"] for r in out),
      "by_market":{},"assumption":"Scenario allocation = min(1% of financial_assets_krw, 5% * assets * (1-base_cash_preference) * risk_tolerance/100 * (1-debt_stress/100)); rounded down to KRW 10,000. base_cash_preference is preference, not observed cash. Not an executable order.",
      "fx":{"usd_krw":fx,"reference":event.get("market_snapshot",{}).get("usd_krw_reference_time","event snapshot")},
      "limitations":["No verified cash balances, share holdings, live prices, lot sizes, fees, or execution rules.",
       "Sell intents have no amount or quantity because holdings are not modeled.",
       "Each person receives at most one primary illustrative market allocation; this is not the full multi-market intention table.",
       "All personas are synthetic and not a calibrated sample."]}
    for m in ("KOSPI","KOSDAQ","NASDAQ"):
        subset=[r for r in out if r["market"]==m]
        summary["by_market"][m]={"unique_buyers":len({r["guest_id"] for r in subset if r["hypothetical_amount_krw_equivalent"]>0}),
          "hypothetical_amount_krw":sum(r["hypothetical_amount_krw_equivalent"] for r in subset),"assets":{}}
        for t in sorted({r["ticker"] for r in subset if r["ticker"]}):
            group=[r for r in subset if r["ticker"]==t]
            summary["by_market"][m]["assets"][t]={"name":group[0]["asset_name"],
              "buyers":sum(x["hypothetical_amount_krw_equivalent"]>0 for x in group),
              "hypothetical_amount_krw":sum(x["hypothetical_amount_krw_equivalent"] for x in group)}
    return out,summary

def write_ledger(rows,summary,outdir,stem):
    outdir.mkdir(parents=True,exist_ok=True); cp=outdir/f"{stem}_individual_10000.csv"; jp=outdir/f"{stem}_individual_summary.json"
    with cp.open("x",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with jp.open("x",encoding="utf-8") as f: f.write(json.dumps(summary,ensure_ascii=False,indent=2)+"\\n")
    mp=outdir/f"{stem}_individual_report.md"
    lines=[f"# Individual News Guest Ledger — {stem}","",
      f"- Model: {summary['model']}","- Seed: "+str(summary["seed"]),
      f"- People: {summary['guest_count']} (unique IDs: {summary['unique_guest_ids']})",
      f"- Positive hypothetical buy allocations: {summary['unique_buyers_with_positive_scenario_amount']:,}",
      f"- Total hypothetical allocation: KRW {summary['hypothetical_buy_amount_krw']:,}",
      "- Full 10,000-row ledger: ["+cp.name+"]("+cp.name+")","",
      "## Behavioral categories","",
      "| Behavior | People |","|---|---:|"]
    lines += [f"| {k} | {v:,} |" for k,v in sorted(summary["actions"].items())]
    lines += ["","## Allocation status","","| Status | People |","|---|---:|"]
    lines += [f"| {k} | {v:,} |" for k,v in sorted(summary["allocation_status"].items())]
    lines += ["","## Market and asset allocation","","| Market | Ticker | Asset | Buyers | Hypothetical amount (KRW) |","|---|---|---|---:|---:|"]
    for market,detail in summary["by_market"].items():
        for ticker,item in detail["assets"].items():
            lines.append(f"| {market} | {ticker} | {item['name']} | {item['buyers']:,} | {item['hypothetical_amount_krw']:,} |")
    lines += ["","## Budget assumption","",summary["assumption"],"",
      "Amounts are hypothetical scenario allocations, not observed cash, actual orders, executions, or recommendations. Sell intentions are not priced because verified holdings are absent.","",
      "## Limitations",""]+[f"- {x}" for x in summary["limitations"]]
    with mp.open("x",encoding="utf-8") as f: f.write("\\n".join(lines)+"\\n")
    with cp.open(encoding="utf-8-sig",newline="") as f: reread=list(csv.DictReader(f))
    ids=[r["guest_id"] for r in reread]
    if len(reread)!=10000 or len(set(ids))!=10000 or sum(int(r["hypothetical_amount_krw_equivalent"]) for r in reread)!=summary["hypothetical_buy_amount_krw"]:
        raise ValueError("CSV row/ID/amount reconciliation failed")
    return cp,jp

def main():
    p=argparse.ArgumentParser(); p.add_argument("--event",type=Path,default=DEFAULT_EVENT)
    p.add_argument("--output",type=Path,default=ROOT/"reports/news_simulation"); p.add_argument("--seed",type=int,default=20261217)
    a=p.parse_args(); guests=load_guests(); event=json.loads(a.event.read_text(encoding="utf-8"))
    rows,s=build_ledger(guests,event,a.seed); cp,jp=write_ledger(rows,s,a.output,event.get("news_id","event"))
    print(json.dumps({"csv":str(cp),"summary":str(jp),**s},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
