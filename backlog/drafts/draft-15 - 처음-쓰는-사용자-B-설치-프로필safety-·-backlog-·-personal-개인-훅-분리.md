---
id: DRAFT-15
title: '처음 쓰는 사용자 B: 설치 프로필(safety · backlog · personal) + 개인 훅 분리'
status: Draft
assignee: []
created_date: '2026-12-10T03:14:00Z'
labels:
  - onboarding
  - install
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경
정해 둔 순서 4번의 두 번째 카드. 계획: ~/.claude/plans/happy-honking-bird.md 카드 B. 유저 선택(2026-12-09): safety · backlog · personal 3단, 기본 backlog, 대상은 다른 개발자와 새 머신의 나.
지금 install.sh 는 훅 39개(settings.hooks.json 등록 58건)를 무조건 전부 건다. 개인용 관측 · 기록 훅까지 남의 세션에 걸리고 SessionStart 컨텍스트가 커진다(개인 훅 출력 포함 32KB 를 넘은 적 있음).

## 프로필 표(안 — 승격 전 유저 확인)
누적: personal ⊃ backlog ⊃ safety.
- safety(10): block_dangerous_commands · case_insensitive_guard · protect_secrets · protect_tests · config_guard · config_watch · pre_git_safety_check · instructions_audit · reserved_tag_guard · pre_compact_backup
- backlog(+15): session_start · require_active_task · require_draft_first · require_implementation_plan · require_stage_committed · require_work_order · require_test_first · require_test_layout · require_coverage_on_done · pre_commit_check · pre_push_check · pre_push_coverage_check · backlog_commit_scope · block_stop_if_dirty · context_flags
- personal(+14): standup_autopilot · bounty_board · nerf_receipts · context_hogs · dead_rules_audit · dead_end_registry · recap_archive · session_logger · pipeline_trace · pr_provenance_stamp · auto_stage · permission_auto_allow · dedup_drift_guard · require_design_propagation
경계 판단: auto_stage(고친 파일 자동 stage — 다른 카드 커밋에 섞인 적 있음) · permission_auto_allow(편의, 안전 장치 아님) · dedup_drift_guard(이 저장소 개발용) · require_design_propagation(coralstay-software-factory design/ 전용)은 personal 로 둔다.

## 비즈니스 규칙
- B1 (AC #1) 모든 훅은 정확히 한 프로필에 속한다(빠짐 · 중복 없음)
- B2 (AC #2) 프로필을 바꿔도 다른 도구의 훅 항목은 settings.json 에서 건드리지 않는다 — 이 저장소 설치 디렉터리를 가리키는 항목만 더하거나 뺀다
- B3 (AC #2) 기본 프로필은 backlog 다

## 하지 않는 것
훅 동작 변경, 훅 파일 이동(DRAFT-4), 서명 설정 도우미(카드 C), 튜토리얼(카드 D)
<!-- SECTION:DESCRIPTION:END -->
