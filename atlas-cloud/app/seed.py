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

# Character and social-state vocabularies used by the deterministic 300-person seed.
# These are descriptive prototype labels, not clinical diagnoses or legal findings.
PERSONALITIES = [
    "신중하고 관찰력이 좋음", "외향적이고 사교적임", "독립적이고 고집이 셈",
    "협력적이고 배려심이 깊음", "경쟁적이고 성취욕이 강함", "호기심이 많고 탐구적임",
    "현실적이고 계산적임", "충동적이고 감정 표현이 솔직함", "인내심이 강하고 꾸준함",
    "회의적이고 비판적으로 사고함", "낙관적이고 새로운 시도를 즐김", "내향적이고 사색적임",
]
GOALS = [
    "안정적인 주거와 생활 기반 마련", "가족의 경제적 안정", "전문 기술과 지식의 습득",
    "직업적 성공과 사업 성장", "지역사회에 기여", "건강 회복과 삶의 균형",
    "부채 상환과 자산 형성", "창작과 자기표현", "새로운 지역에서의 정착",
    "교육 기회 확대", "독립적인 생활 유지", "사회적 관계와 소속감 형성",
]
HEALTH = ["양호", "만성질환 관리 중", "일시적 건강 문제", "돌봄 필요"]
MIGRATION = ["정착", "최근 전입", "계절·단기 거주"]
LEGAL = ["정상", "보호관찰 등 법적 관리", "수감·시설 거주", "법적 분쟁 중"]

