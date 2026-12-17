#!/usr/bin/env python3
"""Build a deterministic, explicitly synthetic starting asset ledger for all 10,000 guests."""
from __future__ import annotations
import json, random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
GUESTS=ROOT/"data"/"news_guests"
OUT=ROOT/"data"/"asset_ledger"
KR=[
("005930","삼성전자",70000),("000660","SK하이닉스",180000),("035420","NAVER",230000),
("035720","카카오",45000),("005380","현대자동차",250000),("373220","LG에너지솔루션",380000),
("068270","셀트리온",180000),("000270","기아",110000),("005490","POSCO홀딩스",300000),
("051910","LG화학",300000),("069500","KODEX 200",35000),("360750","TIGER 미국S&P500",20000)]
US=[
("AAPL","Apple",250),("MSFT","Microsoft",500),("NVDA","NVIDIA",180),("GOOGL","Alphabet",200),
("AMZN","Amazon",230),("TSLA","Tesla",400),("META","Meta Platforms",650),
("VOO","Vanguard S&P 500 ETF",600),("QQQ","Invesco QQQ ETF",550),("AMD","AMD",220)]
def seed_for(s):
    h=2166136261
    for c in s: h=((h^ord(c))*16777619)&0xffffffff
    return h
def build(g):
    r=random.Random(seed_for(g["guest_id"]))
    total=max(0,int(g.get("financial_assets_krw",0)))
    tags=g.get("portfolio",[])
    domestic=any(x in tags for x in ("국내주식","분산투자"))
    us=any(x in tags for x in ("미국주식","분산투자"))
    etf=any(x in tags for x in ("채권·ETF","ETF","분산투자"))
    has_market=domestic or us or etf
    ratio=(0.12+r.random()*0.53) if has_market else (0.02+r.random()*0.12)
    ratio=min(.78,ratio*max(.25,1-float(g.get("base_cash_preference",.5))*.65))
    investable=int(total*ratio//10000)*10000
    cash=total-investable
    pools=[]
    if domestic: pools.append(("KRX",KR))
    if us: pools.append(("US",US))
    if etf and not pools: pools.append(("KRX",KR[-2:]))
    positions=[]
    if pools and investable:
        count=1+r.randrange(min(3,len(pools),3))
        remaining=investable
        for i in range(count):
            market,items=r.choice(pools); ticker,name,price=r.choice(items)
            allocation=remaining if i==count-1 else int(remaining*(.25+r.random()*.45)//10000)*10000
            remaining-=allocation
            fx=1450 if market=="US" else 1
            qty=max(1,int(allocation/(fx*price)))
            cost=round(qty*price*fx)
            positions.append({"market":market,"ticker":ticker,"company":name,
              "currency":"USD" if market=="US" else "KRW","quantity":qty,
              "average_cost_local":price,"fx_krw_per_unit":fx,
              "cost_basis_krw":cost,"valuation_krw":cost,
              "position_source":"synthetic_initial_allocation"})
            cash+=max(0,allocation-cost)
    else: cash+=investable
    invested=sum(p["valuation_krw"] for p in positions)
    return {"guest_id":g["guest_id"],"as_of":"2026-12-18","currency":"KRW",
      "cash_krw":round(cash),"financial_assets_reference_krw":total,
      "invested_value_krw":invested,"financial_assets_reconciled_krw":round(cash)+invested,
      "debt_krw":int(g.get("debt_krw",0)),"positions":positions,
      "initialization":{"method":"seeded_synthetic_portfolio","seed":seed_for(g["guest_id"]),
        "assumed_fx_krw_per_usd":1450,"reference_prices_are_not_live_quotes":True},
      "ledger_version":"atlas_asset_ledger_v1","synthetic":True}
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    guests=[]
    for p in sorted(GUESTS.glob("guests_*.jsonl")):
        guests += [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    guests.sort(key=lambda x:x["guest_id"])
    ids=[g["guest_id"] for g in guests]
    assert len(guests)==10000 and len(set(ids))==10000, f"Expected 10,000 unique guests, got {len(guests)}"
    for shard in range(10):
        subset=guests[shard*1000:(shard+1)*1000]
        path=OUT/f"asset_ledger_{shard+1:02d}.jsonl"
        with path.open("w",encoding="utf-8") as f:
            for g in subset: f.write(json.dumps(build(g),ensure_ascii=False,separators=(",",":"))+"\\n")
    print(json.dumps({"guests":len(guests),"shards":10,"records_per_shard":1000,
      "unique_ids":len(set(ids)),"output":str(OUT),"synthetic":True},ensure_ascii=False))
if __name__=="__main__": main()
