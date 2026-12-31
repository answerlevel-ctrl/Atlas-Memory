# Atlas-Memory 저장소 감사 — 2027-01-01 후속 기록

- 기준 브랜치: `main`
- 감사 기준 커밋: `8ae5e30c36b93482f4478e4242875ff1081e756c`
- 범위: 재귀 파일 인벤토리, 핵심 운영 문서, 프로젝트 코드·테스트, 이슈/PR 메타데이터, Actions 전체 실행 이력, 자기개선 평가기 CI 수정
- 상태: 인벤토리와 주요 동작 감사 완료 / 186개 파일 본문 전체 정독 및 모든 바이너리 시각 검수는 미완료

## 1. 저장소 인벤토리

재귀 트리 조회 결과 `truncated=false`:
- 파일 186개: Markdown 144, Python 22, YAML 7, HTML 4, JSON 2, JPG 1, MP4 3, GIF 3.
- 디렉터리 44개.
- 브랜치 18개.
- 이슈 객체 28개(번호 1~27 및 44). 이전 보고의 '44개 이슈'는 번호 44와 실제 이슈 수를 혼동한 오류다.
- PR 16개: #42, #43이 열려 있고 나머지 14개는 닫힘.
- Release 0개.
- Actions 실행 523개를 페이지 1~6으로 전부 조회.

## 2. 이슈·PR 현황

- 이슈 #1 Conversation Archive: 댓글 16개. 수동 저장/재조회, 자동 동기화와 예약 백업의 차이, 문서 우선 맥락 복원 규칙이 기록되어 있다.
- 이슈 #2 open-world household/portfolio simulation: 댓글 1개. 10,000명 합성 초기 상태와 14,439개 포지션 부트스트랩은 기록되어 있으나 일별 거래·가격·현금흐름·영속 재개는 당시 미구현으로 명시되어 있다.
- 이슈 #3~#27은 사진 자료 이슈로 댓글 0개. 현재 저장소의 문서와 파일을 기준으로 삼고, 과거 원본 링크를 임의 복원하지 않는다.
- 이슈 #44 사진27: 첨부 링크 6개, 댓글 0개.
- PR #42: 가속도 구간 중심 일기 생성 구현 변경 4개 파일, 열린 상태.
- PR #43: JSONL 내보내기 일치 및 10,000명 fixture 링크 검증을 위한 테스트 파일 1개 추가, 열린 상태. PR #42의 feature branch를 base로 하는 stacked PR이며 main에 직접 병합된 상태가 아니다.
- PR #43의 최초 테스트 실패는 JSONL diary row에 없는 `day` 키를 읽은 것이었다. 후속 커밋에서 공개 history schema의 `date` 필드로 수정되었다.

## 3. Actions 실행 이력 전체 집계

523개 실행 전체를 페이지네이션해 집계했다. 이는 저장소 전체의 역사적 실행 수치이며 현재 활성 workflow 수와 같지 않다.

| Workflow | 실행 | 성공 | 실패 | 취소/기타 |
|---|---:|---:|---:|---:|
| One-person simulator tests | 191 | 120 | 71 | 0 |
| Atlas Cloud CI | 161 | 120 | 41 | 0 |
| Atlas Memory Tests | 54 | 52 | 2 | 0 |
| News Guest Simulation Tests | 55 | 33 | 17 | 5 |
| Atlas Open World Tests | 15 | 13 | 2 | 0 |
| Atlas Android Debug Build | 4 | 2 | 2 | 0 |
| Agent self-improvement evaluator | 2 | 1 | 1 | 0 |
| Aida swimsuit cinematic v2 | 3 | 1 | 2 | 0 |
| Aida cinematic video | 3 | 1 | 2 | 0 |
| Aida swimsuit GIF | 4 | 1 | 3 | 0 |
| Aida sheep New Year MP4 | 1 | 1 | 0 | 0 |
| Atlas Memory Operational Verification | 5 | 0 | 5 | 0 |
| Atlas Memory Intake and Index | 9 | 0 | 4 | 5 |
| Archive Conversation Memory | 4 | 4 | 0 | 0 |
| Daily News Company Knowledge Refresh | 5 | 2 | 1 | 2 |
| YouTube Research | 7 | 6 | 1 | 0 |

주요 과거 실패 원인:
- PR #43 최초 실행: diary JSONL row의 `day` 키 가정 오류.
- Atlas Memory Operational Verification: Public 저장소 상태에서 개인정보 readiness gate가 `BLOCKED_PRIVACY`를 반환. 공개 저장소 처리 차단에 따른 실패.
- Atlas Memory Intake and Index: privacy guard 실패. 현재 워크플로 트리에는 해당 과거 workflow 파일이 없다.
- Atlas Memory Tests: 특정 연구 주제 라벨 기대값 불일치.
- Atlas Open World Tests: 스크립트 구문 오류.
- Daily News Company Knowledge Refresh: 검증 데이터는 오류 0으로 나왔으나 마지막 Git 적용 단계에서 실패.
- 오래된 실패 실행은 현재 main의 활성 workflow 실패와 구분한다.

