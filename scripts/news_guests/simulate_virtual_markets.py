#!/usr/bin/env python3
"""Simulate synthetic agents' hypothetical stock purchases across KOSPI, KOSDAQ and NASDAQ."""
from __future__ import annotations
import argparse, csv, json, random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "news_guests"
EVENT = ROOT / "data" / "news_events" / "kr_semiconductor_samsung_texas_2026-12-17.json"

# Illustrative liquid-name universe, not a recommendation or a live constituent feed.
UNIVERSE = {
 "KOSPI": [
  ("삼성전자","005930","반도체",0.88,0.40),("SK하이닉스","000660","반도체",0.96,0.75),
  ("현대차","005380","자동차",0.45,0.48),("LG에너지솔루션","373220","배터리",0.62,0.72),
  ("NAVER","035420","인터넷·AI",0.58,0.52),("KB금융","105560","금융",0.25,0.25),
  ("한화에어로스페이스","012450","방산",0.42,0.82),("POSCO홀딩스","005490","소재",0.38,0.60)],
 "KOSDAQ": [
  ("한미반도체","042700","반도체장비",0.92,0.82),("리노공업","058470","반도체부품",0.86,0.55),
  ("HPSP","403870","반도체장비",0.90,0.78),("이오테크닉스","039030","반도체장비",0.83,0.76),
  ("에코프로비엠","247540","배터리",0.58,0.88),("알테오젠","196170","바이오",0.28,0.90),
  ("레인보우로보틱스","277810","로봇·AI",0.56,0.90),("JYP Ent.","035900","엔터",0.20,0.55)],
 "NASDAQ": [
  ("NVIDIA","NVDA","AI반도체",0.99,0.78),("Broadcom","AVGO","AI반도체",0.92,0.66),
  ("AMD","AMD","AI반도체",0.88,0.80),("Micron","MU","메모리반도체",0.91,0.84),
  ("Microsoft","MSFT","빅테크·AI",0.72,0.36),("Alphabet","GOOGL","빅테크·AI",0.66,0.38),
  ("Amazon","AMZN","빅테크·클라우드",0.58,0.48),("Tesla","TSLA","전기차·AI",0.48,0.92)]
}

def load_guests():
    guests=[]
    for p in sorted(DATA_DIR.glob("guests_*.jsonl")):
        with p.open(encoding="utf-8") as f:
            guests.extend(json.loads(x) for x in f if x.strip())
    if len(guests)!=10000 or len({g["guest_id"] for g in guests})!=10000:
        raise ValueError(f"Expected 10,000 unique guests, got {len(guests)}")
    return guests

def market_access(g, market):
    p=set(g.get("portfolio",[])); risk=g.get("risk_tolerance",50)/100
    if market=="KOSPI": return 0.78 if p & {"국내주식","분산투자","ETF"} else 0.24
    if market=="KOSDAQ": return min(.78, .12 + .58*risk + (.08 if g.get("investing_experience")=="숙련" else 0))
    return 0.78 if p & {"미국주식","분산투자","ETF","채권·ETF"} else 0.22

def theme_fit(g, sector):
    interests=set(g.get("news_interests",[]))
    mapping={
      "반도체":{"AI·반도체","주식·기업실적","환율·무역"},
      "반도체장비":{"AI·반도체","주식·기업실적"},
      "반도체부품":{"AI·반도체","주식·기업실적"},
      "AI반도체":{"AI·반도체","주식·기업실적"},
      "메모리반도체":{"AI·반도체","주식·기업실적"},
      "인터넷·AI":{"AI·반도체","주식·기업실적"},
      "빅테크·AI":{"AI·반도체","주식·기업실적"},
      "빅테크·클라우드":{"AI·반도체","주식·기업실적"},
      "자동차":{"자동차·모빌리티","주식·기업실적"},
      "전기차·AI":{"자동차·모빌리티","AI·반도체"},
      "배터리":{"AI·반도체","에너지·원자재","주식·기업실적"},
      "금융":{"금리·통화정책","주식·기업실적"},
      "방산":{"국제정세","주식·기업실적"},
      "소재":{"에너지·원자재","주식·기업실적"},
      "로봇·AI":{"AI·반도체","주식·기업실적"},
      "바이오":{"주식·기업실적"},"엔터":{"주식·기업실적"}}
    return len(interests & mapping.get(sector,set())) / max(1,len(mapping.get(sector,set())))

