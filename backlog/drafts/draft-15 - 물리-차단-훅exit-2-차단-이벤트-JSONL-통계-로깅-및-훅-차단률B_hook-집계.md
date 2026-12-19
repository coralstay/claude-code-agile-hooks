---
id: DRAFT-15
title: 물리 차단 훅(exit 2) 차단 이벤트 JSONL 통계 로깅 및 훅 차단률(B_hook) 집계
status: Draft
assignee: []
created_date: '2026-12-10T15:39:00Z'
labels:
  - hooks
  - telemetry
  - observability
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경 (Why · 2026-12-11 실측 사각지대)
로컬 `~/.claude/hooks-logs/` 전수 집계 결과 `nerf-receipts.jsonl`(32,128건 · 도구 실패율 E_tool=2.28%)과 `pipeline/*.json`(25세션 · 계획 선행 위반률 V_plan=35.0% · 초안 승격률 P_draft=72.2%)은 실측되지만, `require_active_task.py` · `pre_commit_check.py` · `require_draft_first.py` · `protect_tests.py` · `config_guard.py` · `block_stop_if_dirty.py` 등 `sys.exit(2)` 물리 차단 훅 대부분이 차단 횟수와 사유를 파일로 남기지 않는다(`config_watch.py` 예외).

그 결과 '훅을 겹겹이 거는 게 나은지, 프롬프트 단독 제어가 나은지' 및 '어느 훅이 과도한 마찰을 유발하는지'를 판별하기 위해 워크스페이스 내부에서 자체 정의한 지표인 **훅 물리 차단률** `B_hook = N_exit2 / (N_PreToolUse + N_Stop) * 100%` (`github-gardenning/PROJECT_LIMITS_AND_IDEAS.md` §0.3 기둥 B)가 현재 측정 불가 상태다 *(결정론적 가드레일 유지 및 비대화 시 주기적 가지치기 필요성의 참고 배경: Aliabadi 2026 `arXiv:2610.32578` — 단, 6주·단일 저장소 `N=1` 사례 연구이며 `B_hook` 수식 자체는 본 워크스페이스 정의 지표다)*.

## 제안 동작 (How)
- **단독 실행 불변식 유지(내부 import 0건)**: 각 `sys.exit(2)` 차단 훅이 종료 직전 `~/.claude/hooks-logs/hook-blocks.jsonl`(환경변수 `CC_HOOK_BLOCKS_LOG` 오버라이드 가능)에 JSON 1줄을 append한다.
- **최소 비민감 스키마**: `timestamp`(UTC ISO-8601), `session_id`, `hook_name`, `event`(`PreToolUse`|`Stop`|`UserPromptSubmit`), `tool_name`, `reason_code`, `repo`(저장소 basename) — 프롬프트 원문·파일 본문·시크릿·전체 명령 인자는 기록하지 않는다.
- **Fail-open 격리**: 로그 파일 쓰기 실패(권한·디스크 오류)가 발생해도 원래 훅의 `sys.exit(2)` 차단 판정은 절대 변경되거나 예외로 깨지지 않는다.
- **집계 기준 제공**: `hook-blocks.jsonl`과 `nerf-receipts.jsonl`/`pipeline/`를 조합해 훅별 차단 건수·Top 차단 사유·`B_hook`을 산출할 수 있는 스키마를 README에 문서화한다.

## 완료 판정 기준 (Verify · Acceptance Criteria)
- [ ] #1 `sys.exit(2)`를 반환하는 모든 물리 차단 훅이 차단 시 `CC_HOOK_BLOCKS_LOG`(기본 `~/.claude/hooks-logs/hook-blocks.jsonl`)에 필수 필드(`timestamp`, `session_id`, `hook_name`, `event`, `tool_name`, `reason_code`, `repo`)를 JSONL 1줄로 기록한다
- [ ] #2 로그 파일 경로가 쓰기 불가하거나 오류가 나더라도 훅의 `exit 2` 종료 코드와 차단 메시지가 그대로 유지된다(fail-open 검증)
- [ ] #3 기록된 JSONL 레코드에 파일 본문·시크릿 값·전체 셸 인자 등 민감 원문이 포함되지 않음을 단위 테스트로 검증한다
- [ ] #4 모든 수정 훅의 단독 실행(내부 import 0건) · `source-header` 4절 린트 · `pytest --cov` 100% 커버리지를 유지한다

## 하지 않는 것 (Limit)
- 차단 훅의 판정 규칙 자체를 완화하거나 변경하는 일(관측 로깅 추가만 범위)
- 로그 파일에 프롬프트 원문·시크릿·소스 코드 스니펫을 저장하는 일
- 외부 수집 데몬·DB를 상주시키는 일(로컬 append-only JSONL로 경계 고정)

*(참고: 타 에이전트 담당 저장소 규약 `decision-25`에 따라 `antigravity`가 초안 1장만 작성하고 코드·설정은 손대지 않음 — 담당 `claude` 에이전트가 검토·승격 후 구현)*
<!-- SECTION:DESCRIPTION:END -->