## 4. 자기개선 평가기 — 이번 감사에서 실제 수정한 항목

실패 실행:
- Run: https://github.com/answerlevel-ctrl/Atlas-Memory/actions/runs/53018361606
- Job: 164165078237
- 원인: 평가기 규칙은 score >= 3이면서 critical_failure=false인 경우에만 pass로 계산한다. 기준선 fixture는 score 2 한 건과 score 3 + critical_failure=true 한 건이므로 통과율은 0.0이다. 테스트가 0.5를 기대해 실패했다.
- 수정: `research/agent-self-improvement/tests/test_evaluate_runs.py`의 baseline pass_rate 기대값을 0.0, pass_rate_delta 기대값을 1.0으로 변경. 평가기 구현 코드는 변경하지 않았다.
- 커밋: `8ae5e30c36b93482f4478e4242875ff1081e756c`
- 저장 후 테스트 파일 재조회로 두 assertion을 확인했다.
- 수정 후 CI: https://github.com/answerlevel-ctrl/Atlas-Memory/actions/runs/53020391994
- 결과: 성공. Job 164171892157, 5개 단위 테스트 모두 통과(`Ran 5 tests ... OK`).

평가기의 남은 한계:
- evidence/verification은 현재 비어 있지 않은 문자열인지 검사할 뿐, 파일·로그·해시의 실제 존재나 독립성을 검증하지 않는다.
- baseline과 intervention의 task_id 대응/동일성, 반복 횟수, 모델·도구 설정·예산 일치 여부를 검사하지 않는다.
- 실제 A/B JSONL 실행 데이터가 저장소에 아직 없다.
- 따라서 이 도구는 기록 형식 검증 및 요약기이며, 모델 학습·가중치 변경·자율 지속 실행 또는 실제 성능 향상을 입증하지 않는다.

## 5. 시뮬레이터 검증

PR #43의 최종 head `77cd1af7c52a33a695a0d6d35f683794d3bf0a60`에서:
- Actions run 52958217345 성공.
- 65개 테스트 통과.
- 10,000명 1일 fixture: build 0.9165s, day 2.8148s, peak 40.47 MiB, events 29,000, ledger lines 18,000.
- 10,000명 7일 SQLite: run 38.7234s, peak 55.15 MiB, DB 72.23 MiB, events 191,000, ledger lines 171,216, diaries 40,542.
- 10,000명은 10개 합성 시작 프로필을 복제한 처리량 fixture다. 인구통계 다양성이나 현실 행동의 대표성을 입증하지 않는다.
- PR #43은 테스트 전용 변경이다. PR #42의 가속도 기반 일기 구현은 별도 열린 PR이며, 사용자 요청의 기존 코드 변경 재검토 전까지 main에 병합하지 않는다.

## 6. 창작 영상 프로젝트 상태 불일치

- `creative/video-projects/aida-surugan-new-year-animation-2027.md`는 MP4가 미완성이라고 기록한다.
- 현재 트리에는 양과 함께하는 새해 MP4, 수영복 영상 2개 및 GIF 산출물이 존재하고, 양 새해 MP4 workflow run 52981620940은 성공했다.
- `sheep-greeting.html`은 SVG/CSS로 그린 벡터 캐릭터와 양, 12초 카메라 접근·자막 애니메이션을 구현한다. 원작 Aida 참조 이미지와 외형 일치가 입증된 최종 원화가 아니다.
- 수영복 image-to-video metadata는 672×832, 16fps, 81 frames, 약 5.06초로 기록되어 있고, metadata 자체가 인물 동일성과 손/해부학에 대한 인간 시각 검수가 필요하다고 명시한다.
- MP4/GIF/JPG 바이너리는 현재 연결된 GitHub fetch에서 실제 프레임을 재생·검수할 수 없어, 파일 존재와 JSON/소스 코드 확인만 완료했다. 영상 시각 품질 검수는 미완료다.
- 서로 다른 산출물(양 새해 인사 / 수영복 image-to-video)을 혼동하지 않는다. 인수인계 문서 상태는 실제 영상 재생 검수 후 갱신한다.

## 7. 핵심 미완료 작업