COMPANY_NAMES = [
    "새벽곡간", "한결상회", "길벗운송", "온누리의료재단", "배움나무", "다온건설",
    "모자이크데이터", "정밀기공", "골목식탁", "시민시설관리", "들녘식품", "잇다유통",
    "북극성물류", "푸른숨의원", "내일학교", "기반건축", "파수꾼보안기술", "한빛모터스",
    "저녁찬가", "도시순환서비스", "소담제과", "마중물마트", "강변화물", "다정재활센터",
    "열린배움연구소"
]
COMPANY_STORIES = [
    ("윤서진", "새벽시장 경매장에서 12년간 일한 식품 품질관리자", "새벽마다 버려지는 규격 외 농산물을 가공해 동네 식당에 안정적으로 공급하려고 창업했다", "첫 납품처가 위생 문제를 이유로 계약을 끊었을 때 생산기록을 전면 공개해 거래를 되찾았다", "저온창고 전기료가 오르며 신선도와 가격을 동시에 지키기 어려워졌다", "폐기율을 낮추는 저장기술에 투자하고 농가와 장기계약을 맺는다", "품질 기준은 엄격하지만 성수기에는 노동시간이 길어지는 문제가 있다"),
    ("박도현", "대형마트 물류센터의 재고관리 책임자", "동네 소매점이 대형 유통망과 비슷한 매입조건을 얻도록 공동구매망을 만들었다", "주요 도매상이 공급을 중단해 하루 만에 매장 진열대가 비었던 사건 이후 공급처를 다변화했다", "박리다매 구조라 임금 인상과 물류 자동화 투자를 함께 감당하기 어렵다", "지역 생산자 직거래 비중을 높이고 재고 예측 정확도를 개선한다", "현장 자율성이 높지만 실적 공개를 둘러싼 점주 간 갈등이 있다"),
    ("김해원", "화물차 정비공이자 배차 담당자", "소규모 운송업자의 빈 차 운행을 줄이는 지역 공동배차 회사를 세웠다", "폭설로 배송이 중단된 뒤 기사들이 직접 만든 우회 노선망이 회사의 핵심 자산이 됐다", "운임 경쟁이 심해져 기사 처우를 지키면서 차량 교체비를 마련하기 어렵다", "공동 정비와 배차 최적화로 기사당 순수입을 높인다", "기사 의견을 존중하지만 오래된 배차 관행을 바꾸는 데 시간이 걸린다"),
    ("이정민", "응급실 간호사 출신 의료행정가", "야간과 주말에 진료 공백이 생기는 주거지역에 작은 진료망을 만들었다", "의료진 이탈로 한 지점의 야간진료를 중단한 뒤 예약·당직 체계를 다시 설계했다", "진료 접근성 확대와 의료진의 과로 방지 사이에서 선택을 강요받고 있다", "지역 병원과 협진하고 간호 인력을 안정적으로 확보한다", "환자 안전을 우선하지만 행정 절차가 복잡하다는 불만이 있다"),
    ("최은수", "공립학교 교사와 방과후 강사", "가정 형편에 따라 학습 기회가 갈리는 문제를 줄이려고 소규모 교육기관을 열었다", "장학 수강생이 전국 경진대회에서 성과를 낸 뒤 수강료 인상 요구와 교육 철학이 충돌했다", "수익을 위해 반을 늘리면 학생별 지도가 약해질 위험이 있다", "저소득층 장학 비율을 유지하면서 교사 처우를 개선한다", "교사 재량을 보장하지만 성과 측정 방식에는 내부 이견이 크다"),
    ("정태호", "토목 현장소장으로 일한 구조기술자", "소규모 주택의 누수와 단열 하자를 줄이는 시공 전문회사를 설립했다", "첫 대형 현장에서 하청업체 부도로 공사가 멈춘 뒤 협력사 대금 지급 원칙을 만들었다", "공사비 상승을 발주처에 전가할지 자체 마진을 줄일지 결정해야 한다", "하자보수 비용을 낮추는 표준 공법을 개발한다", "안전 규정은 철저하지만 공기 압박 때 관리자와 현장 인력의 마찰이 생긴다"),
    ("한지수", "대학 통계연구실 데이터 엔지니어", "중소 상점도 감당할 수 있는 데이터 분석 도구를 만들려고 동료 두 명과 창업했다", "초기 고객 데이터가 유출될 뻔한 사고 이후 보안 우선 개발 원칙을 세웠다", "대형 고객 유치와 개인정보 최소수집 원칙이 충돌한다", "지역 기업의 재고·수요 예측을 저비용으로 제공한다", "실험을 장려하지만 장애가 나면 개발팀에 책임이 집중된다"),
    ("오민석", "공작기계 수리공 출신 설계자", "수입 부품 납기 때문에 멈추는 지역 공장을 위해 대체 정밀부품을 만들기 시작했다", "납품한 부품의 치수 오차로 고객 설비가 멈춘 뒤 검사 공정을 두 배로 늘렸다", "정밀도를 높일수록 단가와 불량 폐기 비용이 함께 오른다", "핵심 부품의 국산 대체와 공정 자동화를 추진한다", "숙련자의 경험을 중시하지만 기술 문서화가 늦다는 약점이 있다"),
    ("서유라", "가족 식당의 주방장 겸 원가관리자", "동네 식당들이 공동으로 식자재를 구매하고 조리 부산물을 줄이는 사업을 시작했다", "식중독 의심 신고가 접수된 뒤 원재료 추적 시스템을 도입하고 고객 신뢰를 회복했다", "배달 플랫폼 수수료가 올라 매출이 늘어도 이익은 줄고 있다", "직접 주문 비중을 높이고 표준 조리법으로 폐기량을 줄인다", "주방의 숙련과 팀워크를 중시하지만 업무 강도가 높다"),
    ("강현우", "공공시설 유지보수 기술자", "민간 위탁 과정에서 반복되던 시설 고장을 줄이려고 예방정비 회사를 세웠다", "겨울철 난방 고장을 사전에 발견해 복지시설의 운영 중단을 막은 일이 회사의 첫 신뢰를 만들었다", "낮은 입찰가를 맞추면 부품 교체 주기를 늘릴 수밖에 없다", "고장 건수와 복구시간을 공개하는 성과계약을 정착시킨다", "공공 책임감이 강하지만 느린 조달 절차에 지쳐 있다"),
    ("임가영", "농산물 가공 공장 생산관리자", "지역 농가의 계절별 과잉 생산물을 오래 보관할 수 있는 식품으로 바꾸려 창업했다", "주력 제품의 유통기한 표기 오류로 전량 회수한 뒤 품질관리 담당자를 독립시켰다", "원재료 수확량 변동 때문에 공장 가동률이 크게 출렁인다", "농가 계약재배와 소량 다품종 생산을 확대한다", "개선 제안은 환영하지만 생산 일정 변경에는 보수적이다"),
    ("조민재", "도매시장 중도매인 집안에서 자란 물류기획자", "소규모 제조사의 제품이 대형 매장에 진입하도록 공동 물류와 판촉을 제공한다", "한 거래처의 결제 지연으로 연쇄 미수금이 발생한 뒤 신용한도 제도를 도입했다", "매출 상위 거래처 의존도가 높아 협상력이 약하다", "거래처별 신용위험을 분산하고 지역 브랜드를 육성한다", "영업팀의 관계 중심 문화와 재무팀의 엄격한 기준이 자주 충돌한다"),
    ("장우진", "항만 하역 현장 반장", "중소 화주가 이용할 수 있는 소량 화물 집하망을 만들었다", "화물 파손 분쟁에서 책임 소재를 증명하지 못한 뒤 전 구간 인수인계 기록을 도입했다", "유류비와 차량 정비비 상승이 계약 운임에 반영되지 않고 있다", "공동 집하 거점을 늘리고 운송 공차율을 낮춘다", "안전과 정시성을 중시하지만 성수기 초과근무가 잦다"),
    ("배수진", "재활의학과 물리치료사", "퇴원 후 재활 공백을 줄이기 위해 동네 방문 재활 서비스를 시작했다", "서비스 차량 사고 이후 이동 안전 규정과 직원 보험을 강화했다", "보험 수가와 실제 방문 비용의 차이가 커 서비스 지역 확대가 어렵다", "지역 의료기관과 연계해 재활의 연속성을 높인다", "환자 중심 문화지만 이동 인력의 일정 부담이 크다"),
    ("신태경", "직업학교 실습교사", "산업 현장에서 바로 쓰는 기술교육을 저렴하게 제공하려고 야간 과정을 만들었다", "기업 맞춤반 수주에 집중하다 일반 수강생 과정이 축소돼 교육과정 균형을 다시 잡았다", "기업 위탁교육과 개인 수강생 교육 중 어느 쪽에 강사를 배치할지 갈등이 있다", "지역 중소기업과 공동 실습장을 운영한다", "실습 중심이며 자격증보다 현장 숙련을 높게 평가한다"),
    ("문성호", "건축사사무소의 현장 감리 담당자", "노후 상가의 안전진단과 단계별 보수에 특화한 회사를 만들었다", "보수 공사 중 예상하지 못한 구조 결함을 발견해 공사를 중단하고 설계를 다시 한 경험이 있다", "진단 결과를 솔직히 공개하면 계약이 끊길 수 있다는 압력이 있다", "독립적인 안전진단과 투명한 공사비 공개를 지킨다", "기술 검토는 꼼꼼하지만 영업과 기술 부서 사이 긴장이 있다"),
    ("전유진", "네트워크 관제센터 보안 분석가", "지역 기업이 랜섬웨어와 계정 탈취에 대응하도록 저비용 보안 서비스를 시작했다", "고객사 한 곳의 야간 침해사고를 막지 못한 뒤 24시간 대응체계를 재편했다", "전문 인력 확보 비용이 커 구독료를 올릴지 서비스 범위를 줄일지 고민한다", "중소기업 공동 보안관제와 사고 대응 훈련을 확대한다", "사고 공유를 장려하지만 실수 공개를 두려워하는 분위기가 남아 있다"),
    ("황준혁", "자동차 부품 공장의 금형 설계자", "단종된 기계 부품을 소량 생산해 지역 제조업의 설비 수명을 늘리려 창업했다", "대형 고객의 설계 변경을 뒤늦게 전달받아 재고가 폐기된 뒤 변경 승인 절차를 만들었다", "주문형 생산은 재고 위험이 낮지만 매출 예측이 어렵다", "디지털 설계 보관과 주문형 가공을 결합한다", "숙련공 자율성이 높지만 후계 기술자 양성이 시급하다"),
    ("고은별", "반찬가게 운영과 식품영양학을 함께 공부한 창업자", "혼자 사는 노인과 야간 노동자에게 규칙적인 식사를 제공하려 사업을 시작했다", "배달 지연으로 식사가 상한 사건 이후 배송 반경과 보관 기준을 줄였다", "배달 범위를 넓히면 고객은 늘지만 식품 안전 통제가 어려워진다", "동네 거점 픽업과 정기 식단 계약을 늘린다", "돌봄 가치를 강조하지만 낮은 마진으로 직원 이직이 잦다"),
    ("차민규", "도시 폐기물 수거업체 운행 관리자", "재활용 가능 자원이 매립되는 비율을 낮추려고 수거 동선을 다시 설계했다", "분리배출 오염률이 높아 선별장이 멈춘 뒤 배출자 교육과 수거 기준을 바꿨다", "재활용 원료 가격이 불안정해 수익이 외부 시장에 좌우된다", "지역 제조업체와 장기 재생원료 계약을 맺는다", "환경 성과를 중시하지만 현장 노동 강도 개선은 더디다"),
    ("송하린", "제과점에서 15년 일한 제빵사", "지역 밀과 제철 재료를 사용하는 작은 제과 브랜드를 만들었다", "원재료 수급 실패로 대표 제품을 한 달간 중단한 뒤 대체 농가 네트워크를 구축했다", "수제 생산 품질을 유지하면서 온라인 주문량을 늘리기 어렵다", "생산량을 무리하게 늘리지 않고 지역 납품처를 확보한다", "장인정신을 중시하지만 창업자에게 의사결정이 집중돼 있다"),
    ("권도윤", "편의점 물류와 재고 시스템 개발자", "동네 가게의 품절과 과잉재고를 줄이는 공동 발주 서비스를 시작했다", "예측 오류로 여러 점포에 재고가 쌓인 뒤 점주가 직접 수요를 수정하는 기능을 추가했다", "알고리즘 효율과 점주의 현장 판단을 어떻게 조화시킬지 논쟁 중이다", "판매 데이터 기반 공동 발주를 인근 상권으로 확대한다", "데이터 공개를 중시하지만 점주별 디지털 숙련도 차이가 크다"),
    ("남기석", "철도 화물 정비 분야에서 일한 기계 엔지니어", "도시 외곽 공장의 소량 긴급화물을 전담하는 운송사를 만들었다", "차량 고장으로 납품을 놓친 뒤 예비차량과 정비 부품을 공동 확보했다", "낮은 운임 계약을 유지할지 노후 차량을 교체할지 결정해야 한다", "정비 예측과 운행 기록을 활용해 지연을 줄인다", "정비 규율은 강하지만 신규 운송 경로 도입에 신중하다"),
    ("백지안", "노인복지관 사회복지사", "퇴원 뒤 집에서 지내는 환자의 일상 회복을 돕는 재활센터를 열었다", "돌봄 인력 부족으로 예약을 줄인 뒤 지역 대학과 실습·채용 협약을 맺었다", "서비스 수요는 늘지만 숙련 인력의 임금과 휴식 보장이 과제다", "돌봄 인력의 장기근속과 환자별 재활계획을 강화한다", "상호 돌봄을 중시하며 감정노동을 조직 차원에서 다루려 한다"),
    ("서지훈", "도서관 사서이자 과학 동아리 지도자", "학교 밖 청소년과 성인에게 저녁 시간의 실험·기술교육을 제공하려 연구소를 만들었다", "공간 임대료 상승으로 이전 위기를 겪은 뒤 지역 공공시설과 공동 프로그램을 시작했다", "공익 프로그램과 유료 기업교육의 자원 배분이 내부 쟁점이다", "시민 과학 프로젝트와 직업 전환 교육을 함께 운영한다", "지식 공유를 중시하지만 작은 조직이라 업무가 일부 직원에게 몰린다"),
]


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
            founder, background, reason, event, conflict, goal, culture = COMPANY_STORIES[idx]
            stories.append(BusinessStory(
                business_id=business.id,
                founded_year=1998 + ((idx * 7) % 26),
                founder_name=founder,
                founder_background=background,
                founding_reason=reason,
                defining_event=event,
                current_conflict=conflict,
                strategic_goal=goal,
                workplace_culture=culture,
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
        from .demographics import sample_population

        demographic_rows = sample_population(count, rng)
        citizen_rows = []
        for idx, (age, sex) in enumerate(demographic_rows):
            if age < 7:
                occupation = "아동"
            elif age < 19:
                occupation = "학생"
            else:
                occupation = rng.choices(
                    OCCUPATIONS,
                    weights=[15, 17, 7, 14, 7, 9, 5, 5, 8, 5, 4, 4],
                )[0]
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