def simulate(guests, event, seed):
    rng=random.Random(seed); rows=[]
    for g in guests:
        risk=g.get("risk_tolerance",50)/100
        assets=max(0,int(g.get("financial_assets_krw",0)))
        debt_stress=g.get("debt_stress",50)/100
        attention=g.get("news_attention",50)/100
        literacy=g.get("financial_literacy",50)/100
        cash=g.get("base_cash_preference",.5)
        # Small, bounded hypothetical new-money budget; not the agent's full portfolio.
        total_budget=int(assets * max(0,min(.12,(.025+.075*risk)*(1-.55*cash)*(1-.45*debt_stress))))
        eligible=[]
        for m in UNIVERSE:
            access=market_access(g,m)
            propensity=access*(.30+.40*attention+.20*literacy+.10*risk)*(1-.55*debt_stress)
            if rng.random()<propensity: eligible.append(m)
        if not eligible or total_budget<10000:
            continue
        weights={"KOSPI":1.0,"KOSDAQ":.55+.65*risk,"NASDAQ":.85}
        weight_sum=sum(weights[m] for m in eligible)
        allocated=0
        for m in eligible:
            budget=int(total_budget*weights[m]/weight_sum)
            if budget<10000: continue
            candidates=[]
            for name,ticker,sector,news_beta,vol in UNIVERSE[m]:
                fit=theme_fit(g,sector)
                score=.25 + .40*fit + .25*news_beta + .10*literacy - .16*vol*(1-risk)
                # event news signal nudges only semiconductor/AI-linked names
                if any(t in sector for t in ("반도체","AI")):
                    score += .08*float(event.get("signals",{}).get("export_industry",0))
                candidates.append((max(.02,score),name,ticker,sector,vol))
            # Weighted random choice preserves heterogeneity; not simply top-score sorting.
            chosen=rng.choices(candidates,weights=[x[0] for x in candidates],k=1)[0]
            amount=max(10000,budget)
            allocated+=amount
            rows.append({"guest_id":g["guest_id"],"market":m,"company":chosen[1],"ticker":chosen[2],
                         "sector":chosen[3],"simulated_order_krw":amount,
                         "risk_label":g.get("risk_label"),"age":g.get("age"),
                         "occupation":g.get("occupation"),"synthetic":True})
    counts=Counter((r["market"],r["company"],r["ticker"]) for r in rows)
    summary={"simulation":"atlas_virtual_markets_v1","news_id":event.get("news_id"),
      "seed":seed,"guest_population":len(guests),"hypothetical_orders":len(rows),
      "unique_buyers":len({r["guest_id"] for r in rows}),
      "buyers_by_market":dict(Counter(r["market"] for r in rows)),
      "order_value_krw_by_market":{m:sum(r["simulated_order_krw"] for r in rows if r["market"]==m) for m in UNIVERSE},
      "stocks":[{"market":m,"company":n,"ticker":t,"buyers":c,
                 "simulated_order_krw":sum(r["simulated_order_krw"] for r in rows if r["market"]==m and r["ticker"]==t)}
                for (m,n,t),c in sorted(counts.items(),key=lambda x:(x[0][0],-x[1]))],
      "assumptions":["All 10,000 personas are synthetic, not a representative sample of actual investors.",
       "Each order is a hypothetical allocation, not a real trade or recommendation.",
       "One stock at most per eligible market per persona; the same persona may appear in multiple markets.",
       "Order budget is a bounded fraction of modeled financial assets, not verified available cash.",
       "Stock universe and sector tags are illustrative; no live prices, valuations, fundamentals or trading costs are used.",
       "The event signal modestly tilts AI/semiconductor names; results are model-dependent and not forecasts."]}
    return rows,summary

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--seed",type=int,default=20261217)
    ap.add_argument("--event",type=Path,default=EVENT); ap.add_argument("--output",type=Path,default=ROOT/"reports"/"virtual_markets")
    a=ap.parse_args(); guests=load_guests(); event=json.loads(a.event.read_text(encoding="utf-8"))
    rows,s=simulate(guests,event,a.seed); a.output.mkdir(parents=True,exist_ok=True)
    stem="virtual_markets_"+event.get("news_id","event")
    with (a.output/(stem+"_orders.csv")).open("w",newline="",encoding="utf-8-sig") as f:
      w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (a.output/(stem+"_summary.json")).write_text(json.dumps(s,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(s,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
