# Atlas-Memory 저장소 감사 — 2027-01-01 후속 기록

- 기준 브랜치: `main`
- 감사 기준 커밋: `8ae5e30c36b93482f4478e4242875ff1081e756c`
- 범위: 재귀 파일 인벤토리, 핵심 운영 문서, 프로젝트 코드·테스트, 이슈/PR 메타데이터, Actions 전체 실행 이력, 자기개선 평가기 CI 수정
- 상태: 인벤토리와 주요 동작 감사 완료 / 185개 파일 본문 전체 정독 및 모든 바이너리 시각 검수는 미완료

## 1. 저장소 인벤토리

재귀 트리 조회 결과 `truncated=false`:
- 파일 185개: Markdown 143, Python 22, YAML 7, HTML 4, JSON 2, JPG 1, MP4 3, GIF 3.
- 디렉터리 43개.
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
7. 나머지 185개 파일의 본문 전체 정독, 과거 커밋 전체 diff 검토, 이슈 첨부 바이너리 검수는 별도 잔여 감사 범위로 유지.

## 8. 조사 한계

- 전체 재귀 파일 트리는 완전히 조회했다.
- 주요 README/AGENTS/backlog, 기억 프로토콜, 플랫폼·엔진 설계, 시뮬레이터 핵심 코드·테스트, 자기개선 문서·평가기, 모든 현재 workflow, 영상 프로젝트 소스와 메타데이터를 읽었다.
- 그러나 Markdown 143개 전체의 본문을 모두 정독하지는 않았다. 전체 커밋 이력도 최신 100개만 열람했고, 이슈 #1·#2의 댓글 외에 댓글이 없는 이미지 이슈는 첨부 이미지 내용까지 열지 않았다.
- Actions 523개는 모두 집계했지만 모든 실행 로그 523개를 전부 읽은 것은 아니다.
- 바이너리 7개(JPG 1, MP4 3, GIF 3)는 Git 트리에서 존재 확인만 했으며 시각적 내용은 독립 검수하지 않았다.
- 따라서 이 기록은 주요 프로젝트·상태·실패 원인을 다룬 후속 감사이지, 모든 파일·모든 과거 이력·모든 바이너리의 완전 정독 완료 보고가 아니다.
