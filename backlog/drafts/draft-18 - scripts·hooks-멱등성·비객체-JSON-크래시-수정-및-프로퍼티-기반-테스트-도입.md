---
id: DRAFT-18
title: scripts·hooks 멱등성·비객체 JSON 크래시 수정 및 프로퍼티 기반 테스트 도입
status: Draft
assignee: []
created_date: '2026-12-11T13:39:00Z'
updated_date: '2026-12-11T13:39:00Z'
labels:
  - testing
  - idempotency
  - pbt
  - regression
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경 (Why)
2026-12-11 읽기 전용 감사(`scripts/` 111 passed 실측 + 39개 훅·스크립트 계약/멱등 검증) 결과, 분기 커버리지 100% 게이트에도 불구하고 프로퍼티 기반 테스트가 0건이며 아래 멱등성·회귀 결함이 실측 확인되었다.

1. **39개 훅 중 33개가 비객체 JSON(`[]`) 입력에서 크래시 (`hooks/*.py`, `hooks/test_hook_runtime_contract.py:191`)**: 격리 환경에서 39개 훅에 유효한 JSON `[]`를 stdin으로 전달한 결과 33개(`auto_stage.py`, `session_logger.py`, `config_guard.py`, `pre_git_safety_check.py`, `protect_secrets.py` 등)가 `AttributeError: 'list' object has no attribute 'get'`(exit 1 + Traceback)으로 죽는다. `test_hook_runtime_contract.py`가 `("empty", "malformed", "valid")` 3종만 검사해 비객체 JSON(`[]`/`null`/`123`/`"str"`)과 2회 연속 호출 멱등성을 놓쳤다.
2. **`scripts/setup_signing.py` 끝 개행 누락 시 파일 손상·비멱등 및 주석 줄 오탐 (`scripts/setup_signing.py:85-103,130-131`)**: 기존 `human-signers`/`allowed_signers` 끝에 `\n`이 없으면 `apply()`가 직전 줄에 이어 붙여 `'SHA256:existing...SHA256:newfp\n'`로 손상시키고 2회차 `plan()`도 계속 `추가`로 판정한다(비멱등 실측). 또한 `# human ssh-ed25519 ...` 주석 줄을 `_signer_entry()`가 principal `#`으로 오인해 `('다름', '#')`을 돌려준다(실측). `-h`/`--help`도 미지원(exit 2)이다.
3. **`scripts/merge_settings.py` 비정규 경로 중복 삽입 (`scripts/merge_settings.py:128-133,218-219,276`)**: `settings.json`에 `python3 ~/.claude/hooks/claude-code-agile-hooks/...`(또는 절대경로)가 있을 때 `merge_hooks()`가 `_canonical()` 없이 raw 문자열 비교해 `$HOME/...` 항목을 중복 삽입한다(실측: 1개→2개). 같은 초 내 연속 갱신 시 `.bak.<epoch>` 백업 덮어쓰기 위험도 있다.
4. **`install.sh` 알 수 없는 옵션 침묵 무시 (`install.sh:56-62`)**: `./install.sh --unknown`이나 `--profile safety --extra`를 오류 없이 무시하고 기본 `backlog` 설치를 진행한다.
5. **`scripts/work_order.py` 비원자적 쓰기(`:256`)·`hooks/session_logger.py` 경로 구분자 미검증(`:50-51`)·`design/build-diagrams.py` 테스트 0건/비멱등(`:100-126,157`)**: `build-diagrams.py`의 `finish(finish(svg))`가 `<style>`과 `<svg>` 속성을 중복 삽입함(`styles: 1 -> 2`)을 실측했고 `--help` 가드도 없다.
6. **프로퍼티 기반 테스트(PBT) 전무**: `work_order.py`(DAG 위상 정렬·순환 탐지·입력 해시 불변식), `merge_settings.py`(임의 설정 트리 멱등·타 도구 보존), `setup_signing.py`, 39개 훅 런타임 계약에 대한 PBT가 없다.

## 제안 동작 (How)
- 39개 훅 모두 `json.load(sys.stdin)` 결과가 `dict`가 아닐 때 안전하게 `exit 0`으로 처리하도록 보강하고, `hooks/test_hook_runtime_contract.py`에 비객체 JSON(`[]`, `null`, `123`, `"str"`) 및 2회 연속 호출 멱등 계약 테스트를 추가한다.
- `scripts/setup_signing.py`에서 append 전 끝 개행 보장, `_signer_entry`의 `#` 주석 줄 무시, `-h`/`--help` 지원을 추가한다.
- `scripts/merge_settings.py`에서 `merge_hooks`/`prune_hooks` 모두 `_canonical()` 기준으로 중복을 판정하고, `install.sh`가 미지원 플래그/초과 인자를 exit 2로 거부하도록 수정한다.
- `scripts/work_order.py`의 원자적 쓰기(`mkstemp` + `os.replace`) 및 `design/build-diagrams.py`의 `finish()` 멱등성·`--help`를 보강한다.
- `scripts/test_properties.py`(결정적 시드 stdlib PBT 또는 Hypothesis)를 추가해 `work_order.py` DAG/순환/해시 불변식, `merge_settings.py` 임의 트리 병합 멱등·비간섭 불변식, `setup_signing.py` 임의 줄/개행 멱등 불변식을 검증한다.

## 적용 경계 및 한계 (Limit)
- 타 에이전트 담당 저장소 규약(`decision-25`)에 따라 `antigravity`가 초안 1장만 작성하고 코드·설정은 수정하지 않음 — 담당 `claude` 에이전트가 검토·승격 후 반영한다.
- `pre_compact_backup.py`의 동일 초 덮어쓰기·`session_id` 경로 탈출은 기존 `DRAFT-5`·`DRAFT-6`이 다루므로 중복 수정하지 않고 연계만 유지하며, 기존 `fail_under = 100` 분기 커버리지 게이트를 유지한다.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 39개 훅 전체가 비객체 JSON([], null, 123, "str") stdin에서도 트레이스백 없이 exit 0으로 동작하고, test_hook_runtime_contract.py가 비객체 JSON과 2회 연속 호출 멱등성을 검증한다
- [ ] #2 scripts/setup_signing.py가 끝 개행 없는 기존 파일에 멱등·무손상으로 추가하고 # 주석 줄을 오탐하지 않으며 -h/--help를 지원하는 회귀 테스트가 통과한다
- [ ] #3 scripts/merge_settings.py가 ~//Users/flynn_macpro/절대경로 표기 차이를 _canonical()로 정규화해 중복 등록하지 않으며, install.sh가 알 수 없는 옵션을 exit 2로 거부하는 테스트가 통과한다
- [ ] #4 work_order.py(DAG 위상 정렬·순환 탐지·해시 불변식·원자적 쓰기), merge_settings.py(임의 트리 병합 멱등·타 도구 보존), setup_signing.py(임의 파일 상태 멱등) 프로퍼티 기반 테스트가 통과한다
- [ ] #5 design/build-diagrams.py의 finish() 멱등성·--help 및 단위 테스트가 추가되어 통과한다
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 기존 커버리지 게이트(pyproject.toml branch fail_under = 100)와 신규 회귀·계약·프로퍼티 테스트 전항목이 통과한다
- [ ] #2 hooks/test_dedup_drift_guard.py 및 hooks/test_hook_registration_contract.py가 모두 통과한다
<!-- DOD:END -->
