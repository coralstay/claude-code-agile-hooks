---
id: TASK-80
title: '안내문 · README 담당 규칙: 남의 담당 저장소에 할 일은 draft 로 남기고 코드는 읽기만 한다'
status: In Progress
assignee: []
created_date: '2026-12-08T09:51:00Z'
updated_date: '2026-12-09T00:54:00Z'
labels:
  - workflow
  - agents
dependencies: []
documentation:
  - >-
    /Users/flynn_macpro/githubs/dev-tools/dev-toolchain/backlog/decisions/decision-25
    - 저장소를-에이전트별로-나눠-갖는다-담당은-workspace-repos.tsv-담당-열이-SSOT.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경
2026-12-08 Antigravity 가 이 저장소의 안내문(hooks/workflow_guide.md) · README · hooks/test_workflow_guide_owner.py 를 'Weak Code Ownership(남의 담당 저장소도 worktree 로 수정 허용)'으로 바꿔 main 에 push 했다(d695695).
같은 날 유저 결정: "다른 레포에서 할일이 필요하면 드래프트로 만들고 읽기만 한다." dev-toolchain decision-25 개정 카드와 같은 규칙.

## 범위
- workflow_guide.md 담당 줄: 담당 확인(dev-toolchain workspace owner) → claude 가 아니면 그 저장소에 draft 만 만들고 코드는 읽기만, unknown 은 묻기
- README 같은 규칙, test_workflow_guide_owner.py 문구 검사를 새 규칙으로
- 30줄 상한 유지(TASK-76 B4)

## 하지 않는 것
훅으로 강제(안내만), 다른 저장소

## 비즈니스 규칙
- B1 (AC #1) 안내문은 담당 표를 복사하지 않고 명령만 가리킨다
- B2 (AC #1) 안내문은 30줄 상한을 지킨다
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 hooks/workflow_guide.md 담당 줄이 새 규칙이다: 담당 확인(dev-toolchain workspace owner <경로>) → claude 가 아니면 그 저장소에 draft 만 만들고 코드는 읽기만, unknown 이면 유저에게 묻기. 담당 표를 옮겨 적지 않고 30줄 상한을 지킨다(B1 · B2)
- [x] #2 README 에 같은 규칙이 있어 안내문-README 대조 테스트가 통과하고, hooks/test_workflow_guide_owner.py 가 새 문구(draft 만 · 읽기만)를 검사한다
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 coverageCommand 100% · source-header lint --strict 출력을 Notes 에 첨부
- [x] #2 [수동 검증] 설치 후 새 세션 안내문에서 새 줄을 받는지 유저가 확인
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
### Subjective
유저(2026-12-08): "다른 레포에서 할일이 필요하면 드래프트로 만들고 읽기만 한다." Antigravity 가 같은 날 이 저장소 안내문 · README · 테스트를 Weak Code Ownership(수정 허용)으로 바꿨다(d695695).

### Objective
- workflow_guide.md 26행: 'Weak Code Ownership … 격리해 … 수정 · 커밋할 수 있으며'
- test_workflow_guide_owner.py(TASK-78, d695695 에서 수정됨) · test_workflow_guide.py(README 대조 · 30줄 상한)
- testCommand · testFirst · coverageCommand 100%, 커밋 전 테스트

### Assessment
TASK-78 과 같은 방식으로 문구만 바꾸고 테스트를 먼저 새 문구로 고친다. 실패하는 테스트는 커밋 전 테스트가 막으므로 구현과 한 커밋.

### Plan
1. test_workflow_guide_owner.py 를 새 문구로(실패 확인).
2. workflow_guide.md · README 수정 → 테스트 통과 → 커밋.
3. coverage · lint → 유저 설치 · 새 세션 확인 → Done → PR.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
검증 2026-12-09(구현 전 커밋 기준 작업 트리): coverageCommand(카드 기록 확인 테스트 1개 제외) → 3311 passed, TOTAL 7434 stmts · 3516 branches 100%. source-header lint --strict(hooks/test_workflow_guide_owner.py · hooks/workflow_guide.md) exit 0. 안내문 21줄(상한 30).
테스트 먼저: test_workflow_guide_owner.py 를 새 문구로 바꿔 4 failed 확인 → 안내문 · README 수정 뒤 카드 기록 확인 1개만 남음(이 기록으로 통과).

- 증거: TASK-80#D2 — 2026-12-09 유저가 install.sh 로 설치(출력 '설치 완료'), 설치본 workflow_guide.md = 원본(cmp), 설치된 session_start.py(cwd=/tmp) additionalContext 에 새 담당 줄 1개. 유저가 새 세션 확인 후 '컨펌함'.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Claude 가 매 세션 받는 안내문과 README 의 담당 규칙을 '남의 담당 저장소에는 draft 만 만들고 코드는 읽기만'으로 바꿨다(decision-25 2026-12-08 유저 확정). Antigravity 가 같은 날 넣은 Weak Code Ownership(수정 허용) 문구를 대신하며, 테스트가 새 문구와 옛 문구 부재를 검사한다. 3312 테스트 · 커버리지 100%, 설치 후 새 세션 확인.
<!-- SECTION:FINAL_SUMMARY:END -->
