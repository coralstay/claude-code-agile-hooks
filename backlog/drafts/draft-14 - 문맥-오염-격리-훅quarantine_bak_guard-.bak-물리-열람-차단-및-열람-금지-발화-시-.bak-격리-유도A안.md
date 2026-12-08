---
id: DRAFT-14
title: '문맥 오염 격리 훅(quarantine_bak_guard): *.bak 물리 열람 차단 및 열람 금지 발화 시 .bak 격리 유도(A안)'
status: Draft
assignee: []
created_date: '2026-12-08T10:01:00Z'
updated_date: '2026-12-08T10:01:00Z'
labels:
  - hooks
  - context-isolation
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경 (2026-12-08 freeride · 문맥 오염 사고)
코딩 에이전트가 상위 폴더(`~/githubs`)를 훑다가 `.github-profile/README.md`(리셋 이전 옛 트랙 설명 및 3단계 타겟 워크로드 안내)를 읽고, 이어서 현재 작업(`freeride` 공공 고시·표준 코퍼스 수집)과 무관한 `toy-project/react-next-spring-postgresql-terraform-aws`의 `README.md` 및 `backend/src/main/resources/db/migration/V1~V16__*.sql`(`PostgreSQL 18` Flyway DDL)을 열람하면서 `"필수 고시 속성 DB들"` 질문을 `PostgreSQL 18` 스키마 작성으로 오독해 합성 DDL까지 만드는 문맥 오염이 발생했다.

기록 보존을 위해 삭제 대신 `.bak`(예: `*.md.bak`)으로 남겨 두더라도, 프롬프트 규칙만으로는 `Read`·`Grep`·`Bash`(`cat`, `rg`, `grep -r` 등)를 통한 열람과 표준출력 혼입을 막을 수 없다. 또한 유저가 *"이거는 네가 읽으면 안 돼"*라고 하거나 같은 문맥 오염이 재발했을 때 즉시 `.bak`으로 격리 전환하는 훅 장치가 필요하다.

## 채택 방식 (A안 확정)
- **물리 읽기 차단 (`PreToolUse`: `Read|Edit|Write|Grep|Glob|Bash`)**: `*.bak`(`*.md.bak` 포함) 및 격리 목록에 등록된 경로에 대한 열람·수정·검색·외부 전달을 `protect_secrets.py` 수준(`exit 2`)으로 차단한다. 단, 원본을 `.bak`으로 격리 전환하는 명령(`mv <파일> <파일>.bak` · `git mv <파일> <파일>.bak`)은 허용한다.
- **격리 지시 감지 및 `.bak` 전환 유도 (`UserPromptSubmit`)**: 유저 발화에 열람 금지·격리 표현(*"읽으면 안 돼"*, *"읽지 마"*, *".bak으로 바꿔"*)이 감지되면, 발화 내 명시 경로 또는 트랜스크립트의 직전 열람 파일 후보를 식별하여 *"해당 파일 내용을 다시 읽지 말고(모호하면 경로 확인 후) 즉시 `<파일>.bak`으로 전환하라"*는 컨텍스트 지시를 주입한다(오탐으로 엉뚱한 파일을 자동 `os.rename`해 워킹트리를 깨뜨리는 사고 방지).
- **워크플로 안내 반영**: `hooks/workflow_guide.md`(30줄 상한 유지) 및 `README.md`에 `*.bak`·제외 지정 문맥 열람 금지 규칙을 명시한다.

