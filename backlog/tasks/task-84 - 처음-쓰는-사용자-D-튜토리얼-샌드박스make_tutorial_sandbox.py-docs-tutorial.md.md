---
id: TASK-84
title: '처음 쓰는 사용자 D: 튜토리얼 샌드박스(make_tutorial_sandbox.py) + docs/tutorial.md'
status: In Progress
assignee: []
created_date: '2026-12-11T13:15:00Z'
updated_date: '2026-12-11T14:10:00Z'
labels:
  - onboarding
  - docs
dependencies: []
documentation:
  - /Users/flynn_macpro/.claude/plans/happy-honking-bird.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경
정해 둔 순서 4번의 네 번째(마지막) 카드. 계획: ~/.claude/plans/happy-honking-bird.md 카드 D.
설치(A) · 프로필(B) · 서명(C)까지 갖춰도, 처음 쓰는 사람은 훅이 '언제 무엇을 왜 막는지'를 실제로 겪어 보기 전에는 워크플로를 이해하기 어렵다. 진짜 저장소에서 처음 겪으면 위험하고 막혔을 때 당황한다. 버려도 되는 연습 저장소와 따라 하기 문서가 필요하다.

## 범위
- scripts/make_tutorial_sandbox.py <경로>(py, decision-26): 원격 없는 git 저장소 + backlog init, 예제 소스(작은 함수 하나) · 테스트, .claude-code-agile-hooks.json(testCommand · testFirst), To Do 카드 1장(SOAP 계획 · AC 2 · DoD 1)을 draft → 승격으로 만들어 main 에 커밋. 마지막에 다음 할 일(Plan-Approved 서명 명령)을 안내
- docs/tutorial.md: 그 샌드박스에서 Claude 세션으로 따라가는 순서 — 카드 읽기 → 사람 서명(Plan-Approved) → In Progress · task 브랜치 → 테스트 먼저 → 구현 → Done → push. 훅이 막는 장면 3개(서명 없이 착수, 테스트 표식 없이 Done, Done 전 push)를 일부러 한 번씩 겪고 메시지 읽는 법을 적는다
- README 설치 절 끝에 튜토리얼 링크
- 참고: agent-orchestrator scripts/make-sandbox.sh(AO-33) — 읽기만, 그 저장소는 고치지 않는다

## 비즈니스 규칙
- B1 (AC #1) 이미 있는 경로(빈 디렉터리 제외)에는 만들지 않는다 — 사용자 작업을 덮지 않는다
- B2 (AC #1) 샌드박스 카드는 require_implementation_plan 의 SOAP · AC · DoD 검사를 통과하는 형식이다(훅 코드로 확인)
- B3 (AC #2) 튜토리얼의 명령 · 막힘 메시지 인용은 실제 훅 메시지와 맞는다(테스트로 대조)

## 하지 않는 것
샌드박스에서 Claude 를 자동 실행하지 않음(사람이 세션을 연다), 원격 저장소 · PR 만들기, 서명 대행
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 scripts/make_tutorial_sandbox.py <경로> 가 원격 없는 git 저장소(main)를 만들고 backlog init · 예제 소스와 테스트 · .claude-code-agile-hooks.json(testCommand · testFirst) · To Do 카드 1장을 커밋한다. 카드는 require_implementation_plan 의 SOAP · AC · DoD 검사를 통과하고(B2), 만든 직후 testCommand 가 통과한다. 비어 있지 않은 기존 경로에는 아무것도 만들지 않고 종료 코드 2(B1). 끝에 Plan-Approved 서명 명령을 안내한다
- [ ] #2 docs/tutorial.md 가 샌드박스 만들기 → 카드 읽기 → Plan-Approved 서명 → In Progress · task 브랜치 → 테스트 먼저 → 구현 → Done → push 순서와, 일부러 겪는 막힘 3장면(서명 없이 In Progress, 테스트 표식 없이 Done, Done 전 push)을 담는다. 문서에 인용한 막힘 메시지는 실제 훅 출력과 맞는다(B3)
- [ ] #3 README 설치 절 끝에 docs/tutorial.md 링크가 있다
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 coverageCommand 100% · source-header lint --strict 출력을 Notes 에 첨부
- [ ] #2 [수동 검증] 유저가 샌드박스를 만들고 튜토리얼을 처음부터 끝까지 한 번 따라가 막힘 3장면을 확인(걸린 곳 · 고칠 점을 Notes 에)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
### Subjective
유저(2026-12-09): 4번 처음 쓰는 사용자 준비 — 튜토리얼 = 샌드박스 + 문서. 계획 카드 D.

### Objective
- 참고 구현: agent-orchestrator scripts/make-sandbox.sh(AO-33, sh) — git · backlog init, To Do 카드를 draft → 승격으로 만들어 main 커밋, 끝에 서명 안내. decision-26 에 따라 이쪽은 py
- 막힘 메시지 출처: require_implementation_plan(서명 없이 In Progress), require_test_first(표식 없이 Done), pre_push_check(Done 전 push)
- 카드 형식 검사: require_implementation_plan.soap_problems 등 훅 함수

### Assessment
샌드박스는 subprocess 로 git · backlog 를 부르는 순수 py 로 만들고, 테스트는 tmp 경로에서 실제로 만든 뒤 훅 함수로 카드 형식을, testCommand 실행으로 초기 통과를 확인한다(backlog CLI 없으면 건너뜀). 튜토리얼의 메시지 인용은 각 훅을 가짜 입력으로 불러 나온 문구와 대조한다.

### Plan
1. AC #1 테스트(새 경로 생성 · 카드 형식 · testCommand 통과 · 기존 경로 거부) → make_tutorial_sandbox.py.
2. AC #2 · #3 테스트(문서 순서 · 막힘 3장면 · 메시지 대조 · README 링크) → docs/tutorial.md · README.
3. coverage · lint → 유저가 튜토리얼 따라가기 → Done → PR.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
- `2026-12-17` 자동 검증 실측:
  - `pytest -q scripts/test_make_tutorial_sandbox.py`: `10 passed` (`env` 격리 `HOME`에서 `.tool-versions` · `ASDF_DATA_DIR` · `UV_CACHE_DIR` · `UV_OFFLINE=1` 보존으로 `uvx --with pytest` 오프라인 통과 확인)
  - `source-header lint --strict scripts/make_tutorial_sandbox.py scripts/test_make_tutorial_sandbox.py`: `exit 0` (`make_tutorial_sandbox.py` `---- 1..4` 번호 순서 교정 완료)
  - 참고: `DoD #2` 수동 튜토리얼 따라가기는 사용자 확인 대기(`status: In Progress` 유지).
<!-- SECTION:NOTES:END -->
