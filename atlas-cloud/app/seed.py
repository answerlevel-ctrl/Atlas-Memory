import argparse
import random

from sqlalchemy import func, select

from .database import Base, SessionLocal, engine
from .models import Citizen
from .prototype_models import Business, BusinessStory, BusinessSupplyLink, CitizenProfile, CitizenTie, Household

FAMILY = ["김", "이", "박", "최", "정", "강", "조", "윤", "장", "임", "한", "오", "서", "신", "권"]
GIVEN = ["민준", "서연", "도윤", "지우", "하준", "서윤", "주원", "하은", "지호", "수빈", "예준", "채원", "시우", "유진", "건우", "다은", "현우", "소율", "준서", "나은"]
OCCUPATIONS = ["제조업", "서비스업", "연구직", "사무직", "운수업", "자영업", "교육직", "의료직", "구직", "학생", "건설업", "공공행정"]
FIELDS = ["물리학", "화학", "생물학", "수학", "컴퓨터과학", "경제학", "재료과학", "의학", "환경과학", "공학"]
SECTORS = ["식품제조", "유통", "운송", "의료", "교육", "건설", "정보서비스", "기계제조", "외식", "공공서비스"]
COMPANY_NAMES = [
    "새벽곡간", "한결상회", "길벗운송", "온누리의료재단", "배움나무", "다온건설",
    "모자이크데이터", "정밀기공", "골목식탁", "시민시설관리", "들녘식품", "잇다유통",
    "북극성물류", "푸른숨의원", "내일학교", "기반건축", "파수꾼보안기술", "한빛모터스",
    "저녁찬가", "도시순환서비스", "소담제과", "마중물마트", "강변화물", "다정재활센터",
    "열린배움연구소"
]
FOUNDERS = ["윤서진", "박도현", "김해원", "이정민", "최은수", "정태호", "한지수", "오민석", "서유라", "강현우"]
BACKGROUNDS = ["현장 기술자로 일하며 업계의 낭비를 직접 목격했다", "가족 사업의 부채를 정리한 뒤 독립했다", "공공기관과 민간기업 양쪽에서 일한 경험이 있다", "지역 대학 연구실에서 상용화의 벽을 경험했다", "운송·판매 현장에서 고객 불편을 기록해 왔다"]
FOUNDING_REASONS = ["대기업이 외면한 지역의 작은 수요를 안정적으로 공급하려고", "수입 의존도가 높은 핵심 품목을 지역에서 만들려고", "불투명한 유통 단계와 반복되는 품질 문제를 줄이려고", "낮은 가격보다 오래 쓸 수 있는 제품과 서비스를 제공하려고", "기존 사업자가 해결하지 못한 접근성 문제를 풀려고"]
DEFINING_EVENTS = ["초기 핵심 거래처가 갑자기 계약을 끊으면서 생존 위기를 겪었고, 직원들이 납품처를 직접 찾아 회사를 살렸다", "원자재 가격 급등으로 첫 공장이 멈췄지만 생산 방식을 바꾸며 위기를 넘겼다", "창업자의 판단 착오로 큰 손실을 본 뒤 외부 감사와 공개 회계 원칙을 도입했다", "지역 주민들의 집단 민원 이후 서비스 기준과 의사결정 구조를 전면 개편했다", "경쟁사의 저가 공세에 밀려 주력 상품을 접고 틈새 시장으로 이동했다"]
CURRENT_CONFLICTS = ["현금흐름은 개선됐지만 숙련 인력이 빠져나가 생산 확대가 어렵다", "성장 투자와 기존 직원의 임금 인상 중 무엇을 먼저 할지 내부 갈등이 있다", "핵심 공급업체 한 곳에 지나치게 의존해 대체 거래처를 찾아야 한다", "품질을 유지하면서 가격을 낮추라는 고객 요구가 커지고 있다", "창업 세대와 새 경영진 사이에서 사업 방향을 두고 의견이 갈린다"]
STRATEGIC_GOALS = ["지역 밖으로 무리하게 확장하기보다 공급 안정성을 먼저 확보한다", "핵심 공정을 자동화하되 현장 직원의 재교육을 병행한다", "두 번째 공급처를 확보하고 단일 거래처 의존도를 낮춘다", "저가 경쟁 대신 품질과 수리·사후관리로 차별화한다", "신규 사업 진출 전 기존 사업의 부채와 수익구조를 정상화한다"]
CULTURES = ["현장 의견을 중시하지만 의사결정이 느리다", "성과 압박이 강하고 부서 간 경쟁이 잦다", "직원 숙련과 장기 근속을 중요하게 여긴다", "가족 같은 분위기와 불투명한 승진 관행이 공존한다", "실험을 장려하지만 실패 비용을 두고 논쟁이 많다"]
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
                name=COMPANY_NAMES[idx],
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
        stories = []
        for idx, business in enumerate(businesses):
            stories.append(BusinessStory(
                business_id=business.id,
                founded_year=2001 + ((idx * 7) % 23),
                founder_name=FOUNDERS[idx % len(FOUNDERS)],
                founder_background=BACKGROUNDS[(idx * 3) % len(BACKGROUNDS)],
                founding_reason=FOUNDING_REASONS[(idx * 2) % len(FOUNDING_REASONS)],
                defining_event=DEFINING_EVENTS[(idx * 3) % len(DEFINING_EVENTS)],
                current_conflict=CURRENT_CONFLICTS[(idx * 2) % len(CURRENT_CONFLICTS)],
                strategic_goal=STRATEGIC_GOALS[(idx * 3) % len(STRATEGIC_GOALS)],
                workplace_culture=CULTURES[(idx * 4) % len(CULTURES)],
            ))
        session.add_all(stories)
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
