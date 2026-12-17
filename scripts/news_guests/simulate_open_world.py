#!/usr/bin/env python3
"""Text-only open-world society for 10,000 synthetic news guests.

Agents move through a persistent, graph-based town, work, consume, socialize,
encounter media and gradually learn verified facts about listed companies.
Unknown company facts remain unknown; this simulator never invents businesses.
"""
from __future__ import annotations
import argparse, csv, json, random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUEST_DIR = ROOT / "data" / "news_guests"
DEFAULT_UNIVERSE = ROOT / "reports" / "news_simulation"

WORLD = {
    "주거지": ["직장지구", "상업지구", "교통허브"],
    "직장지구": ["주거지", "상업지구", "금융가", "교통허브"],
    "상업지구": ["주거지", "직장지구", "광장", "교통허브"],
    "금융가": ["직장지구", "광장", "도서관", "온라인광장"],
    "도서관": ["금융가", "광장", "온라인광장"],
    "광장": ["상업지구", "금융가", "도서관", "온라인광장"],
    "온라인광장": ["금융가", "도서관", "광장"],
    "교통허브": ["주거지", "직장지구", "상업지구"],
}
MEDIA_NODES = {"광장", "도서관", "온라인광장", "금융가"}

def load_guests(data_dir=GUEST_DIR):
    guests=[]
    for path in sorted(Path(data_dir).glob("guests_*.jsonl")):
        with path.open(encoding="utf-8") as f:
            guests.extend(json.loads(line) for line in f if line.strip())
    if len(guests) != 10000 or len({g["guest_id"] for g in guests}) != 10000:
        raise ValueError(f"Expected 10,000 unique guests, got {len(guests)}")
    return guests

