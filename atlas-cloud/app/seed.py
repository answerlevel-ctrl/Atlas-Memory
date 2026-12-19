import argparse
import random

from sqlalchemy import func, select

from .database import Base, SessionLocal, engine
from .models import Citizen

FAMILY = ["김", "이", "박", "최", "정", "강", "조", "윤", "장", "임"]
GIVEN = ["민준", "서연", "도윤", "지우", "하준", "서윤", "주원", "하은", "지호", "수빈"]
OCCUPATIONS = ["제조업", "서비스업", "연구직", "사무직", "운수업", "자영업", "교육직", "의료직", "구직", "학생"]
FIELDS = ["물리학", "화학", "생물학", "수학", "컴퓨터과학", "경제학", "재료과학", "의학", "환경과학", "공학"]


def seed(count: int = 10000, append: bool = False, seed_value: int = 20261220) -> int:
    Base.metadata.create_all(bind=engine)
    rng = random.Random(seed_value)
    with SessionLocal() as session:
        existing = session.scalar(select(func.count()).select_from(Citizen)) or 0
        if existing and not append:
            raise RuntimeError(f"database already contains {existing} citizens; pass --append explicitly")
        start = (session.scalar(select(func.max(Citizen.id))) or 0) + 1
        batch = []
        for idx in range(count):
            age = max(18, min(90, int(rng.gauss(43, 17))))
            occupation = rng.choices(OCCUPATIONS, weights=[18, 20, 8, 15, 8, 10, 5, 5, 6, 5])[0]
            sex = "남성" if rng.random() < 0.5 else "여성"
            income = 0 if occupation in {"구직", "학생"} else round(max(0, rng.lognormvariate(13.0, 0.45)), 0)
            batch.append(Citizen(
                id=start + idx,
                full_name=rng.choice(FAMILY) + rng.choice(GIVEN),
                sex=sex,
                age=age,
                occupation=occupation,
                monthly_income=income,
                assets=round(rng.lognormvariate(15.0, 1.0), 0),
                debt=round(rng.lognormvariate(14.0, 1.0), 0) if rng.random() < 0.55 else 0,
                city="가상도시",
                scientist_field=rng.choice(FIELDS),
                research_participation=(occupation == "연구직"),
                data_origin="synthetic",
            ))
        session.add_all(batch)
        session.commit()
        return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=10000)
    parser.add_argument("--append", action="store_true")
    parser.add_argument("--seed", type=int, default=20261220)
    args = parser.parse_args()
    if args.count < 1 or args.count > 100000:
        parser.error("--count must be between 1 and 100000")
    print(f"created {seed(args.count, args.append, args.seed)} synthetic citizens")
