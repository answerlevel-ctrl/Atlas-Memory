# 대화 저장 기록 — 2026-12-20
## GitHub 사진 아카이브 및 옛 대화 복원 작업

- 저장소: https://github.com/answerlevel-ctrl/Atlas-Memory
- 목적: 대화가 세션 종료나 기록 손실로 사라지지 않도록 GitHub에 보존
- 기록 종류: 현재 세션의 작업 기록 및 진행 상태
- 주의: 이 문서는 과거 315장 스크린샷의 완전한 원문 전사본이 아니다.

## 1. 사용자가 제공한 원본 아카이브

- Issue #3 사진2: https://github.com/answerlevel-ctrl/Atlas-Memory/issues/3
  - 이미지 링크 192개
  - 기존 확인 마지막 이미지 파일명: `Screenshot_20260922_173715_ChatGPT.jpg`
- Issue #4 사진3: https://github.com/answerlevel-ctrl/Atlas-Memory/issues/4
  - 이미지 링크 58개
  - 기존 확인 마지막 이미지 파일명: `Screenshot_20261108_081604_ChatGPT.jpg`
- Issue #5 사진4: https://github.com/answerlevel-ctrl/Atlas-Memory/issues/5
  - 이미지 링크 65개
  - 기존 확인 마지막 이미지 파일명: `Screenshot_20261220_054422_ChatGPT.jpg`

합계: 315개 이미지 링크. 이는 이슈 본문에서 확인된 링크 수이며, 모든 이미지가 정상적으로 열리고 판독되었다는 뜻은 아니다.

## 2. 오늘 사용자의 요청 흐름

1. 사용자는 Issue #3의 마지막 날짜와 파일명을 확인했다.
2. Issue #4와 #5를 차례로 제공하고 각 자료의 마지막 이미지 파일명을 확인했다.
3. 사용자는 사진 업로드가 끝났다고 알리고, 사진을 정리해 옛 대화를 문서화하고 GitHub에 저장한 뒤 복사할 수 있게 보여달라고 요청했다.
4. 사용자는 사진 한 장이 아니라 오늘 올린 사진 전체를 대상으로 하라고 명확히 했다.
5. 사용자는 315장의 사진 전체를 시간순으로 연결해 옛 대화의 맥락을 복원하라고 요청했다.
6. 사용자는 앞으로 스크린샷을 계속 찍지 않아도 되는지 질문했다. 대화가 사라질 수 있으므로 GitHub에 대화 자체를 저장해야 한다고 강조했다.

## 3. 생성된 1차 복원 문서

파일:
`archive/old-conversation-reconstruction-2025-2026-v1.md`

링크:
https://github.com/answerlevel-ctrl/Atlas-Memory/blob/main/archive/old-conversation-reconstruction-2025-2026-v1.md

커밋:
`bdeaf68fbaecac357b1d740918f0ba8ebf282eab`

이 문서는 생산력·자본·공소비당·과학국가·에너지·물질주의·창작·Atlas/OpenWorld 등 주제별 1차 정리다. 315장 전체를 문장 단위로 전사한 완전한 대화록은 아니다. 문서 자체도 추가 판독과 검수가 필요하다고 명시한다.

## 4. 반드시 바로잡아야 할 상태

- GitHub에 사진을 올리는 것만으로 ChatGPT의 새 대화가 자동으로 그 사진을 읽거나 기억하는 것은 아니다.
- 요약 문서를 저장하는 것과 실제 질문·답변 원문을 저장하는 것은 다르다.
- 이번에 만든 복원 문서는 대화 요약·주제 정리이지, 전체 원문 백업이 아니다.
- 315개 이미지 링크가 있다는 사실은 확인했지만, 모든 이미지의 OCR·내용 판독·대화 순서 검증이 끝난 것은 아니다.
- 이전 응답에서 전체 이미지 내용을 판독한 듯한 인상을 준 부분은 완료 사실로 간주하면 안 된다.

## 5. 앞으로의 저장 원칙