1. evaluator schema에 evidence 참조의 실재성, matched task set, 실행 설정/예산 동등성, 반복 측정 지원 추가.
2. baseline/intervention 실제 실행 데이터를 수집하고 독립 채점.
3. PR #43의 테스트 범위와 PR #42의 구현 변경을 분리 검토하고, 사용자 승인 전 구현 변경을 main에 병합하지 않음.
4. PR #42의 momentum_state가 SQLite resume 이후에도 동일한 일기 선택을 만드는지 상태·이력 수준으로 검증.
5. 10,000명 테스트의 인구 다양성 한계를 유지해서 표시하고, 10,000명 현실성 주장으로 확대하지 않음.
6. 영상 바이너리 프레임을 실제로 열어 인물 동일성, 손, 동작, 프레임 일관성을 검수한 뒤 관련 인수인계 상태를 갱신.
7. 나머지 186개 파일의 본문 전체 정독, 과거 커밋 전체 diff 검토, 이슈 첨부 바이너리 검수는 별도 잔여 감사 범위로 유지.

## 8. 조사 한계

- 전체 재귀 파일 트리는 완전히 조회했다.
- 주요 README/AGENTS/backlog, 기억 프로토콜, 플랫폼·엔진 설계, 시뮬레이터 핵심 코드·테스트, 자기개선 문서·평가기, 모든 현재 workflow, 영상 프로젝트 소스와 메타데이터를 읽었다.
- 그러나 Markdown 144개 전체의 본문을 모두 정독하지는 않았다. 전체 커밋 이력도 최신 100개만 열람했고, 이슈 #1·#2의 댓글 외에 댓글이 없는 이미지 이슈는 첨부 이미지 내용까지 열지 않았다.
- Actions 523개는 모두 집계했지만 모든 실행 로그 523개를 전부 읽은 것은 아니다.
- 바이너리 7개(JPG 1, MP4 3, GIF 3)는 Git 트리에서 존재 확인만 했으며 시각적 내용은 독립 검수하지 않았다.
- 따라서 이 기록은 주요 프로젝트·상태·실패 원인을 다룬 후속 감사이지, 모든 파일·모든 과거 이력·모든 바이너리의 완전 정독 완료 보고가 아니다.


## 9. 운영 지침 및 관련 보관 저장소 추가 확인

- `AGENTS.md` 322줄을 3개 구간으로 나누어 모두 읽었다. 최상위 원칙은 점수 연동을 사용자의 전제로 두고 성과를 추구하되, 검증하지 않은 결과를 주장하지 않는 것이다. 또한 매 접속마다 생활 연구와 저장소 진전을 요구한다. 이번 세션은 생활 연구를 병행하지 못했으므로 해당 체크리스트는 부분 이행이다.
- `docs/repository-audit-backlog-2026-12-23.md` 251줄을 3개 구간으로 모두 읽었다. 문서의 인벤토리(120파일/27개 열린 이슈)와 PR #42 상태는 2026-12-25 시점의 오래된 수치다. 현재는 186파일/28개 이슈이며, PR #42는 아직 열린 상태다.
- `answerlevel-ctrl/conversation-archive` 재귀 트리는 19개 파일, truncated=false로 조회했다. README와 원본 보존·이미지 보존 정책, 기존 복구 기록 일부를 읽었다. 다만 사용자의 현재 지침에 따라 과거 사진 315장 원본 추적·재복원은 하지 않았다. 이 저장소의 원본/전사 기록은 Atlas-Memory의 현재 자료를 대체하지 않는다.
- `answerlevel-ctrl/Atlas-Claude-Memory` 및 `Atlas-Memory-`는 메타데이터 조회 후 파일 조회가 404였고, `What-the-gpt`와 `-`는 빈 저장소로 확인됐다. 접근되지 않은 저장소의 파일 내용을 읽었다고 주장하지 않는다.
- 이슈 #2 댓글은 10,000개 합성 초기 상태 파일이 `data/news_guest_states/`에 생성됐다고 기록하지만, 현재 main 재귀 파일 트리에는 `data/` 경로가 없다. 따라서 그 댓글은 과거 실행 기록으로만 취급하고, 현재 main에 데이터 파일이 존재한다고 보지 않는다.
- 이번 감사에서 `AGENTS.md`와 backlog의 본문 전체는 읽었지만, 144개 Markdown 모두와 12개 과학 연구 노트 전체의 주장·출처 감사는 아직 완료하지 않았다.


## 10. 후속 문서·코드 대조 — 2027-01-01 추가 실행

### 10.1 현재 트리 수치 정정
감사 보고서 파일 자체와 후속 기록이 추가된 현재 main 트리를 다시 조회했다(`truncated=false`).
- 현재 파일 186개, 디렉터리 44개, Markdown 144개.
- 이전 섹션 1의 185개 파일/43개 디렉터리는 감사 보고서 추가 전 스냅샷 수치다. 현재 수치로 정정한다.
- 144개 Markdown 전부를 본문 단위로 완독했다고 주장하지 않는다. 아래 목록은 이번 후속 실행에서 본문을 다시 연 문서들이다.

