"""Evidence-labelled target costs for the ten fictional starter citizens.

Amounts are KRW. Ranges are planning bands, not statistical confidence intervals.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class GoalCost:
    citizen_id: str
    target_amount: int
    low_amount: int
    high_amount: int
    scope: str
    evidence_grade: str
    basis: str


GOALS = {
    # Seoul one-room deposit: current 2026 market snapshots cluster around KRW 10m;
    # exact rent/deposit depends strongly on district, building and contract.
    "c01": GoalCost("c01", 10_000_000, 5_000_000, 15_000_000,
                    "서울 소형 원룸 독립 보증금 전체", "market_range",
                    "2026 서울 원룸 실거래 집계: 보증금 중앙값 약 10m; 지역·주택유형별 편차 큼"),
    # Repair cost varies with the fault and parts; retain the existing amount as a plausible repair budget.
    "c02": GoalCost("c02", 320_000, 30_000, 500_000,
                    "오토바이 고장 1건 수리 예산", "service_range",
                    "정비 견적 사례 범위 30k~500k; 고장 부위·부품에 따라 달라짐"),
    "c03": GoalCost("c03", 500_000, 300_000, 1_000_000,
                    "딸의 한 학기 등록금에 보태는 가족 부담분", "contribution",
                    "2026 4년제 평균 연 등록금 7.2703m, 수도권 평균 8.270m; 목표는 전액이 아닌 0.5m 보탬"),
    "c04": GoalCost("c04", 180_000, 50_000, 400_000,
                    "밀린 공과금 중 당장 갚을 일부 금액", "scenario_partial",
                    "공과금 전체 평균이 아니라 가상 인물의 단기 체납 해결액; 체납 고지서로 교체 필요"),
    "c05": GoalCost("c05", 700_000, 400_000, 1_200_000,
                    "수도권 대학 한 학기 등록금 중 본인·가족이 마련할 일부", "contribution",
                    "2026 수도권 4년제 평균 연 등록금 8.270m(학기 환산 약 4.135m); 목표는 일부 부담"),
    "c06": GoalCost("c06", 550_000, 450_000, 700_000,
                    "치과 보철 치료 1건의 초기 예산(치료계획 확정 전)", "provisional_service",
                    "지르코니아 크라운 공개 가격 사례 450k~600k; 실제 치료 범위와 급여 여부 확인 필요"),
    "c07": GoalCost("c07", 2_000_000, 1_000_000, 3_000_000,
                    "이사 실행비 예비자금; 새 집 보증금 제외", "low_confidence",
                    "지역·거리·짐·중개 여부가 없어 잠정 범위만 설정; 견적과 새 보증금 확인 필요"),
    "c08": GoalCost("c08", 600_000, 500_000, 800_000,
                    "번역 업무용 노트북 교체 예산(중고·리퍼 포함)", "provisional_market",
                    "기본 작업용 중고·리퍼 예산 가정; 번역 도구·화면·메모리 요구사양에 따라 재견적 필요"),
    "c09": GoalCost("c09", 450_000, 400_000, 700_000,
                    "제빵 실기 자격 과정 1개 수강료 예산", "course_examples",
                    "2026 공개 과정 사례 약 408k~700k; 국비지원 자부담과 재료비는 별도 확인"),
    "c10": GoalCost("c10", 120_000, 50_000, 300_000,
                    "월세 체납 중 당장 메울 일부 금액", "scenario_partial",
                    "시장 평균이 아니라 가상 인물의 단기 체납 해결액; 임대차 계약과 체납액으로 교체 필요"),
}


def validate_goals(goals=GOALS):
    if set(goals) != {f"c{i:02d}" for i in range(1, 11)}:
        raise ValueError("goal costs must cover the ten starter citizens exactly")
    for citizen_id, goal in goals.items():
        if goal.citizen_id != citizen_id:
            raise ValueError(f"goal key mismatch: {citizen_id}")
        if not (0 < goal.low_amount <= goal.target_amount <= goal.high_amount):
            raise ValueError(f"invalid goal range: {citizen_id}")
        if not goal.scope or not goal.basis or not goal.evidence_grade:
            raise ValueError(f"incomplete goal evidence: {citizen_id}")


if __name__ == "__main__":
    validate_goals()
    print(f"goals={len(GOALS)} total_targets={sum(g.target_amount for g in GOALS.values()):,}")
