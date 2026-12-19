import argparse
import random

from sqlalchemy import func, select

from .database import Base, SessionLocal, engine
from .models import Citizen
from .prototype_models import Business, BusinessSupplyLink, CitizenProfile, CitizenTie, Household

FAMILY = ["김", "이", "박", "최", "정", "강", "조", "윤", "장", "임", "한", "오", "서", "신", "권"]
GIVEN = ["민준", "서연", "도윤", "지우", "하준", "서윤", "주원", "하은", "지호", "수빈", "예준", "채원", "시우", "유진", "건우", "다은", "현우", "소율", "준서", "나은"]
OCCUPATIONS = ["제조업", "서비스업", "연구직", "사무직", "운수업", "자영업", "교육직", "의료직", "구직", "학생", "건설업", "공공행정"]
FIELDS = ["물리학", "화학", "생물학", "수학", "컴퓨터과학", "경제학", "재료과학", "의학", "환경과학", "공학"]
SECTORS = ["식품제조", "유통", "운송", "의료", "교육", "건설", "정보서비스", "기계제조", "외식", "공공서비스"]
PERSONALITIES = ["신중하고 관찰력이 좋음", "사교적이고 협상에 능함", "경쟁심이 강하고 성취 지향적", "내향적이며 깊게 몰입함", "충동적이지만 위기 대응이 빠름", "책임감이 강하고 현실적", "호기심이 많고 변화를 선호함"]
GOALS = ["주거 안정", "가족 부양", "사업 확장", "전문성 확보", "경제적 독립", "건강 회복", "지역사회 기여", "새로운 삶의 시작"]
HEALTH = ["양호", "만성질환 관리", "회복 중", "건강 취약"]
MIGRATION = ["정착", "최근 이주", "외지 통근"]
LEGAL = ["정상", "전과기록", "보호관찰", "수감"]