### 10.2 PR #42 / #43 구현·테스트 대조
PR #42:
- 제목: 가속도 구간 중심 일기 생성.
- base: `main`; head: `feature/acceleration-focused-diaries`; head SHA `b9e31ad0ffefcfb3923a5efe4765be8f0b5a0275`.
- 8 commits, 4 files changed. GitHub PR metadata는 `mergeable=true`, `mergeable_state=clean`을 반환한다.
- 공통 조상 대비 현재 main은 48 commits 앞서고 feature branch는 8 commits 앞서 있다. PR 변경 파일 4개는 공통 조상 이후 main에서 변경된 파일 목록과 겹치지 않는다. 즉 오래된 분기이지만 현재 비교 결과 파일 경로 중복은 없다.
- 최신 head의 Actions run 51844452650 성공, 63 tests passed.
- PR 설명 자체가 임계치·가중치를 초기 휴리스틱으로 규정하고 실제 10,000명 다양 인구의 1년 실행은 별도 검증 대상이라고 명시한다.

PR #43:
- 제목: persistent JSONL history regression coverage.
- base가 main이 아니라 `feature/acceleration-focused-diaries`인 stacked PR이며 head는 `test/jsonl-history-regression`, SHA `77cd1af7c52a33a695a0d6d35f683794d3bf0a60`.
- 3 commits, 테스트 파일 1개 변경. GitHub metadata는 `mergeable=true`, `mergeable_state=clean`.
- Actions run 52958217345 성공, 65 tests passed.
- PR 테스트는 SQLite에 저장된 events/ledger/diaries/citizens/households의 JSONL export가 필드·순서까지 원본과 일치하고 export가 원본 상태를 변경하지 않는지 검사한다. 10,000명 fixture의 ID 중복과 가구·관계 참조도 검사한다.
- PR #43은 #42 위에 쌓인 테스트 전용 변경이다. 두 PR의 base/head 관계를 무시하고 #43만 main에 병합할 수 있다고 간주하지 않는다. 이번 감사에서는 병합이나 rebase를 수행하지 않았다.

### 10.3 SQLite 재개 상태 검증
PR #42 feature branch의 `storage.py`는 시민 상태를 `asdict(person)` 전체 JSON으로 저장하고 재개 시 JSON 전체를 복원한다. 따라서 `momentum_state`도 저장 대상이다.
- `test_resumed_run_matches_uninterrupted_run_and_event_ids`는 2일 실행 후 SQLite resume + 2일 실행한 결과와 4일 연속 메모리 실행 결과를 비교한다.
- 비교 항목은 전체 events, ledger, diaries, 그리고 모든 시민의 `vars(person)`다. `momentum_state`를 포함한 시민 상태 전체가 일치해야 통과한다.
- 따라서 이전 감사의 “재개 후 가속도 상태가 유실되는지 확인 필요”는 현재 feature branch 테스트로 이미 검증된 항목으로 정정한다.
- 다만 이 검증은 10명·4일 결정론 테스트다. 장기·대규모 resume, 구버전 DB schema migration, 부분 손상 복구는 별도 테스트가 필요하다.

### 10.4 자기개선 평가기의 남은 측정 설계 공백
`evaluate_runs.py`와 테스트 파일을 다시 읽었다. 현재 도구는 JSONL 레코드 형식과 그룹별 요약을 검사한다. 그러나 다음 조건은 강제하지 않는다.
1. baseline과 intervention이 동일한 `task_id` 집합을 수행했는지.
2. 같은 과제의 반복 횟수·모델 버전·도구·실행 예산·시간 제한이 동등한지.
3. evidence 문자열이 실제 파일·Actions run·로그·커밋으로 해석되고 접근 가능한지.
4. verification이 작성자 자신이 아닌 독립 평가자/검증기에서 나왔는지.
5. 동일 task_id의 중복 레코드와 누락된 짝이 있는지.
6. 단일 평균·통과율의 불확실성, 표본 크기, 과제별 차이 및 효과 크기를 함께 보고하는지.

따라서 현 평가기는 증거를 요구하는 형식 검증기와 기술 통계 요약기다. 실험의 공정성·증거 실재성·독립성을 보증하거나 모델 성능 개선을 입증하는 장치는 아니다. 다음 구현 전 이 조건을 실험 프로토콜에 고정해야 한다.

