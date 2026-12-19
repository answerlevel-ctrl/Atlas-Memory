# Atlas-Memory

대화와 프로젝트의 기억을 장기 보존하고, 다음 작업에서 다시 찾아 쓸 수 있게 정리하는 저장소다.\n\n> **공개 여부 경고:** 2026-12-20 확인 시 이 저장소는 GitHub에서 Public 상태였다. Private로 전환하기 전에는 대화 원문, ChatGPT 내보내기 ZIP, 개인정보를 업로드하지 않는다.

> **중요:** GitHub에 파일을 저장했다고 ChatGPT가 새 대화에서 자동으로 읽거나 기억하는 것은 아니다. 새 대화에서는 관련 파일을 다시 불러오는 단계가 필요하다. 자동 동기화가 구현·검증되기 전까지는 수동 저장과 재확인을 기본으로 한다.

## 문서 지도

| 영역 | 목적 | 시작 문서 |
|---|---|---|
| 대화 기록 | 날짜별 대화의 결정·진행·미완료 사항 | [conversations/](conversations/) |
| 과거 대화 복원 | 스크린샷에서 확인한 과거 대화의 주제별·시간순 복원 | [1차 복원본](archive/old-conversation-reconstruction-2025-2026-v1.md) |
| 기억 운영 규칙 | 저장·검증·복원 절차 | [기억 저장 프로토콜](docs/memory-protocol.md) |\n| ChatGPT 내보내기 | 원본 대화 내보내기·보관·복원 | [내보내기·복원 절차](docs/chatgpt-export-and-restore.md) |\n| 내보내기 변환기 | conversations.json을 Markdown으로 변환 | [변환 스크립트](scripts/import_chatgpt_export.py) · [GitHub Actions](.github/workflows/import-chatgpt-export.yml) |\n| 기록 템플릿 | 원문 보존용 공통 양식 | [대화 기록 템플릿](templates/conversation-record-template.md) |
| 창작 원칙 | 시놉시스·소설의 지속 적용 원칙 | [창작 원칙](principles/creative-writing.md) |\n| 공소비당 | 소비권 중심 정치경제 구상 | [공소비당 구상](projects/commonsumption-party.md) |\n| 과학국가 | 과학기술·연구 자율성 중심 국가 구상 | [과학국가 구상](projects/science-state.md) |
| 엔진 설계 | Atlas 엔진 구조·최적화·버전 관리 | [엔진 아키텍처](docs/architecture/ATLAS_ENGINE_ARCHITECTURE_OPTIMIZATION_VERSIONING_v1.0.md) |
| 경제 시뮬레이터 | 경제 예측형 사회 시뮬레이터 개발 설계 | [개발 설계서](reports/economy-simulator/경제_예측형_사회_시뮬레이터_개발설계서_v1.0.md) |
| 원본 이미지 | 스크린샷 원본 보관 | [Issue #3](https://github.com/answerlevel-ctrl/Atlas-Memory/issues/3) · [Issue #4](https://github.com/answerlevel-ctrl/Atlas-Memory/issues/4) · [Issue #5](https://github.com/answerlevel-ctrl/Atlas-Memory/issues/5) |

## 저장소 원칙

1. 원본·전사·요약·해석·확정 결정을 구분한다.
2. 기존 기록은 보존하고, 수정·보완은 새 버전 또는 별도 변경 이력으로 남긴다.
3. 출처가 확인되지 않은 내용은 사실처럼 쓰지 않는다.
4. 대화 원문을 확보하지 못한 경우 축어록이라고 부르지 않는다.
5. 저장 후 파일을 다시 읽어 저장 성공을 확인한다.
6. 비밀번호, API 키, 토큰 등 비밀정보는 저장하지 않는다.
7. 개인 데이터는 프로젝트에 필요한 최소한만 저장하고 공개 저장소에 민감정보를 올리지 않는다.

## 현재 복원 상태

- Issue #3~#5에 연결된 이미지 링크: 합계 315개(192 + 58 + 65).
- [1차 복원본](archive/old-conversation-reconstruction-2025-2026-v1.md)은 주제별 요약·재구성 문서다.
- 315장 전체의 OCR 전수 검수와 대화 원문 축어록은 완료되지 않았다.
- 날짜별 대화 기록도 모든 ChatGPT 메시지를 자동 수집하는 시스템이 아니다.

## 다음 우선순위

1. 스크린샷 315장의 날짜·대화 경계·OCR을 검증한다.
2. 확인 가능한 메시지만 원문 전사본으로 분리한다.
3. 공소비당·과학국가 등 개념 문서를 원본 근거와 함께 독립적으로 정리한다.
4. 대화 저장·검색·새 세션 복원 절차를 반복 시험한다.
