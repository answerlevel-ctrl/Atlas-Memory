#!/usr/bin/env python3
"""Build a human-readable company catalog from the listed-equity universe.

Curated business descriptions are preserved from the existing catalog. News
signals are refreshed conservatively and never promoted to verified business
descriptions just because a headline contains a theme keyword.
"""
from __future__ import annotations
import csv, json, re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UNIVERSE = ROOT / "data/news_guests/korea_listed_equities.csv"
NEWS = ROOT / "data/company_profiles/news_profiles.jsonl"
CATALOG = ROOT / "data/company_profiles/company_catalog.csv"

FIELDS = [
    "market", "ticker", "company_name", "what_it_makes", "what_it_sells",
    "business_theme", "news_theme_signal", "profile_status", "evidence_count",
    "publishers", "latest_news_titles", "knowledge_source", "confidence",
    "last_refreshed"
]
THEMES = [
    ("AI/데이터센터", re.compile(r"AI|인공지능|GPU|데이터센터|클라우드", re.I)),
    ("반도체", re.compile(r"반도체|HBM|메모리|파운드리|웨이퍼", re.I)),
    ("2차전지/전기차", re.compile(r"배터리|이차전지|2차전지|전기차|양극재|음극재", re.I)),
    ("로봇/자동화", re.compile(r"로봇|휴머노이드|자동화", re.I)),
    ("방산/우주", re.compile(r"방산|미사일|우주|항공", re.I)),
    ("바이오/제약", re.compile(r"바이오|제약|신약|임상|의약품", re.I)),
    ("전력/에너지", re.compile(r"전력|변압기|원전|에너지|수소", re.I)),
    ("조선/해운", re.compile(r"조선|선박|LNG|해운", re.I)),
]

def read_csv(path):
    if not path.exists():
        return {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {r["ticker"]: r for r in csv.DictReader(f)}

def main():
    old = read_csv(CATALOG)
    with UNIVERSE.open(encoding="utf-8-sig", newline="") as f:
        universe = list(csv.DictReader(f))
    profiles = {}
    if NEWS.exists():
        for line in NEWS.read_text(encoding="utf-8").splitlines():
            if line.strip():
                p = json.loads(line)
                profiles[p["ticker"]] = p

    now = datetime.now(timezone.utc).isoformat()
    rows = []
    for c in universe:
        prior = old.get(c["ticker"], {})
        p = profiles.get(c["ticker"], {})
        name = c["name"]
        compact_name = name.replace(" ", "")
        # Keep only evidence whose title or snippet explicitly names this company.
        articles = [
            a for a in p.get("articles", [])
            if compact_name and compact_name in (
                (a.get("title", "") + " " + a.get("snippet", "")).replace(" ", "")
            )
        ]
        articles.sort(key=lambda a: a.get("published_at", ""), reverse=True)
        titles = [a.get("title", "") for a in articles[:6] if a.get("title")]
        evidence_text = " ".join(
            a.get("title", "") + " " + a.get("snippet", "") for a in articles
        )
        signals = [label for label, pattern in THEMES if pattern.search(evidence_text)]
        makes = prior.get("what_it_makes", "")
        sells = prior.get("what_it_sells", "")
        business_theme = prior.get("business_theme", "")
        reviewed = bool(makes and sells and business_theme)
        if reviewed:
            status = "business_reviewed_seed"
            source = prior.get("knowledge_source") or "curated_initial_company_knowledge"
            confidence = prior.get("confidence") or "medium"
        elif articles:
            status = "news_only_business_unverified"
            source = "Google News RSS headlines/snippets"
            confidence = "unverified"
        else:
            status = "identity_only_unresearched"
            source = "KRX/DART listed-equity crosswalk"
            confidence = "unverified"
        publishers = len({a.get("publisher") for a in articles if a.get("publisher")})
        rows.append({
            "market": c["market"], "ticker": c["ticker"], "company_name": name,
            "what_it_makes": makes, "what_it_sells": sells,
            "business_theme": business_theme, "news_theme_signal": ";".join(signals),
            "profile_status": status, "evidence_count": len(articles),
            "publishers": publishers, "latest_news_titles": " | ".join(titles),
            "knowledge_source": source, "confidence": confidence, "last_refreshed": now
        })
    CATALOG.parent.mkdir(parents=True, exist_ok=True)
    with CATALOG.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    counts = {}
    for r in rows:
        counts[r["profile_status"]] = counts.get(r["profile_status"], 0) + 1
    print(json.dumps({"catalog_rows": len(rows), "status_counts": counts,
                      "last_refreshed": now}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
