---
id: DRAFT-16
title: ~/githubs/bin 통합 CLI 우선 사용 규칙을 workflow_guide 및 SessionStart 안내에 추가
status: Draft
assignee: []
created_date: '2026-12-11T06:29:00Z'
labels:
  - hooks
  - workflow
  - cli
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경 (Why)
`~/githubs/bin/`에는 자체 CLI 18종(`dev-toolchain`, `doctree`, `req-lint`, `cli-audit`, `source-header`, `work-order`, `agent-orchestrator`, `git-commit-tool`, `krayctl`, `central-docs` 등)과 핀 고정 `@oss` 도구 39종(`backlog`, `asdf`, `rg`, `jq`, `gh`, `ruff` 등)이 단일 허브로 집약되어 있다.

에이전트가 이미 `~/githubs/bin/`에 등록된 명령을 모르고 시스템 전역 도구(/opt/homebrew, /usr/bin)나 즉석 셸 조합으로 우회 실행하는 드리프트를 막기 위해, Antigravity 규칙(`upkeep/agents/antigravity-repo-ownership.md`)에는 이미 `~/githubs/bin` 우선 사용 규칙을 반영했다. Claude Code에도 동일한 규칙을 주입해야 두 에이전트의 도구 사용 기준이 일치한다.

## 제안 동작 (How)
- `hooks/workflow_guide.md`(TASK-76 30줄 상한 유지)에 1줄 추가하거나 `session_start.py`가 `~/githubs/bin/` 존재 시 '작업 수행 시 `~/githubs/bin/` 통합 CLI를 최우선 사용(원본 목록: `~/githubs/bin/README.md` · `dev-toolchain/workspace/tools.tsv`)' 안내를 주입한다.
- (선택) `PreToolUse(Bash)`에서 `~/githubs/bin/`에 동일 도구가 있는데도 절대경로(/opt/homebrew/bin 등)로 호출할 때 1회 관측 안내를 검토한다(차단 없이 안내만).
- 참고: 전역 `dev-toolchain/.tool-versions`도 `python 3.14.11`로 상향 고정되었으므로 필요 시 이 저장소 `.tool-versions`에 `python 3.14.11` 명시 여부도 함께 검토한다.

## 완료 판정 기준 (Verify · Acceptance Criteria)
- [ ] #1 Claude Code 세션 시작 시 `~/githubs/bin/` 통합 CLI 우선 사용 지침과 SSOT 경로(`~/githubs/bin/README.md` · `dev-toolchain/workspace/tools.tsv`)가 에이전트 문맥에 주입된다
- [ ] #2 `hooks/workflow_guide.md` 30줄 상한 및 기존 `session_start.py` 단위 테스트·커버리지 100%를 유지한다

## 하지 않는 것 (Limit)
- 규칙 파일에 57종 전체 명령 표를 중복 복사하는 일(SSOT 파일만 참조)
- `~/githubs/bin/`에 없는 표준 OS 유틸리티 호출을 차단하는 일

*(타 에이전트 담당 저장소 규약 `decision-25`에 따라 `antigravity`가 초안 1장만 작성하고 코드·설정은 손대지 않음 — 담당 `claude` 에이전트가 검토·승격 후 구현)*
<!-- SECTION:DESCRIPTION:END -->