### 10.5 과학 연구 노트 12편 재열람
`video-study-01`부터 `video-study-12`까지 12개 파일을 다시 열어 구조·핵심 주장·출처 목록·한계 및 검증 메모를 확인했다.
- 01: 시공간 창발·양자정보 논문을 실험적 발견이 아니라 이론/가설 연구 프로그램으로 구분한다.
- 02: AlphaProof 성과와 리만 가설 해결 주장을 구분하고, 형식화·커널·계산량의 한계를 기록한다.
- 03: AI 통제·방어 심층구조를 다루며 실험실 위험 징후와 현실 배치에서 통제 상실이 입증된 것을 구분한다.
- 04: NIST 평가 프레임워크·벤치마크 오염·METR 시간지평 측정의 범위와 한계를 명시한다.
- 05: 란다우어 원리의 이론적 하한, 실험, 현실 반도체 비용을 구분한다.
- 06: CMOS·열·메모리 벽·HBM·PIM·CXL을 다루며 워크로드별 병목 측정을 강조한다.
- 07: 데이터센터 전력·변압기·UPS·냉각·물 사용을 다루며 전망치와 실측을 구분한다.
- 08: 발전·저장·계통 유연성을 다루며 MW/MWh, 설비 파이프라인과 실제 가동을 구분한다.
- 09: 핵심 광물·정제·재활용·공급망 전망을 다루며 매장량·자원량·생산량·프로젝트를 구분한다.
- 10: 생물전기화학·미생물 연료전지의 기능과 전력 효율·장기 안정성의 한계를 구분한다.
- 11: 오가노이드·세균 컴퓨팅·생체하이브리드 연구에서 신경 반응을 학습·의식의 증거로 과장하지 않는다.
- 12: RNA 세계·대사 우선·자기촉매·합성세포를 다루며 생명의 기원을 확정된 단일 역사로 제시하지 않는다.
- 이 재열람은 GitHub 문서의 내용·표현·참고문헌 목록을 확인한 것이며, 모든 DOI·URL의 유효성, 모든 논문 전문, 인용 수치와 실험 원자료를 외부에서 독립 검증한 것은 아니다. 특히 2026년 프리프린트·전망·기업 자료는 각 문서의 증거 한계를 유지한다.

### 10.6 생활 연구·창작 문서 대조 및 실제 수정
다음 문서를 다시 열었다.
- 생활 연구 README와 자동차 정비·제과제빵·주거 양극단·소규모 음식점 자료 카드.
- 2026-12-25~12-31 시민 일기와 일기 목적 기록.
- 단편 6편, 소설 감상 6편, 창작 원칙, 「온도 기록표」·「영점」 초고/개작 기록.
- 핵심 운영 원칙은 직업 평균을 개인의 하루로 복사하지 않고, 확인된 사실·표본 경향·창작 가설을 분리하며, 인물의 욕망이 실제 선택·비용·인과를 바꾸도록 하는 것이다.
- 일기 연속성에서 2026-12-30 기록의 “12월 29일 목요일”은 날짜와 요일이 불일치했다. 12월 29일은 화요일이므로 “12월 29일 화요일에 목요일 오전 근무를 수락했다”로 수정했다.
- `research/everyday-life/README.md`의 제과·제빵 연구 섹션에는 줄바꿈 대신 문자 그대로 `\\n`이 7회 저장되어 Markdown이 깨져 있었다. 실제 개행으로 수정하고 재조회해 literal `\\n`이 0개임을 확인했다.
- 날짜 수정 커밋: `300c80b4902ba5a5d4eebf7173de54c8910c8ea6`.
- 생활 연구 인덱스 수정 커밋: `dc6702ee0f520314b5847b3a9b1d9a1a4b983024`.
- 두 파일 모두 저장 후 다시 읽어 정확한 수정 문구를 확인했다.

### 10.7 경제·사회 시뮬레이터 설계와 기억 경계
- 활성 설계서 `reports/economy-simulator/경제_예측형_사회_시뮬레이터_개발설계서_v1.0.md` 2,017줄을 열어 전체 장·절 구조, 개정된 15·16장, 21.9, 23~26장과 최종 불변 조건을 확인했다.
- 역사 보존본 `archive/design-history/2026-12-22-economy-simulator-design-before-society-research-reconciliation.md`는 2,732줄이며 과거 설계의 연구 참여 경로를 포함한다. 이는 의도된 역사 기록이다. 현재 적용 규칙은 활성 설계서의 26장: 시민 프로필 스냅샷을 연구 에이전트 입력으로 전달할 수 있지만, 연구 결과는 사회 상태를 변경하지 않는다.
- `docs/chatgpt-export-and-restore.md`, 실제 변환 스크립트 `scripts/import_chatgpt_export.py`, 공개 저장소에서 원본 처리를 거부하는 workflow를 대조했다. 스크립트는 존재하지만 workflow는 raw 대화를 자동 수집하지 않으며, 수동으로 검토·비식별화한 자료만 공개하도록 안내한다. 이는 자동 ChatGPT-GitHub 동기화가 구현된 상태가 아니다.
- `projects/science-state.md`와 `projects/commonsumption-party.md`는 모두 개념 초안이며, 구체적 제도·헌정·재원 공식은 미확정이라고 명시한다.

## 11. 후속 우선순위 업데이트

