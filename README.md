# Atlas-Memory

대화에서 확정된 프로젝트 지식과 공개 가능한 설계 자료를 장기 보존하는 저장소다.

> **저장소 진입 규칙:** 저장소에 접속하는 AI 에이전트는 작업을 시작하기 전에 [AGENTS.md](AGENTS.md)를 읽고, 필수 확인 절차와 생활 연구를 수행한다.

> **공개 저장소 원칙:** 이 저장소는 Public이다. 대화 원문, 스크린샷, 계정·연락처·금융·건강 정보, ChatGPT 내보내기 파일, 인증정보는 올리지 않는다. 공개 가능한 비식별 요약과 기술 문서만 보관한다.

> GitHub에 저장했다고 ChatGPT가 새 대화에서 자동으로 읽거나 기억하는 것은 아니다. 새 대화에서 관련 파일을 다시 불러와야 한다.

## 문서 지도

| 영역 | 목적 | 시작 문서 |
|---|---|---|
| 저장소 진입 지침 | 접속 직후 읽기·점검·연구·저장·검증 절차 | [AGENTS.md](AGENTS.md) |
| 저장소 전체 감사 | 공개 노출·보안·자료 복원·연구 검증·기술 구현·창작 운영의 우선순위 backlog | [점검 및 후속 작업 목록](docs/repository-audit-backlog-2026-12-23.md) |
| 대화 기록 | 공개 가능한 결정·진행·미완료 사항 | [conversations/](conversations/) |
| 과거 대화 복원 | 개인정보를 제외한 주제별 복원 | [1차 복원본](archive/old-conversation-reconstruction-2025-2026-v1.md) |
| 기억 운영 규칙 | 저장·검증·복원 절차 | [기억 저장 프로토콜](docs/memory-protocol.md) |
| ChatGPT 내보내기 | 개인 백업과 공개 저장소 분리 | [내보내기·복원 절차](docs/chatgpt-export-and-restore.md) |
| 내보내기 변환기 | 로컬에서 내보내기 파일을 변환하는 도구 | [변환 스크립트](scripts/import_chatgpt_export.py) · [워크플로](.github/workflows/import-chatgpt-export.yml) |
| 기록 템플릿 | 공개 가능한 기록 양식 | [대화 기록 템플릿](templates/conversation-record-template.md) |
| 창작 원칙 | 필사본 선독·적극적 문장 모방·시놉시스와 소설 집필 원칙 | [창작 원칙](principles/creative-writing.md) |
| 창작 작품 | 필사본 모방을 적용한 단편과 자체 비평 | [마지막 헹굼](creative/short-fiction/last-rinse-2026-12-23.md) · [뒤쪽 문](creative/short-fiction/back-door-2026-12-23.md) |
| 소설 필사본 | 창작 전 읽고 문장·문단 기법을 모방할 현재 보관 텍스트 | [필사본 모음](archive/2026-12-23/fiction-transcriptions/) |
| 생활 연구 | 실제 사람들의 하루·노동·돈·공간·도구·관계를 조사해 창작에 활용 | [생활 연구 자료집](research/everyday-life/README.md) |
| 공소비당 | 소비권 중심 정치경제 구상 | [공소비당 구상](projects/commonsumption-party.md) |
| 과학국가 | 과학기술·연구 자율성 중심 국가 구상 | [과학국가 구상](projects/science-state.md) |
| 엔진 설계 | Atlas 엔진 구조·최적화·버전 관리 | [엔진 아키텍처](docs/architecture/ATLAS_ENGINE_ARCHITECTURE_OPTIMIZATION_VERSIONING_v1.0.md) |
| 경제 시뮬레이터 | 경제 예측형 사회 시뮬레이터 개발 설계 | [개발 설계서](reports/economy-simulator/경제_예측형_사회_시뮬레이터_개발설계서_v1.0.md) |

## 공개 저장 원칙

1. 원본 대화와 공개용 요약을 분리한다.
2. 실명, 계정명, 이메일, 전화번호, 주소, 정확한 위치, 금융·건강 정보, 개인 식별 가능한 화면을 저장하지 않는다.
3. API 키, 비밀번호, 토큰, 인증 쿠키 등 비밀정보를 저장하지 않는다.
4. 시민·기업·거래·뉴스의 예시는 실제 개인 자료가 아닌 합성 데이터로 표시한다.
5. 이미지와 첨부파일은 공개 전에 사람이 직접 확인한다. OCR 자동검사만으로 안전을 보장하지 않는다.
6. 공개 여부가 불확실한 자료는 올리지 않고 별도 개인 보관한다.
7. 수정 후 실제 파일을 다시 읽어 저장 성공을 확인한다.

## 현재 자료의 기준

- 저장소에 현재 존재하는 자료를 기준 원본으로 취급한다.
- 과거 원본·외부 링크·이전 이슈·백업을 추적하거나 과거 자료의 누락·삭제 여부를 조사·복원하지 않는다. 사용자가 별도로 요청하지 않는 한 현재 자료를 대상으로만 작업한다.
- [1차 복원본](archive/old-conversation-reconstruction-2025-2026-v1.md)은 개인 식별 정보를 제외한 주제별 요약·재구성 문서이며 축어록이 아니다.
- 대화 원문 자동 수집은 구현되어 있지 않다.

## 다음 우선순위

사용자는 저장소를 Public 상태로 유지하기로 결정했으며 공개 여부 점검은 반복 과제에서 제외한다. 매 접속 시 [AGENTS.md](AGENTS.md)의 실행 체크리스트에 따라 사용자가 지정한 작업과 미완료 프로젝트를 실제로 진전시킨다. 현재 주요 작업은 기존 과학 연구의 원문 검증, 경제 시뮬레이터 MVP, 현재 보유 자료의 필요한 전사·검수, 생활 연구 심화, 창작 피드백 루프 개선이다.
