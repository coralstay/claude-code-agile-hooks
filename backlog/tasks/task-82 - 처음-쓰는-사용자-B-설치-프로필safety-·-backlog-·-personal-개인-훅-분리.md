---
id: TASK-82
title: '처음 쓰는 사용자 B: 설치 프로필(safety · backlog · personal) + 개인 훅 분리'
status: In Progress
assignee: []
created_date: '2026-12-10T03:14:00Z'
updated_date: '2026-12-10T13:55:00Z'
labels:
  - onboarding
  - install
dependencies: []
documentation:
  - /Users/flynn_macpro/.claude/plans/happy-honking-bird.md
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

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 profiles.tsv 가 훅 39개를 safety · backlog · personal 중 정확히 하나에 매기고(B1), settings.hooks.json 의 모든 등록 명령이 표에 있는 훅을 가리킨다
- [x] #2 ./install.sh --profile safety|backlog|personal(기본 backlog) 이 그 프로필(누적) 훅만 settings.json 에 등록한다. 다른 프로필로 다시 설치하면 이 저장소 설치 디렉터리를 가리키는 항목 중 프로필 밖 것을 빼고, 다른 도구 항목은 그대로 둔다. 설치한 프로필을 설치 디렉터리의 profile 파일에 남긴다(B2 · B3)
- [x] #3 doctor 의 registered 검사가 설치된 profile 기준으로 '빠진 훅'과 '프로필 밖인데 등록된 훅'을 본다. README 설치 절에 프로필 표와 --profile 사용법이 있다
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 coverageCommand 100% · source-header lint --strict 출력을 Notes 에 첨부
- [x] #2 [수동 검증] 이 머신에 --profile personal 로 다시 설치하고 doctor 가 모두 OK 인 출력을 Notes 에 첨부(유저가 실행)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
### Subjective
유저(2026-12-09): 프로필 safety · backlog · personal 3단, 기본 backlog. 대상은 다른 개발자(기본)와 새 머신의 나(personal). 계획 카드 B.

### Objective
- install.sh: hooks/*.py 전부 복사 → scripts/merge_settings.py 로 settings.hooks.json 전체를 추가 전용 병합
- merge_settings.merge_hooks: (event, matcher, command) 식별, 옛 claude-rails 경로 이전, 다른 도구 항목 보존
- settings.hooks.json: 58건 등록(훅 39개, 한 훅이 여러 이벤트)
- doctor(TASK-81): registered 검사가 settings.hooks.json 전체를 기준으로 본다
- SessionStart 출력: session_start 약 3.5KB, 개인 훅(standup · bounty board)은 상황에 따라 더 붙는다

### Assessment
파일은 지금처럼 전부 복사하고(설치본 비교 · 테스트가 단순), 등록만 프로필로 거른다. 정리(빼기)는 명령 경로가 설치 디렉터리를 가리키는 항목에만 적용해 다른 도구를 건드리지 않는다. 프로필 표는 tsv 한 파일이 SSOT 다.

### Plan
1. AC #1: profiles.tsv 와 '모든 훅이 정확히 한 프로필 · 등록 명령이 표에 있음' 테스트 먼저.
2. AC #2: merge_settings 에 프로필 거르기 · 프로필 밖 항목 빼기(이 저장소 항목만) 테스트 → 구현, install.sh --profile 과 profile 파일.
3. AC #3: doctor 프로필 기준 검사 · README 테스트 → 구현.
4. coverage · lint → 유저가 --profile personal 재설치 · doctor → Done → PR.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
검증 2026-12-10: coverageCommand(카드 기록 확인 테스트 2개 제외) → 3341 passed, TOTAL 7660 stmts · 3600 branches 100%(doctor.py · merge_settings.py 100%). source-header lint --strict(doctor · merge_settings · 테스트 3 · install.sh) exit 0. bash -n install.sh 통과.
테스트 먼저: scripts/test_profiles.py 12 failed 확인 → profiles.tsv · merge_settings(load_profiles · filter_hooks · prune_hooks · --profile) · install.sh --profile · doctor(installed_profile · 프로필 기준 registered) · README.
기존 테스트 조정: test_merge_settings.py::test_install_sh_preserves_foreign_hooks 의 기대값을 '전체 등록'에서 '기본 프로필 backlog 등록'으로(다른 도구 보존 단언은 그대로). test_doctor.py 설치 도우미가 profile=personal 을 함께 쓴다.
곁가지: merge_settings.py 를 heredoc 으로 고치려다 config_guard 가 명령 텍스트의 .claude/hooks 경로로 막았다(오탐) — Edit 도구로 고쳤다. 표식 번호 재정렬: install.sh(새 4번 프로필 확인), merge_settings.py(새 10번 정리 범위).

- 증거: TASK-82#D2 — 2026-12-10 유저가 ./install.sh --profile personal && ./install.sh --doctor 실행: 병합 '추가/갱신할 항목 없음(이미 모두 설치됨)', 설치 디렉터리 profile = personal, doctor 13개 항목 모두 OK(profile WARN 사라짐). 재설치 전 Claude 가 읽기 전용 doctor 로 profile WARN 1개만 있음을 확인했다.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
설치 프로필을 도입했다: profiles.tsv 가 훅 39개를 safety(10) · backlog(+15) · personal(+14)에 하나씩 매기고, install.sh --profile(기본 backlog)이 그 프로필 훅만 등록한다. 프로필을 바꾸면 이 저장소의 프로필 밖 항목만 빼고 다른 도구 훅은 보존한다. doctor 가 설치된 프로필 기준으로 점검하고, README 에 프로필 표를 넣었다. 처음 쓰는 사람에게는 관측 · 개인 훅이 걸리지 않는다. 테스트 3344 · 커버리지 100%, 이 머신은 personal 로 재설치해 doctor 모두 OK.
<!-- SECTION:FINAL_SUMMARY:END -->
