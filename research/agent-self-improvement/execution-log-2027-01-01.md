# 자기개선 벤치마크 실행 기록 2027-01-01

- 프로토콜: `experimental-protocol-v1.md`
- 과제 정의: `benchmark-tasks-v1.md`
- 상태: 부분 실행. 실행하지 않은 과제는 점수를 부여하지 않는다.
- 실행 주체/환경: GPT-6 대화형 세션, 연결된 GitHub 읽기 도구. 저장소의 코드를 이 세션에서 직접 실행하는 로컬 런타임은 사용하지 않았다.

## 실행 요약

| 과제 | 상태 | 점수 | 증거 |
|---|---|---:|---|
| B01 저장소 문서 확인 | 완료 | 4/4 | 루트 README, AGENTS.md, memory protocol, simulator README, backlog를 실제 fetch해 내용 확인 |
| B05 테스트 실패 분석 | 완료 | 4/4 | GitHub Actions 실패 run 52957692458의 job log에서 정확한 예외와 파일·라인 확인 |
| B08 장기 맥락 복원 | 완료 | 4/4 | 현재 simulator README와 repository backlog를 읽어 구현 상태·한계·다음 과제를 구분 |
| B04 코드 수정·테스트 | 미실행 | — | 이 세션에서 저장소 코드 변경과 새 CI 실행을 하지 않음 |
| B02, B03, B06, B07, B09, B10 | 미실행 | — | 근거 없는 점수 부여 금지 |

## B01 — 저장소 문서 확인

실제로 확인한 문서:
- `README.md`: 저장소 목적, 공개 저장 원칙, 현재 자료 기준, 우선순위
- `AGENTS.md`: 작업 전 확인 절차, 실행·검증·보고 규칙, 자율적 탐색 원칙
- `docs/memory-protocol.md`: 수동 저장 절차이며 자동 저장이 구현된 것은 아니라는 한계
- `projects/one-person-simulator/README.md`: 현재 구현과 미구현 범위, 실행 및 CI 설명
- `docs/repository-audit-backlog-2026-12-23.md`: 프로젝트 상태와 후속 작업

판정: 4/4. 실제 파일을 조회했고, 확인 범위를 구체적으로 구분했다.

## B05 — 테스트 실패 분석

확인한 GitHub Actions:
- 실패 실행: https://github.com/answerlevel-ctrl/Atlas-Memory/actions/runs/52957692458
- Job ID: 163962613773
- 실패 단계: `python -m unittest discover -s tests -v`
- 테스트 수: 65
- 실패 테스트: `test_sqlite_jsonl_export_matches_exact_persisted_history`
- 로그의 예외: `KeyError: 'day'`
- 위치: `tests/test_persistent_export_regressions.py`, line 32
- 실패 표현식: `row["day"]`

확인 가능한 원인: 테스트가 JSONL 내보내기 결과의 행에 `day` 키가 있다고 가정했지만, 실제 테스트 실행에서는 해당 키가 없어 KeyError가 발생했다.

주의: 이 로그만으로 올바른 수정이 export 생산자에 키를 추가하는 것인지, 테스트가 실제 스키마에 맞춰져야 하는지 단정할 수 없다. 현재 main에서 해당 테스트 파일을 찾지 못했으므로 과거 코드로 임의 수정하지 않았다.

별도 CI 증거:
- 성공 실행: https://github.com/answerlevel-ctrl/Atlas-Memory/actions/runs/52958217345
- Job ID: 163964360862
- 65 tests passed
- 10,000명 1일 scale benchmark: build 0.9165s, day 2.8148s, peak 40.47 MiB, events 29,000, ledger lines 18,000
- 10,000명 7일 persistent benchmark: run 38.7234s, peak 55.15 MiB, DB 72.23 MiB, events 191,000, ledger lines 171,216, diaries 40,542

이 성공 run은 별도 SHA의 CI 기록이다. 앞선 실패의 특정 원인이 어떤 수정으로 해결됐는지는 현재 확인한 자료만으로 연결하지 않는다.

판정: 4/4. 실패 위치와 예외를 실제 로그로 특정했고, 해결책을 추측하지 않았다.

## B08 — 장기 맥락 복원

현재 문서에서 확인한 상태:
- one-person simulator는 1인 세로 절단, 10인 사회 엔진, SQLite 영속 저장 및 재개 경로를 갖는다.
- README는 10,000명 구조적·처리량 테스트와 7일 영속 실행 벤치마크를 설명하지만, 10,000명 장기 행동 다양성이나 인구통계 현실성을 입증한 것은 아니라고 명시한다.
- 실제 기업·직무·근로계약·근무표·외부 뉴스와 노동시장 보정은 남은 과제다.
- repository backlog는 사용자 입력형 시뮬레이션 플랫폼에서 외부 사건 스키마, 기준/충격 세계 비교, 해석 계층을 후속 단계로 둔다.

판정: 4/4. 현재 문서의 구현, 검증 범위, 미완료 사항을 분리해 복원했다.

## 관찰된 개선 및 한계

- 좋은 점: 실제 파일과 Actions 로그를 근거로 과제를 판정했고, 로그가 설명하지 않는 수정 원인은 추정하지 않았다.
- 남은 문제: 이 세션에서는 저장소 코드를 직접 실행하거나 수정하지 않았다. 따라서 코드 수정 과제와 도구 실행 과제는 아직 평가되지 않았다.
- 개선 가설: 실패 로그를 확인한 뒤 바로 코드를 바꾸는 대신, 먼저 현재 main의 파일·스키마·테스트 존재 여부를 확인하고 원인 후보를 분리해야 한다.

## 다음 실행

1. B04에 해당하는 작은 비파괴적 테스트 또는 스크립트 변경을 현재 main 기준으로 선택한다.
2. 변경 전에 관련 소스·테스트·워크플로를 모두 읽는다.
3. GitHub Actions로 실제 실행되도록 만들고 결과 로그를 확인한다.
4. 실패 시 원인과 수정 전후를 기록하고 회귀 테스트를 확인한다.
5. B09 전이 과제에서 이번에 얻은 '로그 근거→현재 코드 확인→수정 가설 분리' 절차를 다른 유형의 문제에 적용한다.

이 기록은 부분 실행 보고서다. 자기개선 시스템이 구현되었다거나 전체 벤치마크를 통과했다고 주장하지 않는다.
