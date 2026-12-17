"""Atlas Open World v2: persistent spatial multi-agent life simulation.

Synthetic people only. All generated actions, descriptions and records are fictional.
Standard library only; SQLite persistence; event-driven scheduling and sparse social graph.
"""
from __future__ import annotations
import argparse, hashlib, json, random, sqlite3
from pathlib import Path

SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
CREATE TABLE IF NOT EXISTS world (
 id INTEGER PRIMARY KEY CHECK(id=1), tick INTEGER NOT NULL, world_seed INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS places (
 place_id TEXT PRIMARY KEY, district TEXT NOT NULL, kind TEXT NOT NULL,
 name TEXT NOT NULL, x INTEGER NOT NULL, y INTEGER NOT NULL, capacity INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_places_district_kind ON places(district,kind);
CREATE TABLE IF NOT EXISTS agents (
 guest_id TEXT PRIMARY KEY, traits TEXT NOT NULL, state TEXT NOT NULL,
 next_tick INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_agents_due ON agents(next_tick);
CREATE INDEX IF NOT EXISTS idx_agents_location ON agents(json_extract(state,'$.location'));
CREATE TABLE IF NOT EXISTS households (
 household_id TEXT PRIMARY KEY, home_place TEXT NOT NULL, members TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ties (
 guest_a TEXT NOT NULL, guest_b TEXT NOT NULL, strength REAL NOT NULL,
 kind TEXT NOT NULL, PRIMARY KEY(guest_a,guest_b)
);
CREATE TABLE IF NOT EXISTS events (
 event_id INTEGER PRIMARY KEY AUTOINCREMENT, tick INTEGER NOT NULL,
 guest_id TEXT, kind TEXT NOT NULL, payload TEXT NOT NULL,
 simulated INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_events_tick ON events(tick);
CREATE INDEX IF NOT EXISTS idx_events_guest_tick ON events(guest_id,tick);
CREATE TABLE IF NOT EXISTS transactions (
 tx_id INTEGER PRIMARY KEY AUTOINCREMENT, tick INTEGER NOT NULL,
 buyer TEXT NOT NULL, seller TEXT NOT NULL, amount INTEGER NOT NULL,
 category TEXT NOT NULL, simulated INTEGER NOT NULL DEFAULT 1
);
"""

DISTRICTS = ["중심상업지구","주거지구","대학가","산업지구","외곽주거지","구도심"]
PLACE_TYPES = {
 "주거": ["해오름아파트","강변빌라","푸른마을주택"],
 "직장": ["한빛테크","새길물류","도시서비스센터"],
 "학교": ["시립대학교","동네배움터"],
 "식당": ["골목식당","한끼백반","시장국수"],
 "상점": ["늘봄마트","동네편의점","생활상회"],
 "공원": ["시민공원","작은숲"],
 "문화": ["동네도서관","생활문화센터","작은영화관"],
 "의료": ["푸른의원","시민병원"],
}
OCCUPATION_PLACE = {"학생":"학교","공공부문":"직장","자영업":"직장","비정규직":"직장",
                    "프리랜서":"문화","전문직":"직장","구직·휴직":"문화","은퇴":"공원"}

def validate_place_configuration(place_types=PLACE_TYPES, occupation_place=OCCUPATION_PLACE):
    """Validate that every configured occupation resolves to a usable place kind."""
    if not place_types:
        raise ValueError("Place types must not be empty")
    for kind, names in place_types.items():
        if not names or len(names) != len(set(names)):
            raise ValueError(f"Place kind {kind!r} has empty or duplicate places")
    for occupation, kind in occupation_place.items():
        if kind not in place_types:
            raise ValueError(f"Occupation {occupation!r} references unknown place kind {kind!r}")
    return True

def seeded(*parts):
    raw="|".join(map(str,parts)).encode()
    return random.Random(int.from_bytes(hashlib.sha256(raw).digest()[:8],"big"))

def load_guests(root):
    for path in sorted(root.glob("guests_*.jsonl")):
        with path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    p=json.loads(line)
                    if p.get("synthetic") is True: yield p

def connect(path):
    validate_place_configuration()
    db=sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db

def log(db,tick,gid,kind,payload):
    db.execute("INSERT INTO events(tick,guest_id,kind,payload,simulated) VALUES(?,?,?,?,1)",
               (tick,gid,kind,json.dumps(payload,ensure_ascii=False,sort_keys=True)))

def create_city(db):
    if db.execute("SELECT COUNT(*) FROM places").fetchone()[0]: return
    for di,district in enumerate(DISTRICTS):
        for j,(kind,names) in enumerate(PLACE_TYPES.items()):
            for k,name in enumerate(names):
                pid=f"P-{di:02d}-{j:02d}-{k:02d}"
                x=di*100+12+j*7+k*2; y=di*40+10+j*5+k*3
                db.execute("INSERT INTO places VALUES(?,?,?,?,?,?,?)",
                           (pid,district,kind,name,x,y,120 if kind=="주거" else 80))
    db.commit()

def place_for(db,district,kind,seed):
    rows=db.execute("SELECT place_id FROM places WHERE district=? AND kind=? ORDER BY place_id",
                    (district,kind)).fetchall()
    if not rows:
        rows=db.execute("SELECT place_id FROM places WHERE kind=? ORDER BY place_id",(kind,)).fetchall()
    return rows[seed.randrange(len(rows))][0]

def make_appearance(r, age=None, gender_presentation=None):
    age = max(18, min(85, int(age or 30)))
    presentation = gender_presentation or r.choice(["여성적 표현","중성적 표현","남성적 표현"])
    if presentation == "여성적 표현":
        hair = r.choice(["긴 생머리","어깨 길이의 검은 머리","단정한 단발","갈색 웨이브","짧은 레이어드 컷","자연스러운 곱슬"])
    elif presentation == "남성적 표현":
        hair = r.choice(["짧은 검은 머리","짧은 레이어드 컷","자연스러운 곱슬","가르마가 있는 단정한 머리","어깨 길이의 머리"])
    else:
        hair = r.choice(["짧은 레이어드 컷","어깨 길이의 검은 머리","자연스러운 곱슬","단정한 단발","가르마가 있는 단정한 머리"])
    if age < 30:
        style = r.choice(["캠퍼스 캐주얼","스트리트 캐주얼","미니멀 캐주얼","후드·데님 중심의 편한 옷차림","초년생다운 실용복"])
    elif age < 45:
        style = r.choice(["단정한 캐주얼","셔츠와 슬랙스","출근용 캐주얼","편안한 니트","실용적인 오피스룩"])
    elif age < 60:
        style = r.choice(["차분한 일상복","단정한 셔츠와 재킷","생활형 오피스룩","실용적인 외출복","편안한 니트"])
    else:
        style = r.choice(["편안하고 단정한 일상복","가벼운 재킷과 셔츠","실용적인 외출복","차분한 니트","단정한 생활복"])
    hair_color = (r.choice(["자연 흑발","짙은 갈색","부드러운 흑갈색"])
                  if age < 45 else
                  r.choice(["자연 흑발","짙은 갈색","흑갈색에 흰머리가 조금 섞임","부분적인 새치"]))
    return {
      "presentation": presentation,
      "face_shape": r.choice(["타원형","둥근형","계란형","각진형","긴 얼굴형","하트형"]),
      "eyes": r.choice(["가늘고 긴 눈매","둥근 눈매","쌍꺼풀이 얕은 눈","선명한 쌍꺼풀","살짝 처진 눈꼬리","올라간 눈꼬리"]),
      "eyebrows": r.choice(["자연스러운 일자 눈썹","완만한 아치형 눈썹","짙고 뚜렷한 눈썹","가늘고 정돈된 눈썹"]),
      "nose": r.choice(["곧은 콧대","부드러운 콧대","작고 둥근 코끝","또렷한 코끝","낮고 자연스러운 콧대"]),
      "lips": r.choice(["얇은 입술","도톰한 입술","선이 또렷한 입술","자연스러운 입매"]),
      "skin_tone": r.choice(["밝은 피부톤","중간 피부톤","따뜻한 피부톤","올리브빛 피부톤"]),
      "hair": hair,
      "hair_color": hair_color,
      "body_build": r.choice(["마른 체형","보통 체형","탄탄한 체형","둥근 체형","큰 체격"]),
      "height_band": r.choice(["작은 키","평균 키","큰 키"]),
      "style": style,
      "impression": r.choice(["차분한 인상","밝은 인상","지적인 분위기","부드러운 분위기","개성 있는 분위기","도회적인 인상"]),
      "distinctive_feature": r.choice(["왼쪽 볼의 작은 점","웃을 때 생기는 보조개","살짝 비대칭인 눈썹","웃을 때 접히는 눈가","목소리와 어울리는 단정한 표정","눈에 띄지 않는 특징"]),
      "grooming": r.randint(55,95), "aesthetic_index": r.randint(35,90),
      "age_at_creation": age,
      "age_cohort": ("young" if age < 30 else "adult" if age < 45 else "mid" if age < 60 else "senior"),
      "provenance": "synthetic_generated"
    }

def initialize(db,guests,seed=20261218):
    guests=list(guests)
    roster={p["guest_id"]:p for p in guests}
    create_city(db)
    if db.execute("SELECT COUNT(*) FROM world").fetchone()[0]==0:
        db.execute("INSERT INTO world VALUES(1,0,?)",(seed,))
    existing=db.execute("SELECT COUNT(*) FROM agents").fetchone()[0]
    if existing:
        # Upgrade older worlds in place: enrich incomplete appearances without
        # changing an agent's mood, location, relationships, finances, or identity.
        required_appearance={"face_shape","eyes","eyebrows","nose","lips","skin_tone",
                             "body_build","height_band","distinctive_feature","age_cohort"}
        rows=db.execute("SELECT guest_id,traits,state FROM agents").fetchall()
        for gid,traits_raw,state_raw in rows:
            p=json.loads(traits_raw); st=json.loads(state_raw)
            roster_person=roster.get(gid,{})
            for key in ("display_name","age","gender_presentation","name_generation","name_provenance","model_version"):
                if key in roster_person: p[key]=roster_person[key]
            appearance=st.get("appearance",{})
            expected_presentation=p.get("gender_presentation")
            if (not required_appearance.issubset(appearance) or appearance.get("presentation") != expected_presentation or appearance.get("age_at_creation") != p.get("age")
                or appearance.get("age_cohort") != ("young" if int(p.get("age",30)) < 30 else "adult" if int(p.get("age",30)) < 45 else "mid" if int(p.get("age",30)) < 60 else "senior")):
                appearance_rng=seeded(seed,gid,"appearance-v3")
                st["appearance"]=make_appearance(appearance_rng,p.get("age"),expected_presentation)
            db.execute("UPDATE agents SET traits=?,state=? WHERE guest_id=?",
                       (json.dumps(p,ensure_ascii=False),json.dumps(st,ensure_ascii=False),gid))
        db.commit()
        return existing
    by_region={}
    for p in guests: by_region.setdefault(p.get("region","중소도시"),[]).append(p)
    household_counter=0
    for region,people in by_region.items():
        district= DISTRICTS[seeded(seed,region).randrange(len(DISTRICTS))]
        for i,p in enumerate(people):
            gid=p["guest_id"]; r=seeded(seed,gid)
            home=place_for(db,district,"주거",r)
            occupation=p.get("occupation","기타")
            work_kind=OCCUPATION_PLACE.get(occupation,"직장")
            work=place_for(db,district,work_kind,r)
            x,y=db.execute("SELECT x,y FROM places WHERE place_id=?",(home,)).fetchone()
            state={
              "home":home,"work":work,"location":home,"x":x,"y":y,
              "cash":int(p.get("financial_assets_krw",0)*0.35),
              "assets":int(p.get("financial_assets_krw",0)),
              "debt":int(p.get("debt_krw",0)),
              "mood":r.randint(40,75),"stress":int(p.get("debt_stress",25)),
              "energy":r.randint(55,95),"hunger":r.randint(5,35),
              "social_need":r.randint(25,70),"goal":r.choice(["저축하기","건강관리","관계유지","경력개발","여가즐기기"]),
              "appearance":make_appearance(r,p.get("age"),p.get("gender_presentation")),"relationships":[],
              "schedule":{"work_start":9,"work_end":18,"sleep_start":23},
              "inventory":["휴대전화","지갑"],"last_action":"집에서 하루 시작",
              "last_meal":None,"simulated":True
            }
            db.execute("INSERT INTO agents VALUES(?,?,?,?)",
                       (gid,json.dumps(p,ensure_ascii=False),json.dumps(state,ensure_ascii=False),0))
        # Household groups of 2-4 within a region; membership is fictional.
        for start in range(0,len(people),3):
            group=people[start:start+3]
            if not group: continue
            household_counter+=1
            hid=f"H-{household_counter:05d}"
            home=place_for(db,district,"주거",seeded(seed,hid))
            member_ids=[x["guest_id"] for x in group]
            db.execute("INSERT INTO households VALUES(?,?,?)",
                       (hid,home,json.dumps(member_ids)))
            for member_id in member_ids:
                row=db.execute("SELECT state FROM agents WHERE guest_id=?",(member_id,)).fetchone()
                st=json.loads(row[0])
                hx,hy=db.execute("SELECT x,y FROM places WHERE place_id=?",(home,)).fetchone()
                st.update({"home":home,"location":home,"x":hx,"y":hy})
                db.execute("UPDATE agents SET state=? WHERE guest_id=?",
                           (json.dumps(st,ensure_ascii=False),member_id))
    # Sparse local social graph: O(N*k), never all-pairs.
    for region,people in by_region.items():
        ids=[p["guest_id"] for p in people]
        for i,gid in enumerate(ids):
            for off in (1,2,3):
                if len(ids)>off:
                    a,b=sorted((gid,ids[(i+off)%len(ids)]))
                    db.execute("INSERT OR IGNORE INTO ties VALUES(?,?,?,?)",
                               (a,b,round(0.25+off*0.12,2),"지역생활권"))
    db.commit()
    return len(guests)

def current_tick(db):
    return db.execute("SELECT tick FROM world WHERE id=1").fetchone()[0]

def nearest_place(db, district, kind, x, y):
    rows=db.execute("SELECT place_id,x,y FROM places WHERE district=? AND kind=?",(district,kind)).fetchall()
    if not rows: rows=db.execute("SELECT place_id,x,y FROM places WHERE kind=?",(kind,)).fetchall()
    return min(rows,key=lambda p:abs(p[1]-x)+abs(p[2]-y))

def choose_action(p,s,hour,r):
    occ=p.get("occupation","기타")
    if hour>=23 or hour<6: return "sleep"
    if 9<=hour<18 and occ not in ("은퇴","구직·휴직","학생"): return "work"
    if 9<=hour<16 and occ=="학생": return "study"
    if s["hunger"]>65: return "eat"
    if s["social_need"]>78 and r.random()<0.6: return "socialize"
    if hour in (7,8): return "commute"
    if hour in (18,19): return "go_home"
    return r.choice(["shop","leisure","go_home","work" if occ not in ("은퇴","구직·휴직") else "leisure"])

def step_agent(db,row,tick):
    gid,traits_raw,state_raw=row
    p=json.loads(traits_raw); s=json.loads(state_raw)
    day,hour=divmod(tick,24); r=seeded(gid,day,hour)
    loc=s["location"]
    place=db.execute("SELECT district,kind,x,y FROM places WHERE place_id=?",(loc,)).fetchone()
    district,kind,x,y=place
    action=choose_action(p,s,hour,r)
    if 18<=hour<23 and loc!=s["home"]: action="go_home"
    if action=="sleep":
        s["energy"]=min(100,s["energy"]+r.randint(8,16)); s["hunger"]=min(100,s["hunger"]+r.randint(2,5))
        s["last_action"]="잠자기"
    elif action=="work":
        if loc!=s["work"]:
            tx,ty=db.execute("SELECT x,y FROM places WHERE place_id=?",(s["work"],)).fetchone()
            nx=x+(1 if tx>x else -1 if tx<x else 0); ny=y+(1 if ty>y else -1 if ty<y else 0)
            s["x"],s["y"]=nx,ny
            if (nx,ny)==(tx,ty): s["location"]=s["work"]
            s["last_action"]="직장으로 이동"
        else:
            s["cash"]+=int(p.get("annual_income_krw",0)/365/8)
            s["energy"]=max(0,s["energy"]-r.randint(4,9)); s["stress"]=min(100,s["stress"]+r.randint(0,2))
            s["last_action"]="일하기"
    elif action=="study":
        if loc!=s["work"]:
            tx,ty=db.execute("SELECT x,y FROM places WHERE place_id=?",(s["work"],)).fetchone()
            nx=x+(1 if tx>x else -1 if tx<x else 0); ny=y+(1 if ty>y else -1 if ty<y else 0)
            s["x"],s["y"]=nx,ny
            if (nx,ny)==(tx,ty): s["location"]=s["work"]
            s["last_action"]="학교로 이동"
        else:
            s["energy"]=max(0,s["energy"]-5); s["last_action"]="공부하기"
    elif action=="eat":
        cost=r.choice([7000,8500,11000,13000])
        if s["cash"]>=cost:
            s["cash"]-=cost
            seller="WORLD-FOOD"
            db.execute("INSERT INTO transactions(tick,buyer,seller,amount,category) VALUES(?,?,?,?,?)",
                       (tick,gid,seller,cost,"식사"))
        s["hunger"]=max(0,s["hunger"]-r.randint(45,70))
        s["last_meal"]={"day":day,"hour":hour,"place":loc,"simulated":True}
        s["last_action"]="식사하기"
    elif action=="socialize":
        ties=db.execute("SELECT guest_b,strength FROM ties WHERE guest_a=? UNION ALL SELECT guest_a,strength FROM ties WHERE guest_b=?",(gid,gid)).fetchall()
        if ties:
            other,strength=r.choice(ties)
            s["relationships"].append({"guest_id":other,"strength":strength})
            s["relationships"]=s["relationships"][-10:]
            s["social_need"]=max(0,s["social_need"]-r.randint(15,35))
            log(db,tick,gid,"conversation",{"with":other,"topic":r.choice(["일상","일","경제","취미"]),"simulated":True})
        s["last_action"]="이웃과 교류하기"
    elif action in ("commute","go_home","shop","leisure"):
        target=s["home"] if action=="go_home" else s["work"] if action=="commute" else None
        if action=="shop": target=nearest_place(db,district,"상점",x,y)[0]
        if action=="leisure": target=nearest_place(db,district,r.choice(["공원","문화"]),x,y)[0]
        if target:
            tx,ty=db.execute("SELECT x,y FROM places WHERE place_id=?",(target,)).fetchone()
            nx=x+(1 if tx>x else -1 if tx<x else 0); ny=y+(1 if ty>y else -1 if ty<y else 0)
            s["x"],s["y"]=nx,ny
            if (nx,ny)==(tx,ty): s["location"]=target
            s["energy"]=max(0,s["energy"]-2)
        s["last_action"]={"commute":"이동하기","go_home":"귀가하기","shop":"장보기","leisure":"여가활동"}[action]
    s["hunger"]=min(100,s["hunger"]+r.randint(1,4))
    s["social_need"]=min(100,s["social_need"]+r.randint(0,3))
    s["mood"]=max(0,min(100,s["mood"]+r.randint(-2,2)-(1 if s["stress"]>80 else 0)))
    s["next_tick"]=tick+r.randint(1,4)
    db.execute("UPDATE agents SET state=?,next_tick=? WHERE guest_id=?",
               (json.dumps(s,ensure_ascii=False),s["next_tick"],gid))
    log(db,tick,gid,"action",{"action":s["last_action"],"location":s["location"],"simulated":True})

def advance(db,hours,batch=500):
    end=current_tick(db)+hours
    processed=0
    while True:
        tick=current_tick(db)
        if tick>=end: break
        db.execute("UPDATE world SET tick=? WHERE id=1",(tick+1,))
        due=db.execute("SELECT guest_id,traits,state FROM agents WHERE next_tick<=? LIMIT ?",
                       (tick+1,batch)).fetchall()
        for row in due: step_agent(db,row,tick+1)
        processed+=len(due)
        if tick%24==0: db.commit()
    db.commit()
    return {"world_tick":end,"hours_advanced":hours,"agent_actions":processed}

def inspect_guest(db,gid):
    row=db.execute("SELECT traits,state,next_tick FROM agents WHERE guest_id=?",(gid,)).fetchone()
    if not row: return None
    p,s=json.loads(row[0]),json.loads(row[1])
    return {"guest_id":gid,"traits":p,"state":s,"next_tick":row[2],
            "recent_events":[{"tick":t,"kind":k,"payload":json.loads(v)} for t,k,v in
             db.execute("SELECT tick,kind,payload FROM events WHERE guest_id=? ORDER BY tick DESC LIMIT 12",(gid,))]}

def report(db):
    n=db.execute("SELECT COUNT(*) FROM agents").fetchone()[0]
    return {"agents":n,"places":db.execute("SELECT COUNT(*) FROM places").fetchone()[0],
      "households":db.execute("SELECT COUNT(*) FROM households").fetchone()[0],
      "social_ties":db.execute("SELECT COUNT(*) FROM ties").fetchone()[0],
      "events":db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
      "transactions":db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0],
      "world_tick":current_tick(db)}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--guests",type=Path,required=True)
    ap.add_argument("--db",type=Path,default=Path("atlas_open_world.sqlite"))
    ap.add_argument("--hours",type=int,default=24)
    ap.add_argument("--guest")
    ap.add_argument("--report",action="store_true")
    args=ap.parse_args()
    db=connect(args.db); initialize(db,load_guests(args.guests))
    if args.guest:
        print(json.dumps(inspect_guest(db,args.guest),ensure_ascii=False,indent=2))
    else:
        print(json.dumps(advance(db,args.hours),ensure_ascii=False))
        if args.report: print(json.dumps(report(db),ensure_ascii=False,indent=2))
    db.close()

if __name__=="__main__": main()