def load_universe(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rows=list(csv.DictReader(f))
    if not rows: raise ValueError("The listed-company universe is empty")
    keys={(x["market"],x["ticker"]) for x in rows}
    if len(keys)!=len(rows): raise ValueError("Duplicate market/ticker in company universe")
    return rows

def load_profiles(path):
    profiles={}
    if not path or not Path(path).exists(): return profiles
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            p=json.loads(line)
            if p.get("verification_status") not in {"verified", "news_evidenced"}: continue
            if not p.get("source_url") or not p.get("as_of"): continue
            if not p.get("business_description"): continue
            if p.get("verification_status") == "news_evidenced" and int(p.get("evidence_count", 0)) < 1: continue
            profiles[(p["market"],p["ticker"])]=p
    return profiles

def initial_state(g, rng):
    region=g.get("region","중소도시")
    home={"수도권":"주거지","중소도시":"상업지구","농어촌":"주거지"}.get(region,"주거지")
    return {"guest_id":g["guest_id"],"day":0,"location":home,"wallet_krw":0,
            "energy":rng.randint(55,100),"mood":rng.randint(35,75),
            "social_ties":0,"knowledge":{},"daily_life":"입주"}

def learn(state, company, profile, day, rng, source):
    key=company["market"]+":"+company["ticker"]
    record=state["knowledge"].setdefault(key,{"market":company["market"],"ticker":company["ticker"],
        "name":company["name"],"awareness":0,"understanding":0,"facts":[],"last_seen_day":0,
        "confidence":0,"source_types":[],"business_excerpt":"","profile_source_url":"","profile_source_urls":[],"profile_as_of":""})
    record["awareness"]=min(100,record["awareness"]+rng.randint(8,22))
    record["last_seen_day"]=day
    if source not in record["source_types"]: record["source_types"].append(source)
    if profile:
        news_eligible = profile.get("verification_status") != "news_evidenced" or profile.get("understanding_eligible", False)
        if news_eligible:
            record["understanding"]=min(100,record["understanding"]+rng.randint(12,28))
        for fact in profile.get("key_facts",[]):
            if fact not in record["facts"]: record["facts"].append(fact)
        # Give residents a traceable fragment of the actual filing, not an invented summary.
        if not record["business_excerpt"]:
            record["business_excerpt"]=profile.get("business_description","")[:700]
            record["profile_source_url"]=profile.get("source_url","")
            record["profile_source_urls"]=profile.get("source_urls",[profile.get("source_url","")])
            record["profile_as_of"]=profile.get("as_of","")
        record["confidence"]=min(100,record["confidence"]+rng.randint(5,15))
    # No profile means the person knows the listed name/ticker, not what the firm does.
    return record

def simulate(guests, universe, profiles, event, days=30, seed=20261217):
    rng=random.Random(seed)
    by_market=defaultdict(list)
    by_sector=defaultdict(list)
    by_ticker={}
    for company in universe:
        by_market[company["market"]].append(company)
        by_ticker[company["ticker"]]=company
        if company.get("sector"): by_sector[company["sector"]].append(company)
    states={g["guest_id"]:initial_state(g,rng) for g in guests}
    guest_by_id={g["guest_id"]:g for g in guests}
    mentions=set(event.get("company_mentions",[]))
    if not mentions:
        # Headlines without ticker tags are not silently mapped to companies.
        mentions=set()
    exposure_counts=Counter()
    actions=Counter()
    for day in range(1,days+1):
        for gid,state in states.items():
            g=guest_by_id[gid]
            state["day"]=day
            state["energy"]=min(100,state["energy"]+rng.randint(3,9))
            state["mood"]=max(0,min(100,state["mood"]+rng.randint(-5,5)))
            if state["location"] in {"주거지","상업지구"} and rng.random()<.72:
                state["wallet_krw"] += max(0,int(float(g.get("annual_income_krw",0))/365*.18))
            literacy=float(g.get("financial_literacy",50))/100
            attention=float(g.get("news_attention",50))/100
            interests=set(g.get("news_interests",[]))
            roll=rng.random()
            if roll < .34:
                target=rng.choice(["직장지구","상업지구","주거지"])
                state["daily_life"]="근무·생계"
            elif roll < .51:
                target=rng.choice(["상업지구","광장"])
                state["daily_life"]="소비·휴식"
            elif roll < .70:
                target=rng.choice(["도서관","온라인광장","금융가"])
                state["daily_life"]="정보 탐색"
            elif roll < .84:
                target=rng.choice(["광장","상업지구","온라인광장"])
                state["daily_life"]="사람들과 대화"
                state["social_ties"] += int(rng.random()<.3)
            else:
                target=rng.choice(WORLD[state["location"]])
                state["daily_life"]="이동·관망"
            if target not in WORLD[state["location"]]:
                # Open-world travel is path constrained; one edge per daily tick.
                target=rng.choice(WORLD[state["location"]])
            state["location"]=target
            actions[state["daily_life"]]+=1
            if target not in MEDIA_NODES: continue
            if rng.random() > min(.95,.12+.62*attention+.20*literacy): continue
            # Pre-indexed lookup avoids scanning several thousand listings for
            # every media exposure (10k residents x 30 days).
            pool=[]
            for sector in interests: pool.extend(by_sector.get(sector,[]))
            if mentions:
                pool.extend(by_ticker[t] for t in mentions if t in by_ticker and (by_ticker[t]["market"],by_ticker[t]["ticker"]) in profiles)
            # A resident can only learn a company through an actual news-evidence profile.
            pool=[c for c in pool if (c["market"],c["ticker"]) in profiles]
            if not pool:
                pool=list(profiles.values())
                if not pool: continue
                company_profile=rng.choice(pool)
                company=by_ticker.get(company_profile["ticker"])
                if not company: continue
            else:
                company=rng.choice(pool)
            profile=profiles.get((company["market"],company["ticker"]))
            source="뉴스" if target in {"광장","온라인광장"} else "조사·대화"
            learn(state,company,profile,day,rng,source)
            exposure_counts[(company["market"],company["ticker"])]+=1
    agent_rows=[]
    knowledge_rows=[]
    for gid,state in states.items():
        g=guest_by_id[gid]
        known=list(state["knowledge"].values())
        understood=[x for x in known if x["understanding"]>0]
        agent_rows.append({"guest_id":gid,"region":g.get("region"),"occupation":g.get("occupation"),
            "days_simulated":days,"final_location":state["location"],"daily_life_last":state["daily_life"],
            "wallet_krw_simulated":state["wallet_krw"],"social_ties_simulated":state["social_ties"],
            "companies_recognized":len(known),"companies_understood":len(understood),
            "knowledge_level":"초보" if not understood else "탐색자" if len(understood)<4 else "숙련 탐구자",
            "synthetic":True})
        for k in known:
            knowledge_rows.append({"guest_id":gid,**k})
    summary={"world":"atlas_text_open_world_v1","seed":seed,"days":days,
        "population":len(guests),"universe_companies":len(universe),
        "verified_company_profiles":len(profiles),"agent_company_knowledge_rows":len(knowledge_rows),
        "agents_with_company_awareness":sum(bool(s["knowledge"]) for s in states.values()),
        "agents_understanding_at_least_one_company":sum(any(x["understanding"]>0 for x in s["knowledge"].values()) for s in states.values()),
        "company_exposures":sum(exposure_counts.values()),
        "most_encountered_companies":[{"market":m,"ticker":t,"encounters":n} for (m,t),n in exposure_counts.most_common(30)],
        "daily_actions":dict(actions),
        "rules":["Agents occupy a connected text-only world and move one map edge per tick.",
            "Work, consumption, rest, travel, information search and socializing compete for time.",
            "Company awareness and business understanding are separate variables.",
            "News-evidenced company profiles teach awareness; at least two articles are required before business understanding increases.",
            "Unprofiled companies are not assigned invented products, industries or financials; news evidence is linked to article URLs.",
            "Investment orders are not placed in this world version; knowledge and social behavior are built first."]}
    return agent_rows,knowledge_rows,summary

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--universe",required=True,type=Path)
    ap.add_argument("--profiles",default=ROOT/"data"/"company_profiles"/"news_profiles.jsonl",type=Path)
    ap.add_argument("--event",default=None,type=Path)
    ap.add_argument("--days",type=int,default=30)
    ap.add_argument("--seed",type=int,default=20261217)
    ap.add_argument("--output",type=Path,default=ROOT/"reports"/"open_world")
    a=ap.parse_args()
    if a.days<1 or a.days>365: raise ValueError("days must be between 1 and 365")
    guests=load_guests(); universe=load_universe(a.universe); profiles=load_profiles(a.profiles)
    event=json.loads(a.event.read_text(encoding="utf-8")) if a.event else {}
    agents,knowledge,summary=simulate(guests,universe,profiles,event,a.days,a.seed)
    a.output.mkdir(parents=True,exist_ok=True)
    with (a.output/"open_world_agents.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=list(agents[0])); w.writeheader(); w.writerows(agents)
    with (a.output/"open_world_company_knowledge.csv").open("w",newline="",encoding="utf-8-sig") as f:
        fields=["guest_id","market","ticker","name","awareness","understanding","facts","business_excerpt","profile_source_url","profile_source_urls","profile_as_of","last_seen_day","confidence","source_types"]
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for x in knowledge:
            x=dict(x); x["facts"]=" | ".join(x["facts"]); x["source_types"]=" | ".join(x["source_types"]); x["profile_source_urls"]=" | ".join(x.get("profile_source_urls",[])); w.writerow(x)
    (a.output/"open_world_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