## 비즈니스 규칙
- B1 (AC #1, #2): `*.bak` 확장자 파일은 `Read`·`Edit`·`Write`·`Grep`·`Glob` 및 `Bash` 읽기·검색 명령에서 항상 `exit 2`로 차단한다.
- B2 (AC #3): 격리 목적의 이름 변경(`mv <src> <src>.bak`, `git mv <src> <src>.bak`)은 `src`가 비-`.bak`이고 대상이 정확히 `<src>.bak`일 때만 허용하며, `.bak`을 다시 일반 파일로 되돌리는 명령(`mv a.md.bak a.md`)은 에이전트가 임의로 수행하지 못하도록 차단한다.
- B3 (AC #4): `UserPromptSubmit`은 디스크 파일을 직접 `os.rename`하지 않고, 직전 열람 후보 경로와 즉시 `.bak` 격리 지시만 주입한다(A안).

## 하지 않는 것
- `UserPromptSubmit`에서 자연어 매칭만으로 디스크 파일을 무확인 자동 `rename`하는 동작(B안 배제)
- 유저의 일반 백업 복구 워크플로를 영구 잠그는 일(터미널에서 사람이 직접 `mv`하는 것은 훅 대상 밖)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 PreToolUse에서 Read · Edit · Write · Grep · Glob 도구가 *.bak(예: *.md.bak) 경로를 겨누면 exit 2와 격리 안내 메시지로 차단한다
- [ ] #2 PreToolUse(Bash)에서 cat · head · tail · sed · awk · rg · grep · python 등으로 *.bak 파일을 읽거나 검색하는 명령을 exit 2로 차단한다
- [ ] #3 PreToolUse(Bash)에서 비-.bak 원본을 정확히 <원본>.bak으로 격리하는 mv · git mv 명령은 허용하고 반대로 .bak을 일반 파일로 되돌리는 mv 명령은 exit 2로 차단한다
- [ ] #4 UserPromptSubmit에서 열람 금지 · 격리 발화(읽으면 안 돼 · 읽지 마 · .bak으로 바꿔 등) 감지 시 파일을 직접 rename하지 않고 발화 내 경로 또는 트랜스크립트 직전 열람 경로 후보를 추출해 즉시 .bak 전환을 지시하는 컨텍스트를 출력한다
- [ ] #5 hooks/workflow_guide.md(30줄 상한 유지)와 settings.hooks.json 및 README.md에 *.bak 열람 금지 · 격리 훅 계약을 반영한다
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 신규 훅 파일 단독 실행(내부 import 0건) 및 source-header 4절([왜] [동작] [확인] [한계]) 린트 통과
- [ ] #2 단위 테스트(AC/DoD · 비즈니스 규칙 B1~B3 표식 포함) 및 전체 훅 스위트 커버리지 100% 통과
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
### Subjective
과거 기록 보존용으로 `.bak`(`*.md.bak` 등)으로 남겨 둔 문서나 타 문맥 파일을 코딩 에이전트가 읽지 못하게 물리 훅으로 막고, 유저가 *"이거는 네가 읽으면 안 돼"*라고 하거나 문맥 오염이 발생했을 때 즉시 `.bak`으로 바꾸도록 유도하는 훅을 `claude-code-agile-hooks`에 추가한다(A안).

### Objective
- `settings.hooks.json`에는 이미 `PreToolUse`(`Read|Edit|Write|Bash`의 `protect_secrets.py`)와 `UserPromptSubmit`(`instructions_audit.py`, `dead_end_registry.py` 등) 파이프라인이 갖춰져 있다.
- 모든 훅 스크립트는 저장소 내 다른 모듈 `import 0건`(단독 실행), `[왜] [동작] [확인] [한계]` 4절 헤더(`source-header`), 테스트 커버리지 `100%`, 등록 계약 테스트(`test_hook_registration_contract.py` · `test_dedup_registry.py`)를 충족해야 한다.
- `hooks/workflow_guide.md`는 `TASK-76` 규약상 30줄 상한을 유지해야 한다.

### Assessment
프롬프트 규칙만으로는 `rg`·`grep`·`cat`을 통한 우연한 열람을 막을 수 없고, 반대로 `UserPromptSubmit`에서 자연어만으로 파일을 직접 `os.rename`하면 오탐 시 현행 `README.md`나 소스 파일을 깨뜨릴 위험이 있다. 따라서 `PreToolUse`(`Read|Edit|Write|Grep|Glob|Bash`)에서 `*.bak` 접근은 `exit 2`로 물리 차단하되 `mv <파일> <파일>.bak`만 예외 허용하고, `UserPromptSubmit`에서는 격리 발화 감지 시 트랜스크립트 직전 열람 경로 후보와 `.bak` 전환 지시를 주입하는 2단 구조(A안)가 안전성과 실효성을 모두 만족한다.

### Plan
1. `hooks/test_quarantine_bak_guard.py`에 요약 → AC/DoD(`#1`~`#5`, `#B1`~`#B3`) → 커버리지 구조로 실패 테스트를 먼저 작성한다.
2. `hooks/quarantine_bak_guard.py`를 단독 스크립트로 구현해 `PreToolUse`(`Read|Edit|Write|Grep|Glob|Bash`의 `*.bak` 차단 및 `mv <src> <src>.bak` 허용, `.bak -> 원본` 복원 차단)와 `UserPromptSubmit`(격리 발화 감지 및 직전 열람 후보 추출·지시 주입)을 처리한다.
3. `settings.hooks.json`, `install.sh`/등록 계약 테스트, `hooks/workflow_guide.md`(30줄 이내), `README.md`, 설계 문서 전파 대상을 갱신한다.
4. `pytest --cov` 커버리지 100% 및 `source-header` 린트를 통과시킨다.
<!-- SECTION:PLAN:END -->