def seed(count: int = 300, seed_value: int = 20261220) -> int:
    if count != 300:
        raise ValueError("the first Atlas prototype is fixed at 300 citizens")
    Base.metadata.create_all(bind=engine)
    rng = random.Random(seed_value)
    with SessionLocal() as session:
        existing = session.scalar(select(func.count()).select_from(Citizen)) or 0
        if existing:
            raise RuntimeError(f"database already contains {existing} citizens; refusing to mix prototype datasets")
        households = []
        for idx in range(100):
            household_type = rng.choices(["1인가구", "2인가구", "3인가구", "4인가구"], [24, 32, 28, 16])[0]
            households.append(Household(
                code=f"HH-{idx + 1:03d}", city="가상도시",
                household_type=household_type,
                monthly_income=0,
                assets=round(rng.lognormvariate(15.2, 0.8), 2),
                debt=round(rng.lognormvariate(14.5, 0.9), 2) if rng.random() < 0.48 else 0,
            ))
        businesses = []
        for idx in range(25):
            revenue = round(rng.uniform(3_000_000, 5_000_000), 2)
            businesses.append(Business(
                code=f"CO-{idx + 1:03d}",
                name=f"{SECTORS[idx % len(SECTORS)]} {idx + 1:02d}",
                sector=SECTORS[idx % len(SECTORS)],
                monthly_revenue=revenue,
                operating_cost=round(revenue * rng.uniform(0.12, 0.22), 2),
                cash_assets=round(rng.uniform(5_000_000, 25_000_000), 2),
                debt=round(rng.uniform(0, 15_000_000), 2),
                is_active=True,
                productivity_index=round(rng.uniform(0.72, 1.38), 3),
                price_index=round(rng.uniform(0.78, 1.32), 3),
                quality_index=round(rng.uniform(0.75, 1.35), 3),
                monthly_capacity=round(rng.uniform(4_000_000, 13_000_000), 2),
                market_share=0.0,
                product_name=f"{SECTORS[idx % len(SECTORS)]} 표준상품 {idx + 1:02d}",
                product_category=SECTORS[idx % len(SECTORS)],
            ))
        session.add_all(households + businesses)
        session.flush()
        supply_links = []
        for idx, buyer in enumerate(businesses):
            supplier = businesses[(idx - 1) % len(businesses)]
            supply_links.append(BusinessSupplyLink(
                supplier_id=supplier.id, buyer_id=buyer.id,
                input_product=f"{supplier.sector} 중간재",
                input_cost_ratio=round(rng.uniform(0.12, 0.28), 3),
                monthly_supply_capacity=round(supplier.monthly_capacity * 0.22, 2),
            ))
        session.add_all(supply_links)

        family_sizes = [1] * 10 + [2] * 10 + [3] * 50 + [4] * 30
        rng.shuffle(family_sizes)
        household_types = {1: "1인가구", 2: "2인가구", 3: "3인가구", 4: "4인가구"}
        for household, size in zip(households, family_sizes):
            household.household_type = household_types[size]
        citizen_rows = []
        for idx in range(count):
            age = max(0, min(90, int(rng.gauss(39, 21))))
            if age < 7:
                occupation = "아동"
            elif age < 19:
                occupation = "학생"
            else:
                occupation = rng.choices(
                    OCCUPATIONS,
                    weights=[15, 17, 7, 14, 7, 9, 5, 5, 8, 5, 4, 4],
                )[0]
            sex = "남성" if rng.random() < 0.5 else "여성"
            income = 0 if occupation in {"아동", "구직", "학생"} else round(max(0, rng.lognormvariate(13.05, 0.42)), 2)
            citizen_rows.append(Citizen(
                id=idx + 1,
                full_name=f"{rng.choice(FAMILY)}{rng.choice(GIVEN)}{idx + 1:03d}",
                sex=sex, age=age, occupation=occupation,
                monthly_income=income,
                assets=round(rng.lognormvariate(15.0, 1.0), 2),
                debt=round(rng.lognormvariate(14.0, 1.0), 2) if rng.random() < 0.55 else 0,
                city="가상도시",
                scientist_field=rng.choice(FIELDS),
                research_participation=(occupation == "연구직"),
                data_origin="synthetic",
            ))
        session.add_all(citizen_rows)
        session.flush()

        profiles = []
        citizen_index = 0
        for household, family_size in zip(households, family_sizes):
            for _ in range(family_size):
                citizen = citizen_rows[citizen_index]
                citizen_index += 1
                employer = None
                if citizen.occupation not in {"아동", "구직", "학생"}:
                    employer = businesses[citizen_index % len(businesses)]
                    household.monthly_income += citizen.monthly_income
                profiles.append(CitizenProfile(
                    citizen_id=citizen.id,
                    household_id=household.id,
                    employer_id=employer.id if employer else None,
                    personality=rng.choice(PERSONALITIES),
                    life_goal=rng.choice(GOALS),
                    health_status=rng.choices(HEALTH, [78, 12, 7, 3])[0],
                    migration_status=rng.choices(MIGRATION, [86, 9, 5])[0],
                    social_role="사업주" if citizen.occupation == "자영업" else "주민",
                    legal_status=rng.choices(LEGAL, [94, 3, 2, 1])[0],
                ))
        session.add_all(profiles)

        # Household-member ties plus a small deterministic network of friends/coworkers.
        ties = {}
        household_members = {}
        employer_members = {}
        for profile in profiles:
            household_members.setdefault(profile.household_id, []).append(profile.citizen_id)
            if profile.employer_id is not None:
                employer_members.setdefault(profile.employer_id, []).append(profile.citizen_id)

        def add_tie(left, right, relation, strength):
            if left == right:
                return
            a, b = sorted((left, right))
            ties.setdefault((a, b), CitizenTie(
                citizen_a_id=a, citizen_b_id=b,
                relationship_type=relation, strength=strength,
            ))

        for members in household_members.values():
            for i, left in enumerate(members):
                for right in members[i + 1:]:
                    add_tie(left, right, "가구원", round(rng.uniform(0.75, 1.0), 2))
        for members in employer_members.values():
            for i, left in enumerate(members):
                if i >= 1:
                    add_tie(left, members[i - 1], "직장동료", round(rng.uniform(0.35, 0.75), 2))
        for citizen in citizen_rows:
            candidates = [other.id for other in citizen_rows if other.id != citizen.id]
            for other_id in rng.sample(candidates, k=rng.randint(1, 3)):
                add_tie(citizen.id, other_id, "친구", round(rng.uniform(0.2, 0.8), 2))
        session.add_all(list(ties.values()))
        session.commit()
        return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=300)
    parser.add_argument("--seed", type=int, default=20261220)
    args = parser.parse_args()
    if args.count != 300:
        parser.error("the first Atlas prototype is fixed at exactly 300 citizens")
    print(f"created {seed(args.count, args.seed)} prototype citizens")