1. 중요한 작업을 마칠 때마다 현재 대화의 사용자 요청, 결정, 변경사항, 미완료 과제를 Markdown으로 저장한다.
2. 가능하면 요약만이 아니라 사용자와 assistant의 실제 메시지를 시간순으로 보존한다.
3. 원문을 확보하지 못한 구간은 요약이나 추정으로 대체하지 말고 누락으로 표시한다.
4. 저장 후 GitHub 파일을 다시 읽어 저장 여부를 확인한다.
5. 새 세션에서는 사용자가 저장소 링크나 파일을 제공하거나 연결된 도구로 불러와야 할 수 있다. GitHub 저장만으로 자동 기억이 보장되지는 않는다.
6. 자동 저장 기능이 실제로 구현·검증되기 전까지는 중요한 대화를 수동으로 저장하는 절차를 유지한다.

## 6. 다음 작업

- 315장 이미지의 실제 내용을 순서대로 판독하고 날짜·시간·대화 경계를 검증한다.
- 1차 복원 문서의 근거를 원본 스크린샷과 대조한다.
- 대화 원문을 확보할 수 있는 범위에서 별도의 시간순 원문 파일을 만든다.
- 이후 대화가 끝나기 전에 GitHub에 저장할 수 있도록 간단한 저장 절차를 정한다.


## 7. 후속 정리 작업

사용자가 문서 구조 정리를 승인해 저장소 문서 체계를 보완했다.

새로 추가한 문서:
- [저장소 안내서](../README.md): 문서 지도, 복원 상태, 운영 원칙.
- [대화 저장 프로토콜](../docs/memory-protocol.md): 원문·전사·요약 구분, 수동 저장·검증·복원 절차. 자동 저장은 아직 구현되지 않았음을 명시.
- [창작 원칙](../principles/creative-writing.md): 이야기 인과, 인물, 문장, 퇴고와 제목 원칙.
- [공소비당 구상](../projects/commonsumption-party.md): 개념과 미결정 제도 질문을 분리.
- [과학국가 구상](../projects/science-state.md): 원칙과 미결정 제도 질문을 분리.

기존 1차 복원본과 원본 이미지 이슈는 삭제하거나 덮어쓰지 않았다. 새 문서는 확정된 최종 제도 설계가 아니라, 복원 자료를 바탕으로 분리한 개념 초안이다.

저장소 안내서:
https://github.com/answerlevel-ctrl/Atlas-Memory

**현재 한계:** 이번 작업은 문서 구조와 운영 규칙을 정리한 것이다. 315장 전체 OCR, 대화 원문 전사, 자동 백업 구현은 여전히 미완료다.


## 8. ChatGPT 원본 내보내기 파이프라인 초안 추가

추가 파일:
- [ChatGPT 내보내기·복원 안내](../docs/chatgpt-export-and-restore.md)
- [대화 원문 기록 템플릿](../templates/conversation-record-template.md)
- [JSON→Markdown 변환 스크립트](../scripts/import_chatgpt_export.py)
- [GitHub Actions 변환 워크플로](../.github/workflows/import-chatgpt-export.yml)

동작 설계:
1. 사용자가 ChatGPT 설정에서 데이터 내보내기를 요청한다.
2. 내보낸 ZIP에서 conversations.json을 추출한다.
3. 저장소를 Private로 전환한 뒤 `raw/conversations.json` 경로에 업로드한다.
4. GitHub Actions가 JSON을 날짜·대화별 Markdown으로 변환해 `conversations/imported/`에 커밋한다.
5. 새 세션에서 필요한 Markdown 파일을 찾아 복원한다.

안전장치:
- 워크플로는 GitHub API로 저장소의 Private 여부를 확인하고, 공개 저장소면 변환을 중단하도록 수정했다.
- 다만 이 검사는 업로드 자체를 막지는 못한다. 공개 저장소에 원본 JSON을 먼저 올리면 즉시 노출될 수 있으므로, Private 전환 전에는 절대로 업로드하지 않는다.
- ChatGPT 계정과 GitHub 사이의 실시간 자동 동기화는 아니다. 사용자가 내보내기 파일을 올려야 파이프라인이 작동한다.
- 워크플로는 아직 실제 ChatGPT 내보내기 파일로 실행 검증되지 않았다.