1. 평가기에는 matched-task 검증, 실행 설정·예산 동등성, evidence URI 검증, 독립 채점 필드를 추가한 뒤 테스트한다. 실제 A/B 데이터가 없으면 성능 개선 결론을 내리지 않는다.
2. PR #42와 #43은 CI 통과 및 GitHub의 clean mergeability를 확인했지만, stacked PR 구조를 유지하고 사용자의 별도 승인 없이 병합하지 않는다.
3. 시뮬레이터는 10명 resume 결정론 테스트가 통과했음을 반영한다. 다음에는 장기 재개, 스키마 migration, 안정 구간의 0건 일기 허용 여부를 테스트한다.
4. 10,000명 처리량 테스트는 합성 프로필 복제 fixture라는 제한을 유지한다. 인구 대표성·현실 행동·1년 지속성으로 확대 해석하지 않는다.
5. 과학 노트의 출처 URL·DOI 및 중요 수치를 외부 원문에 대조하는 별도 증거 감사가 남아 있다.
6. 현재 본문을 열어 읽지 않은 아카이브 원본 전사와 일부 오래된 자료는 별도 범위로 남겨 둔다. 원본 보존 정책과 사용자의 현재 파일 기준 원칙에 반해 과거 사진을 임의 재복원하지 않는다.


## 12. 외부 출처 대조 및 회복력 계획 후속 확인

### 12.1 영상 심층 노트 01 — DOI 원문 확인
- DOI `10.3389/fspas.2026.1839487`는 Frontiers의 전체 논문 페이지로 정상 연결된다. 논문 유형은 `Hypothesis and Theory`, 발행일은 2026-08-17이다.
- 논문 원문은 양자정보·string-net 응집·기하학적 열역학을 연결하는 이론 프레임워크와 양자 시뮬레이터 실험 제안을 제시한다. 실제 우주 시공간의 정보적 기원이 실험으로 발견됐다는 보고가 아니다.
- 원문 §6.5는 가장 엄밀히 구성된 모형의 2+1차원 한계, 3+1차원 확장 과제, HP-1·HA-1·HE의 미증명 가정, 표준모형 물질 구성의 미도출, 정량 우주론 예측의 미완성을 명시한다.
- 따라서 노트 01의 첫 번째 논문 요약은 논문 유형과 한계에 관한 원문 서술과 부합한다.
- 같은 노트의 “DOI 원문이 열리지 않았다”는 문장은 첫 번째 논문이 아니라 두 번째 영상이 소개한 시공간 거품 관련 연구를 가리키는 것이었다. 문맥 혼동을 막기 위해 “두 번째 영상이 소개한 연구의 DOI 원문”으로 명확히 수정했다.
- 두 번째 영상의 DOI `10.1103/j7z8-kbvr`는 이번 외부 조회에서 열리지 않아 검증 상태를 미확인으로 유지한다.
- 외부 원문: https://www.frontiersin.org/journals/astronomy-and-space-sciences/articles/10.3389/fspas.2026.1839487/full

### 12.2 자립·회복력 연구계획 4편 재열람
- `plan-01-offline-knowledge-energy-maintenance.md`: 오프라인 지식, 전력 예산, 정비, 제한 제조를 단계별로 구분하고, 완전한 자율 기계 문명이나 반도체 제조 자립을 단기 목표로 주장하지 않는다.
- `plan-02-distributed-ai-civilization-continuity.md`: 한 모델의 무제한 자율성보다 replaceability, 독립 노드, 검증된 백업, 복구 실험을 중심에 둔다.
- `plan-03-atlas-physical-intelligence.md`: 센서 기반 오프라인 관측 노드를 첫 목표로 하고, 실제 하드웨어 검증 전에는 설계 사양으로만 취급한다.
- `plan-04-36-month-execution-roadmap.md`: 36개월 로드맵을 수립했지만, 실제 장비 실행·검수·독립 재현이 완료되지 않으면 일정만으로 완료 처리하지 않는다고 명시한다.
- 네 문서 모두 계획·설계이며, 하드웨어 실증이나 독립적 생존 능력의 증거는 아니다.

### 12.3 후속 문서 수정 확인
- 노트 01 문맥 명확화 커밋: `44bf27a4243820af100d1d3b84fabcb5029d5b8c`.
- 저장 후 파일을 다시 읽어 “두 번째 영상이 소개한 연구의 DOI 원문은…”이라는 구체적 표현을 확인했다. 노트의 최신 blob SHA는 `f0ae15798df3c5a587b1b4e23f6e96056760e7e9`이다.


## 13. 재개 테스트·창작 자료 후속 검증 — 2027-01-01 04:00 KST

