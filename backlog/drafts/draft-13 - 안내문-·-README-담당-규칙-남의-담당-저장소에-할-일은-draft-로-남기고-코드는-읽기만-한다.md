---
id: DRAFT-13
title: '안내문 · README 담당 규칙: 남의 담당 저장소에 할 일은 draft 로 남기고 코드는 읽기만 한다'
status: Draft
assignee: []
created_date: '2026-12-08T09:51:00Z'
labels:
  - workflow
  - agents
dependencies: []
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
<!-- SECTION:DESCRIPTION:END -->
