---
id: DRAFT-18
title: '처음 쓰는 사용자 D: 튜토리얼 샌드박스(make_tutorial_sandbox.py) + docs/tutorial.md'
status: Draft
assignee: []
created_date: '2026-12-11T13:15:00Z'
labels:
  - onboarding
  - docs
dependencies: []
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