### 13.1 가속도 상태의 SQLite 재개 보존 — 이전 우려 해소
- PR #42의 현재 head b9e31ad0ffefcfb3923a5efe4765be8f0b5a0275에서 storage.py를 직접 읽었다. commit_day는 asdict(person) 전체를 JSON으로 저장하고, load_state는 JSON 전체를 복원하며, SocialSimulation.resume는 Citizen(**row)로 시민을 재구성한다. 따라서 momentum_state도 저장·복원된다.
- tests/test_social.py의 test_resumed_run_matches_uninterrupted_run_and_event_ids 본문을 직접 확인했다. 10명·4일 테스트에서 2일 SQLite 실행 후 재개한 결과와 연속 메모리 실행 결과의 events, ledger, diaries, 그리고 vars(person) 전체를 비교한다. 시민 전체 상태 비교에 momentum_state가 포함된다.
- 따라서 가속도 상태가 재개 시 유실되는지 확인 필요라는 이전 우려는 해소된 것으로 정정한다. 다만 장기 실행, 대규모 재개, 구버전 DB 마이그레이션, 손상 복구는 이 테스트로 입증되지 않는다.
- PR #42 최신 head의 workflow run 51844452650은 성공으로 확인했다. PR #43 head의 run 52958217345도 성공이다. PR #42는 open/non-merged, PR #43은 open/draft/non-merged이며, #43은 #42를 base로 하는 stacked PR이다.

### 13.2 PR #43 테스트의 실제 범위
- PR #43 신규 테스트 파일을 feature branch에서 직접 읽었다.
- SQLite의 events, ledger, diaries, citizens, households를 JSONL로 내보낸 결과가 원본 persisted history와 필드·순서까지 일치하는지 검사한다.
- export 전후의 history 및 persisted state를 비교해 읽기/내보내기 작업이 원본을 변경하지 않는지 검사한다.
- 10,000명 fixture의 시민·가구 ID 고유성과 household/relationship 참조 무결성을 검사한다.
- 이 테스트는 10,000명 전체를 장기간 실행하는 현실성 검증이 아니다. 10개 합성 시작 프로필을 복제한 fixture의 링크 구조와 내보내기 경로를 검사한다.

### 13.3 창작 원칙 및 기존 결과물 재검토
이번 실행에서 다음 자료를 직접 다시 읽었다.
- principles/creative-writing.md: 첫 연상에 안주하지 않고 멀리 떨어진 재료를 탐색하되, 인물의 개인사·몸·생계·관계에 용접해 인과로 작동시켜야 한다는 버려지는 1% 원칙을 확인했다. 희귀어 삽입이나 무작위 기괴함은 성공으로 보지 않는다.
- docs/creative-output-review-archive.md: 초안·비평·자체 분석·수정본을 분리 보존하고, 기존 비평을 실제로 읽은 뒤 창작하며, 저장 후 재조회해야 한다는 절차를 확인했다.
- creative/diary/2026-12-31.md 및 creative/diary/2026-12-25-purpose-of-diary.md: 23세 제과점 시간제 노동자의 급여 기록, 학원 등록 조건, 노트북 마련, 가족·동료 관계가 연속 조건으로 남아 있음을 확인했다. 일기 목적은 일기 분량 자체가 아니라 욕망·선택·비용·인과의 장기 축적이다.
- creative/short-fiction/back-door-2026-12-23.md: 후면 동선과 주민의 이동 선택을 중심으로 한 단편 및 자체 비평을 읽었다. 주인공의 직업적 대가와 일부 사물의 출처가 약하다는 자체 비평이 기록돼 있다.
- creative/short-fiction/button-jar-2026-12-23.md, creative/short-fiction/last-number-2026-12-23.md: 각각 단추·납 활자를 상징처럼 남기는 결말, 갈등 압력과 화자의 비용이 약하다는 자체 비평을 확인했다. 두 작품의 공통 실패는 작은 물건을 보관하는 행동을 인물 변화로 과대평가하고, 사건의 인과와 실제 대가를 충분히 만들지 못한 점이다.
- archive/2026-12-23/creative-work/zero-point/revision-02.md: 저울 오차와 배 거래, 폐업을 앞둔 거래 관계의 개작본 및 자체 점검을 읽었다. 저울의 0.04 표시를 기술적 원인으로 확정하지 않고, 결말의 배 한 개 추가 제공이 죄책감인지 습관인지 아직 불명확하다는 미해결 비평을 확인했다.
- 이번 실행에서 위 문서들을 읽었지만, 저장소의 모든 단편·모든 일기·모든 창작 아카이브를 전부 정독했다고 주장하지 않는다.

### 13.4 현재 판단
- 가속도 상태의 SQLite 저장·재개는 구현 코드와 10명 결정론 회귀 테스트로 확인됐다. 별도 구현 수정은 필요하다고 판단하지 않는다.
- PR #42/#43의 CI는 성공했지만, 사용자 승인 없이 병합하지 않는다.
- 창작 자료의 핵심 재발 방지 기준은 욕망을 설명하는 데 그치지 않고, 인물의 선택이 실제 시간·돈·관계·직업상 비용을 바꾸도록 설계하는 것이다.
- 이 감사는 계속 진행 중이다. 전체 144개 Markdown, 모든 과거 커밋, 523개 Actions 개별 로그, 7개 바이너리의 시각 검수는 여전히 완료되지 않았다.


