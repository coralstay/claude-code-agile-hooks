---
id: DRAFT-12
title: 종료 훅 · 커밋 훅 · 단계 훅이 서로 막는 막다른 길 — 출구 안내와 판정 기준
status: Draft
assignee: []
created_date: '2026-11-29T09:05:00Z'
labels:
  - hooks
  - friction
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경(2026-11-29 coralstay-software-factory)
재초기화 전 카드 TASK-19 가 main 에 In Progress 로 남아 있었다. 그 상태에서 main 에 draft 를 만들자(커밋 안 한 파일) 세 훅이 서로 막았다.
1. 종료 훅 block_stop_if_dirty.py: 진행 중 카드 + 커밋 안 한 변경 → 턴 종료 차단(stop_hook_active 무시, 반복 차단)
2. 커밋 훅 pre_commit_check.py #9 · #10: 진행 중 카드가 있으면 task/ 브랜치가 아닌 곳(main)의 커밋 차단
3. 단계 훅 require_stage_committed.py: 커밋 안 한 backlog/ 변경이 있으면 -s Done 등 상태 전환 차단
원인 카드(TASK-19)를 닫으려 해도 3이 막고, 커밋하려 해도 2가 막아 1이 계속 막는다. 출구는 task/<ID> 브랜치를 새로 만드는 것 하나였고, 어느 메시지도 그걸 알려 주지 않았다. 유저: "드래프트에 남겨."

## 결함
- D1 종료 훅은 지금 커밋이 가능한지 보지 않는다: main + 진행 중 카드면 커밋 훅이 막는데도 "커밋하라"고만 한다(출구 안내 없음)
- D2 세 훅 모두 "이 변경이 어느 카드의 일인가"가 아니라 "저장소에 진행 중 카드가 하나라도 있는가"로 판정한다 — 방치된 카드 하나가 main 전체를 잠근다
- D3 진행 중 카드가 있는 저장소의 main 에서 draft create 를 막거나 경고하는 장치가 없다(이번 계기)

## 범위(안) — 계획 단계에서 정한다
- 종료 훅 · 단계 훅 메시지에, 현재 브랜치가 task/ 가 아니고 진행 중 카드가 있으면 출구(그 카드의 task/<ID> 브랜치로 옮겨 커밋, 또는 카드 정리)를 함께 안내
- D2 · D3 를 고칠지(판정을 "현재 브랜치의 카드" 기준으로 바꾸기 등)는 따로 정한다 — 관련: DRAFT-11(task/ 가 아닌 브랜치 생성 차단)

## 하지 않는 것
훅 우회 경로 추가, stop_hook_active 를 통과 조건으로 되돌리기
<!-- SECTION:DESCRIPTION:END -->