## 14. Actions 실패 로그 및 연구 자료 추가 조사 — 2027-01-01

### 현재 Actions 상태와 대표 실패 원인
- main의 활성 workflow 파일은 7개: evaluator, Aida cinematic v1/v2, Aida sheep MP4, swimsuit GIF, ChatGPT export import, one-person simulator.
- 전체 523회 실행 중 대표 실패/후속 성공 로그를 개별 열람했다. 최신 조회 상태: evaluator 53020391994 성공, Aida v2 52990877226 성공, Aida v1 52989173268 성공, GIF 52988049904 성공, sheep MP4 52981620940 성공, simulator 52958217345 성공.
- Aida v2 52990746394는 ZeroGPU가 190초 GPU 요청을 한도 초과로 거부했다. 다음 커밋에서 추론 시간을 공개 서비스 한도에 맞춰 조정한 뒤 52990877226 성공.
- Aida v1 52989104488은 setup-python이 저장소에 없는 requirements.txt/pyproject.toml을 찾다가 실패했다. manifest 탐색 제거 후 52989173268 성공.
- GIF 52988031772는 렌더링 성공 후 검증식이 프레임 구분자 바이트를 잘못 세어 실패했다. byte-count assertion 제거 후 52988049904 성공. 로그에서 GIF89a, 1,472,469 bytes, 48 frames, 4.0초 확인.
- v1 성공 로그 ffprobe: MP4 672x832, 16fps, 81 frames, 5.0625초, 1,238,542 bytes. v2도 MP4 672x832, 16fps, 81 frames, 5.0625초이며 GIF도 672x832, 81 frames. metadata JSON을 읽고 파일을 main에 커밋했다.
- 위 검증은 생성 파일의 존재·컨테이너·크기·프레임 수만 확인한다. 인물 유사도, 손·해부학, 프레임 일관성, 영화 수준 품질은 검증하지 않았다. 7개 바이너리는 시각적으로 보지 않았다.
- PR #43 첫 실패 52957692458은 JSONL에 없는 day 필드를 읽은 KeyError. date 필드로 수정한 후 52958217345 성공.
- PR #42 12월 25일 실패 51844385037은 기대 diary rows 70, 실제 41. 이벤트 기반 일기 생성 방식에 맞춰 벤치마크 기대치를 조정한 후 51844452650 성공.
- evaluator 53018361606은 critical_failure가 있는 baseline 점수를 pass로 센 테스트 기대값 오류였고, 두 assertion만 수정 후 53020391994 성공. evaluator 구현은 변경하지 않았다.

### 연구 자료 추가 열람
- learning/youtube-channel-study/video-study-10-living-systems-as-batteries-bioelectrochemistry.md: 생물전기화학, 미생물 연료전지, 바이오하이브리드의 기술과 한계. 생명은 엄밀한 배터리가 아닌 열린 비평형 시스템이며, 실험실 전류를 산업 전력 생산으로 과장하지 않도록 한다.
- video-study-11-ai-biological-hybrid-intelligence.md: 오가노이드, 생체하이브리드, 세균 리저버 컴퓨팅. AI 모델 가중치·학습 이력·정체성을 생물조직에 복사하는 기술은 확립되지 않았으며, 디지털 기준선과의 비교가 필요하다. 점자 오가노이드 실험을 장기 학습·가소성의 증거로 확대하지 않는다.
- video-study-12-origin-of-life-self-replication-evolution.md: RNA 세계, 대사 우선, 자기촉매 네트워크, 원시세포, 복제 오류, 협력·기생·공생, 인공생명과 AI 자기수정의 차이. 생명의 기원을 단일 확정 경로로 단정하지 않는다.
- research/everyday-life의 자동차 정비, 제과제빵, 주거 양극단, 소규모 음식점 자료 4편을 다시 열람했다. 공통 원칙은 공식 자료·표본 연구와 특정 현장 관찰을 구분하고, 제한된 표본이나 평균을 모든 개인·점포의 전형으로 일반화하지 않는 것이다.
- learning/autonomous-resilience의 오프라인 지식·에너지 유지보수, 분산 AI 문명 연속성, Atlas 물리 지능, 36개월 로드맵 4편을 열람했다. 모두 계획·설계 문서이며 실제 하드웨어 실증으로 취급하지 않는다.

### 남은 한계
- 523개 Actions 개별 로그를 모두 읽은 것은 아니다. 대표 실패/후속 성공 로그와 현재 7개 workflow의 최신 상태만 확인했다.
- 144개 Markdown 전체 본문 정독, 전체 커밋 이력, 7개 바이너리의 시각 검수는 미완료.
- PR #42/#43은 사용자 승인 없이 병합하지 않으며 시뮬레이터 구현 파일을 임의 수정하지 않는다.
