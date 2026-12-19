# claude-code-agile-hooks

Claude Code 세션에 애자일 백로그 절차·테스트 커버리지·보안·푸시 잠금 게이트를 훅(코드)으로 강제하는 **`coralstay-software-factory` 규율 레이어 훅 모음 저장소**입니다.

[![CI](https://github.com/coralstay/claude-code-agile-hooks/actions/workflows/ci.yml/badge.svg)](https://github.com/coralstay/claude-code-agile-hooks/actions/workflows/ci.yml)

> 이전 이름은 `claude-rails`입니다. 이름 그대로, Claude Code 작업에 애자일(스크럼·칸반) 절차와
> 품질·안전 게이트를 거는 훅 모음입니다. 옛 설정 파일 `.claude-rails.json`도 계속 읽습니다.

에이전트(Claude Code)를 사용하기 위해 개인적으로 만들어 사용하고 있는 훅 모음집입니다.
Claude Code와 함께 작업할 때, Claude가 제가 의도한 대로 행동할 수 있도록 돕기 위해
만들었습니다.

## 왜 필요했는지 말씀드립니다

CLAUDE.md에 "이렇게 해주세요"라고 적어두는 약속만으로는 매번 지켜지기가 쉽지
않습니다. 프롬프트 인젝션이나 컨텍스트 압축처럼, 의도와 다르게 흘러갈 수 있는
지점들이 있기 때문입니다. 그래서 기계적으로 검증할 수 있는 규칙은 훅(코드)으로
물리적으로 강제하도록 하였고, 결국 사람의 판단이 필요한 두 지점(백로그 승인, push
전 코드 리뷰)만은 정직하게 사람에게 맡겨두었습니다. 정해진 규칙을 벗어나는 순간
해당 액션 자체가 실행되지 않도록 만든 것이 이 저장소의 핵심이라고 말씀드릴 수
있습니다.

## 무엇을 만들었는지 말씀드립니다

Claude Code의 [hooks](https://code.claude.com/docs/ko/hooks) 이벤트마다 동작하는
34개의 스크립트를 만들었습니다.
[Backlog.md](https://github.com/MrLesk/Backlog.md)(Git 저장소 안에 마크다운 파일로
태스크·문서·의사결정을 관리하는 CLI 기반 프로젝트 관리 도구입니다) 워크플로 전용
9개와, 프로젝트 종류와 무관하게 항상 켜져 있는 범용 안전/관측 훅 25개로 이루어져
있습니다. 모든 훅은 개인 fork 안에서만 강하게 적용되며, 운영 레포로 올리는 PR은
항상 사람이 직접 열도록 하였습니다.

## 주요 특징을 소개해 드립니다

- **기계적 강제와 사람의 판단을 명확히 나누었습니다** — 검증 가능한 부분은 훅으로
  막고, 백로그 승인과 push 전 코드 리뷰 두 곳만 사람에게 맡겨두었습니다.
- **완전히 독립적으로 만들었습니다** — 훅끼리 서로 import하지 않아, 코드 중복은
  있지만 한 훅의 버그가 다른 훅에 영향을 주지 않도록 하였습니다.
- **Python으로 작성하였습니다** — 원래 여러 개는 bash 스크립트였으나, 셸보다
  가독성이 낫고 작성자가 Python 생태계에 더 익숙하다는 실용적인 이유로 Python으로
  옮겼습니다. 여러 대안을 검토하기는 하였으나, 정답이 하나만 있는 문제는 아니었다고
  생각합니다.

## 훅을 생애주기별로 정리해 드립니다

Claude Code의 훅은 [공식 문서](https://code.claude.com/docs/ko/hooks)에 정의된
특정 이벤트(생애주기 단계)에 등록되어, 그 시점에만 실행됩니다. 전체 흐름을 먼저
그림으로 보여드린 뒤, 이 저장소에 있는 34개의 훅이 각각 어느 단계에서 동작하는지
표로 정리해 드리겠습니다.

```mermaid
flowchart TB
    subgraph SESSION["세션 생애주기"]
        direction LR
        START(["SessionStart"])
        SEND(["SessionEnd"])
    end

    subgraph LOOP["대화 루프 (반복)"]
        direction TB
        PROMPT["UserPromptSubmit"]
        CLAUDE["Claude가 처리"]
        subgraph TOOL["도구 호출 1회"]
            direction TB
            PRE["PreToolUse"]
            PERM["PermissionRequest"]
            EXEC["도구 실행"]
            POST["PostToolUse"]
            FAIL["PostToolUseFailure"]
        end
        STOP(["Stop"])
    end

    subgraph ETC["그 외 이벤트"]
        direction TB
        COMPACT["PreCompact"]
        LOADED["InstructionsLoaded"]
        CONFIG["ConfigChange"]
    end

    START --> PROMPT
    PROMPT --> CLAUDE
    CLAUDE --> PRE
    PRE --> PERM
    PERM --> EXEC
    EXEC --> POST
    EXEC -.실패.-> FAIL
    POST --> CLAUDE
    CLAUDE --> STOP
    STOP --> PROMPT
    STOP -.종료.-> SEND
    PROMPT -.압축 필요 시.-> COMPACT
    COMPACT -.-> PROMPT
    LOADED -.지침 파일 로드 시.-> PROMPT
    CONFIG -.설정 변경 시.-> LOOP
```

이 저장소의 훅은 이 흐름 중 필요한 지점마다 걸려 있습니다 — 예를 들어
`require_active_task.py`는 `PreToolUse`(Edit\|Write)에, `block_stop_if_dirty.py`는
`Stop`에 걸려서 각각 해당 시점의 행동을 검증합니다. 아래 표는 34개 훅 전체가 정확히
어느 단계에 걸려 있는지 나열한 것입니다. 훅 이름을 누르시면 실제 소스 파일로
이동합니다.

| 생애주기                            | 훅                                                                 | 범위       | 하는 일                           |
| ----------------------------------- | ------------------------------------------------------------------ | ---------- | --------------------------------- |
| SessionStart                        | [`session_start.py`](hooks/session_start.py)                       | 🔒 backlog | 워크플로 안내문(모든 세션) + backlog 프로젝트면 공식 가이드/무결성 이슈 주입 |
| SessionStart                        | [`session_logger.py`](hooks/session_logger.py)                     | 범용       | 세션 시작 로그                    |
| SessionStart                        | [`dead_rules_audit.py`](hooks/dead_rules_audit.py)                 | 범용       | 규칙 준수 스코어카드 시작         |
| SessionStart                        | [`standup_autopilot.py`](hooks/standup_autopilot.py)               | 범용       | 전날 미해결 항목 재주입           |
| SessionStart                        | [`bounty_board.py`](hooks/bounty_board.py)                         | 범용       | TODO/FIXME 부채 현황 표시         |
| SessionStart                        | [`context_flags.py`](hooks/context_flags.py)                       | 범용       | post_compact 플래그 기록          |
| SessionStart                        | [`recap_archive.py`](hooks/recap_archive.py)                       | 범용       | recap(away_summary) 아카이브 적재 |
| UserPromptSubmit                    | [`instructions_audit.py`](hooks/instructions_audit.py)             | 범용       | 적대적 지시 탐지 시 프롬프트 차단 |
| UserPromptSubmit                    | [`session_logger.py`](hooks/session_logger.py)                     | 범용       | 프롬프트 로그                     |
| UserPromptSubmit                    | [`dead_end_registry.py`](hooks/dead_end_registry.py)               | 범용       | 되돌림 패턴 감지                  |
| UserPromptSubmit                    | [`pipeline_trace.py`](hooks/pipeline_trace.py)                     | 범용       | plan mode 진입 기록               |
| PreToolUse: Edit\|Write             | [`require_active_task.py`](hooks/require_active_task.py)           | 🔒 backlog | In Progress 태스크 없으면 차단 (프로젝트 밖 경로는 제외) |
| PreToolUse: Edit\|Write             | [`dead_end_registry.py`](hooks/dead_end_registry.py)               | 범용       | 죽은 접근 재시도 경고             |
| PreToolUse: Edit\|Write             | [`require_test_first.py`](hooks/require_test_first.py)             | 🔒 backlog | (opt-in `testFirst`) 다음 AC의 `<ID>#<n>`·관련 규칙 `<ID>#B<k>` 테스트 표식 없으면 소스 편집 차단 |
| PreToolUse: Edit\|Write             | [`require_test_layout.py`](hooks/require_test_layout.py)           | 🔒 backlog | 테스트 파일 구조(헤더 → AC/DoD → Coverage) 어기면 차단, 기존 파일은 안내만 |
| PreToolUse: Bash                    | [`pre_commit_check.py`](hooks/pre_commit_check.py)                 | 🔒 backlog | 브랜치/테스트 확인 후 커밋 허용   |
| PreToolUse: Bash                    | [`backlog_commit_scope.py`](hooks/backlog_commit_scope.py)         | 🔒 backlog | 드래프트 생성/승격·상태 전환·작업 순서 커밋에 다른 변경 섞이거나 새 드래프트가 2장 이상이면 차단 |
| PreToolUse: Bash(git *)             | [`dedup_drift_guard.py`](hooks/dedup_drift_guard.py)               | 범용       | 복붙 함수 drift 시 커밋 차단      |
| PreToolUse: Bash                    | [`pre_push_check.py`](hooks/pre_push_check.py)                     | 🔒 backlog | Done+summary 확인 후 push 허용    |
| PreToolUse: Bash                    | [`pre_push_coverage_check.py`](hooks/pre_push_coverage_check.py)   | 범용       | push 전 커버리지 확인 — 언어 감지 시 `coverageCommand` 필수, 실패·리포트 없음이면 차단 |
| PreToolUse: Bash                    | [`require_coverage_on_done.py`](hooks/require_coverage_on_done.py) | 🔒 backlog | `backlog task edit <ID> -s Done` 전 같은 커버리지 게이트 |
| PreToolUse: Bash                    | [`pre_git_safety_check.py`](hooks/pre_git_safety_check.py)         | 범용       | main 직접 push/파괴적 gh 차단     |
| PreToolUse: Bash                    | [`require_draft_first.py`](hooks/require_draft_first.py)           | 🔒 backlog | `backlog task create` 차단, 드래프트 경유 안내 |
| PreToolUse: Bash                    | [`require_implementation_plan.py`](hooks/require_implementation_plan.py) | 🔒 backlog | SOAP 구현 계획·AC·DoD 없으면 `draft promote` 차단, 거기에 사람 키(지문 목록 `human-signers`)로 서명한 `Plan-Approved: <ID>` 커밋(계획 승인)까지 없으면 `-s "In Progress"` 차단 |
| PreToolUse: Bash                    | [`require_stage_committed.py`](hooks/require_stage_committed.py)   | 🔒 backlog | 커밋 안 된 `backlog/` 변경이 있으면 다음 단계 명령(draft create·promote·`-s "In Progress"`·`-s Done`) 차단 |
| PreToolUse: Bash                    | [`require_work_order.py`](hooks/require_work_order.py)             | 🔒 backlog | `backlog/work-order.md`가 없거나 낡으면 다음 `draft promote`·`-s "In Progress"` 차단 |
| PreToolUse: Bash                    | [`require_test_first.py`](hooks/require_test_first.py)             | 🔒 backlog | (opt-in `testFirst`) 모든 AC·규칙·DoD 표식 없으면 `backlog task edit <ID> -s Done` 차단 |
| PreToolUse: Bash                    | [`require_design_propagation.py`](hooks/require_design_propagation.py) | 최상위 design/ | 장 대응표로 찾은 컴포넌트에 전파 커밋·`Propagation-None` 트레일러 없으면 `-s Done` 차단 |
| PreToolUse: Bash                    | [`block_dangerous_commands.py`](hooks/block_dangerous_commands.py) | 범용       | 위험 명령 차단                    |
| PreToolUse: Bash                    | [`case_insensitive_guard.py`](hooks/case_insensitive_guard.py)     | 범용       | 대소문자 경로 삭제 오발사 방지    |
| PreToolUse: Bash(gh pr create*)     | [`pr_provenance_stamp.py`](hooks/pr_provenance_stamp.py)           | 범용       | PR 본문에 provenance 삽입         |
| PreToolUse: Read\|Edit\|Write\|Bash | [`protect_secrets.py`](hooks/protect_secrets.py)                   | 범용       | 시크릿 파일 보호                  |
| PreToolUse: Bash\|Edit\|Write       | [`protect_tests.py`](hooks/protect_tests.py)                       | 범용       | 가짜 그린 방지                    |
| PreToolUse: Bash\|Edit\|Write       | [`config_guard.py`](hooks/config_guard.py)                         | 범용       | 자기 설정 변조 차단               |
| PreToolUse: 전체                    | [`instructions_audit.py`](hooks/instructions_audit.py)             | 범용       | 락 파일 있으면 전체 차단          |
| PostToolUse: 전체                   | [`session_logger.py`](hooks/session_logger.py)                     | 범용       | 도구 결과 로그                    |
| PostToolUse: 전체                   | [`nerf_receipts.py`](hooks/nerf_receipts.py)                       | 범용       | 실패율/토큰 사용량 기록           |
| PostToolUse: 전체                   | [`pipeline_trace.py`](hooks/pipeline_trace.py)                     | 범용       | 계획 승인·드래프트·커밋·수정 기록 |
| PostToolUse: Edit\|Write            | [`auto_stage.py`](hooks/auto_stage.py)                             | 범용       | 자동 git add                      |
| PostToolUse: Edit\|Write            | [`dead_rules_audit.py`](hooks/dead_rules_audit.py)                 | 범용       | 규칙 준수 집계 갱신               |
| PostToolUse: Edit\|Write            | [`bounty_board.py`](hooks/bounty_board.py)                         | 범용       | TODO/FIXME XP 지급                |
| PostToolUse: Read\|Grep\|Glob\|Bash | [`context_hogs.py`](hooks/context_hogs.py)                         | 범용       | 컨텍스트 소비 리더보드            |
| PostToolUseFailure                  | [`nerf_receipts.py`](hooks/nerf_receipts.py)                       | 범용       | 실패 로그                         |
| Stop                                | [`block_stop_if_dirty.py`](hooks/block_stop_if_dirty.py)           | 🔒 backlog | dirty면 턴 종료 차단              |
| Stop                                | [`reserved_tag_guard.py`](hooks/reserved_tag_guard.py)             | 범용       | 예약 태그 출력 시 정정 요구       |
| Stop                                | [`nerf_receipts.py`](hooks/nerf_receipts.py)                       | 범용       | Stop 로그                         |
| Stop                                | [`standup_autopilot.py`](hooks/standup_autopilot.py)               | 범용       | 스탠드업 파일 갱신                |
| Stop                                | [`context_flags.py`](hooks/context_flags.py)                       | 범용       | parallel_session 플래그 기록      |
| Stop                                | [`pipeline_trace.py`](hooks/pipeline_trace.py)                     | 범용       | 계획 없는 수정 경고(비차단)       |
| SessionEnd                          | [`session_logger.py`](hooks/session_logger.py)                     | 범용       | 세션 종료 로그                    |
| SessionEnd                          | [`dead_rules_audit.py`](hooks/dead_rules_audit.py)                 | 범용       | 규칙 준수 집계 마무리             |
| SessionEnd                          | [`standup_autopilot.py`](hooks/standup_autopilot.py)               | 범용       | 스탠드업 파일 마무리              |
| SessionEnd                          | [`recap_archive.py`](hooks/recap_archive.py)                       | 범용       | recap(away_summary) 아카이브 적재 |
| ConfigChange                        | [`config_watch.py`](hooks/config_watch.py)                         | 범용       | 아웃오브밴드 설정 변경 감지       |
| PreCompact                          | [`pre_compact_backup.py`](hooks/pre_compact_backup.py)             | 범용       | 압축 전 transcript 백업           |
| PreCompact                          | [`context_flags.py`](hooks/context_flags.py)                       | 범용       | 압축 trigger 플래그 기록          |
| PermissionRequest                   | [`permission_auto_allow.py`](hooks/permission_auto_allow.py)       | 범용       | 안전한 요청 자동 승인             |
| InstructionsLoaded                  | [`instructions_audit.py`](hooks/instructions_audit.py)             | 범용       | 로드 시점 적대적 지시 스캔        |

같은 훅이 여러 이벤트에 등록된 경우(예: `session_logger.py`, `nerf_receipts.py`,
`instructions_audit.py`)에는 행마다 반복하여 표기해 드렸습니다. 실제
`settings.hooks.json`에 등록된 내용과 1:1로 대응시켜 드리기 위함입니다.

## 설치 방법을 안내해 드립니다

### 저장소 구조

```text
claude-code-agile-hooks/
├── hooks/                  # 생애주기별 Claude Code 훅 진입점
├── scripts/                # work_order 파서 · 커버리지·품질·안전 게이트 검증 스크립트
├── settings.hooks.json     # Claude Code 훅 바인딩 매니페스트
├── profiles.tsv            # 저장소 프로필별 규칙 세트 정의
├── install.sh              # 로컬 워크스페이스 훅 설치기
├── design/ · docs/         # 설계 문서 및 docsync 사실 원장(docs/docsync/)
└── pyproject.toml          # 테스트·린터 설정
```

필요한 도구입니다. 없으면 `./install.sh --doctor`가 무엇이 빠졌는지와 설치 명령을 알려 드립니다.

| 도구 | 왜 필요한가 | 없으면 |
| --- | --- | --- |
| python3 3.9 이상 | 모든 훅이 python 표준 라이브러리로 돕니다 | 설치가 멈춥니다(FAIL) |
| git | 커밋 · 브랜치 · 서명 판정 | FAIL |
| backlog CLI(`npm i -g backlog.md`) | 카드 워크플로 훅이 카드를 읽습니다 | 안전 훅만 돕니다(WARN) |
| uv(`uvx`) | 프로젝트 `testCommand` 예시가 `uvx pytest`를 씁니다 | WARN |

저장소를 받은 자리에서 설치합니다(경로는 클론한 위치에 맞추세요).

```bash
git clone https://github.com/coralstay/claude-code-agile-hooks.git
cd claude-code-agile-hooks && ./install.sh
./install.sh --doctor   # 설치 확인: 도구 · 설치본 · settings.json 등록 · 사람 서명 설정 · 프로젝트 설정
```

어떤 훅을 걸지는 **설치 프로필**로 고릅니다. 프로필은 누적이고, 훅마다 어느 프로필인지는
[`profiles.tsv`](profiles.tsv)가 정합니다.

| 프로필 | 거는 훅 | 이런 분께 |
| --- | --- | --- |
| `safety` | 위험 명령 · 비밀값 · 자기 설정 보호, git 안전, 가짜 그린 방지, 지시문 감사 등 범용 안전 훅 | 카드 워크플로 없이 안전 장치만 원할 때 |
| `backlog`(기본) | `safety` + Backlog.md 카드 워크플로 게이트와 세션 시작 안내문 | 이 저장소의 워크플로를 그대로 쓸 때 |
| `personal` | `backlog` + 관측 · 기록 · 편의 훅(standup, bounty board, 세션 로그, 자동 stage 등)과 작성자 환경 전용 훅 | 작성자처럼 기록까지 남기고 싶을 때 |

```bash
./install.sh --profile safety     # 다른 프로필로 다시 실행하면 이 저장소 훅 중 프로필 밖 등록은 빠집니다
```

다른 프로필로 다시 설치하면 이 저장소가 건 항목 중 프로필 밖 것만 `settings.json`에서 빼고, 다른 도구의 훅은
그대로 둡니다. 고른 프로필은 설치 디렉터리의 `profile` 파일에 남고, `--doctor`가 그 프로필 기준으로 빠진 훅과
프로필 밖 훅을 점검합니다.

`--doctor`는 읽기만 합니다. 항목마다 `OK` · `WARN` · `FAIL`과 고치는 명령(`→`)을 보이고, `FAIL`이 하나라도
있으면 종료 코드 1입니다([`scripts/doctor.py`](scripts/doctor.py)). 사람 서명 설정(`human-signers` ·
`allowed_signers`)이 비어 있으면 `WARN`이 나오니 아래 계획 승인 절을 따라 채워 주세요.

`~/.claude/settings.json`에는 [`scripts/merge_settings.py`](scripts/merge_settings.py)로
**추가 전용 병합**을 합니다. 다른 도구의 훅은 그대로 두고, 빠진 claude-code-agile-hooks 항목만
(이벤트, matcher) 그룹에 추가하므로 다시 실행해도 중복되지 않습니다. 쓰기 전에
`settings.json.bak.<timestamp>`로 백업하고, 추가/갱신된 항목을 목록으로 보여 드립니다.

옛 이름(`claude-rails`)으로 설치하셨다면 `~/.claude/hooks/claude-rails/`를 가리키던 훅 항목은 같은
자리에서 새 경로(`~/.claude/hooks/claude-code-agile-hooks/`)로 바뀌므로 훅이 두 번 돌지 않습니다. 옛 설치
디렉토리와 `~/.claude/CLAUDE.md`의 옛 `CLAUDE-RAILS` 마커 블록은 설치 스크립트가 안내만 하고
건드리지 않으니, 새 설치본이 동작하는 것을 확인하신 뒤 직접 지워 주세요.

설치가 끝났으면 [튜토리얼](docs/tutorial.md)로 버려도 되는 연습 저장소에서 카드 한 장을 착수부터 push까지 진행해
보세요. 훅이 일부러 세 번 막도록 해 두었고, 막힘 메시지를 읽고 푸는 법을 적어 두었습니다.

### 워크플로 안내문은 훅과 함께 설치됩니다

Claude에게 주는 짧은 워크플로 안내문은 [`hooks/workflow_guide.md`](hooks/workflow_guide.md)입니다.
`install.sh`가 훅과 같은 디렉터리(`~/.claude/hooks/claude-code-agile-hooks/`)에 복사하고,
[`session_start.py`](hooks/session_start.py)가 세션을 시작할 때마다 이 파일을 SessionStart의
`additionalContext`로 넣습니다. 세션을 어디서 열었든(backlog 프로젝트가 아니어도) 항상 넣고, backlog
프로젝트 안이면 그 뒤에 `backlog instructions overview` 출력을 이어 붙이며 `backlog doctor` 결과는
systemMessage로 보여 드립니다. 안내문 파일이 없거나 읽을 수 없으면 조용히 건너뛰고, 세션 시작을 막지
않습니다. 맨 위의 소스 헤더(frontmatter)는 떼고 본문만 넣습니다.

예전에는 안내문을 `~/.claude/CLAUDE.md`의 마커 블록에 처음 한 번만 붙였습니다.
훅은 설치할 때마다 바뀌는데 블록은 그대로라 둘이 어긋났습니다. 이제 `install.sh`는
`~/.claude/CLAUDE.md`를 쓰지도 지우지도 않습니다. 예전 설치가 남긴
`<!-- CLAUDE-CODE-AGILE-HOOKS:BEGIN -->` ~ `END` 블록이 있으면 지워도 된다고 안내만 하니, 직접 지워 주세요.

안내문은 짧게 두고(줄 수 상한을 테스트로 지킵니다), 상세 규칙은 이 README와 훅의 차단 메시지가
맡습니다. 안내문의 규칙은 모두 이 README에 있어야 하고(README가 SSOT), 테스트가 확인합니다. 안내문이
요약하는 워크플로는 다음과 같습니다.

- **훅이 막으면** 메시지대로 따르고 우회하지 않습니다.
- **브리핑**: 새 요청을 받으면 `backlog overview` · `backlog search`(필요하면 `backlog board view`)로
  현황부터 봅니다.
- **계획 → draft → 승격**: plan mode로 계획을 먼저 보여 드리고, 승인되면 `backlog draft create`로
  draft에 SOAP 계획 · AC · DoD를 담습니다(`backlog task create`로 바로 만들면 막힙니다). 유저가 draft를
  승인하면 `backlog draft promote <ID>`로 승격하고, 바로 관련 결정은 `--add-ref`
  (예: `backlog task edit <ID> --add-ref decision-N`), 관련 문서 · 외부 링크는 `--doc`으로 카드에 잇습니다. 그래야 나중에
  `backlog task view <ID> --plain` 한 번으로 필요한 컨텍스트가 모두 올라옵니다.
- **계획 승인**: `Plan-Approved: <ID>` 커밋은 사람이 자기 키로 서명해 만듭니다(아래 계획 승인 절).
  Claude는 만들지 않고 유저에게 리뷰와 계획 승인을 요청합니다. 승인 전에는 실행하지 않습니다.
- **실행**: `backlog task view <ID> --plain`으로 카드를 먼저 읽고(읽지 않으면 `require_active_task.py`가
  Edit/Write를 막습니다) → `-s "In Progress"` → `task/<ID>` 브랜치 → AC마다 테스트(`<ID>#<n>` ·
  `<ID>#B<k>` 표식) → 구현 → 커밋을 반복합니다. 단계마다 커밋하고(아래 단계별 커밋 절),
  커밋하지 않은 채 턴을 끝내지 않습니다(`block_stop_if_dirty.py`가 막습니다). `testCommand`가 있으면 테스트가 실패할 때
  커밋이 막힙니다. AC 밖의 일이 보이면 조용히 범위를 넓히지 말고 유저에게 먼저 묻습니다(훅으로 강제하지
  못하는 판단입니다).
- **대상 저장소**: 훅은 세션 위치가 아니라 명령 · 파일이 겨누는 저장소로 판정합니다. 다른 저장소는
  리터럴 경로로 다룹니다(`cd <dir> && …`, `git -C <dir>`). 변수로 쓴 경로(`cd "$X"`)처럼 대상을 정적으로
  알 수 없으면 막힙니다(아래 대상 저장소 절).
- **저장소별 담당**: 저장소마다 담당 에이전트(Claude · Antigravity · 다른 Claude 세션)가 있습니다. 담당은
  `dev-toolchain workspace owner <경로>`로 확인합니다. `claude`가 아니면 그 저장소에 draft 만 만들고(`backlog draft create`)
  코드는 읽기만 하며, draft 는 담당 에이전트가 이어받습니다. `unknown`이면 유저에게 묻습니다. 담당 표의 원본은 dev-toolchain
  `workspace/repos.tsv`의 담당 열이고(decision-25, 2026-12-08 유저 확정 절), 안내문에는 표를 옮겨 적지 않고 조회 명령만
  둡니다. 훅으로 강제하지 않는 안내입니다.
- **완료**: 테스트 통과 로그 같은 객관적 증거를 확인한 뒤 `--check-ac` · `--check-dod`로 체크하고
  `--final-summary`를 쓴 다음 `-s Done`으로 옮기고, 그 태스크 파일만 담아 커밋합니다. push는 Done 뒤에만
  합니다(Done + final summary가 없으면 `pre_push_check.py`가 막습니다). PR 병합은 사람이 합니다.
- **명령 제안 형식**: 유저에게 제안하는 명령은 펜스 코드블록으로만 쓰고 하네스 예약 태그(`<bash-input>`
  등)는 출력하지 않습니다. 예약 태그는 유저가 `!`로 직접 실행한 명령이나 하네스 주입 메시지를 표시하는
  형식이라, 어시스턴트가 만들면 "유저가 실행했다"는 기록을 위조하게 됩니다. 펜스 · 인라인 코드 밖에서 쓰면
  `reserved_tag_guard.py`가 턴 종료를 막고 정정을 요구합니다.

테스트와 커버리지는 저장소 루트에서 확인합니다. 설정은 [`pyproject.toml`](pyproject.toml)에
있고, `hooks/`·`scripts/` 전체의 줄·분기 커버리지가 100% 미만이면 실패합니다.

```bash
uvx --with pytest-cov pytest -q --cov                                  # 순차 실행
uvx --with pytest-cov --with pytest-xdist pytest -q -n auto --cov      # 병렬 실행 (더 빠름)
```

테스트에는 단위 테스트 외에 계약 테스트 두 개가 있습니다.
[`hooks/test_hook_registration_contract.py`](hooks/test_hook_registration_contract.py)는
`if` 필터가 훅이 검사할 명령을 가리지 않는지 확인하고,
[`hooks/test_hook_runtime_contract.py`](hooks/test_hook_runtime_contract.py)는
`settings.hooks.json`에 등록된 모든 훅을 Claude Code처럼 실제 subprocess로 실행해 빈
입력·깨진 JSON·정상 입력에서 크래시 없이 정해진 종료 코드를 내는지 확인합니다. 이때 `HOME`을
임시 디렉토리로 바꿔 실행하므로 실제 `~/.claude`는 건드리지 않습니다.

**CI**: [`.github/workflows/ci.yml`](.github/workflows/ci.yml)이 `main` push와 모든 PR에서
ubuntu·macOS × Python 3.11·3.12로 위의 병렬 명령을 돌립니다. 커버리지가 100% 미만이면
실패합니다.

**로컬 게이트**: 이 저장소에도 [`.claude-code-agile-hooks.json`](.claude-code-agile-hooks.json)이 있어서, 설치된
훅이 이 저장소에서 커밋할 때마다 `testCommand`(병렬 테스트, 커버리지 없이)를, push할
때마다 `coverageCommand`(CI와 같은 병렬 명령에 `--cov-report=term-missing --cov-report=xml`을
더한 것)를 돌립니다. 실패하면 커밋·push가 막힙니다. 이 저장소도 `pyproject.toml`로 Python이
감지되므로 push · `-s Done` 때 이번 실행이 만든 `coverage.xml`이 있어야 하고(아래 커버리지 100%
절), `coverage.xml`·`htmlcov/`는 git에서 제외됩니다. push
때의 실행 기록은 `.claude-code-agile-hooks/coverage-log.jsonl`에 남고, 이 디렉토리는 git에서
제외됩니다. 아직 옛 이름 `.claude-rails.json`만 쓰는 프로젝트에서는 그 설정을 그대로 읽고
기록도 예전처럼 `.claude-rails/`에 남깁니다.

**테스트 먼저(opt-in)**: 프로젝트 설정에
`"testFirst": {"sourceGlobs": ["src/main/java/**"], "testGlobs": ["src/test/java/**"]}`를 넣으면
`require_test_first.py`가 AC 하나씩 TDD를 강제합니다. `task/<ID>` 브랜치에서 그 태스크가 In
Progress일 때, 소스 파일을 고치기 전에 체크 안 된 첫 AC n의 표식 `<ID>#<n>`과 그 AC에 묶인
비즈니스 규칙 표식 `<ID>#B<k>`가 테스트 파일 어딘가에 있어야 하고, `backlog task edit <ID> -s
Done` 전에는 모든 AC·규칙 표식과 Definition of Done 항목마다 `<ID>#D<n>` 표식이 있어야 합니다.
비즈니스 규칙은 카드 설명의 `## 비즈니스 규칙` 절에 `- B<k> (AC #<n>) <규칙>` 형식으로 적습니다.
표식 문자열만 보므로 테스트가 실제로 먼저 실패했는지는 확인하지 않고, Bash로 쓴 소스 파일도
보지 못합니다.

**테스트 파일 구조**: backlog.md 프로젝트에서는 `require_test_layout.py`가 JS · TS · Java ·
Python · C++ 테스트 파일의 순서를 고정합니다.

1. 맨 위 첫 주석 블록: 태스크마다 한 줄 `<ID>: <한 줄 요약>`.
2. `== AC/DoD ==` 섹션 표식 아래: 카드의 AC/DoD로 쓴 테스트. AC `<ID>#<n>` · 규칙 `<ID>#B<k>` ·
   DoD `<ID>#D<n>` 표식은 이 섹션 안에만 둡니다.
3. `== Coverage ==` 섹션 표식 아래: 커버리지 100%를 채우기 위한 테스트.

주석 기호는 Python `#`, JS/TS/Java/C++ `//`이고, 헤더는 맨 앞 `/* ... */` 블록 하나로 써도 됩니다.
섹션 표식은 그 문자열만 있는 한 줄 주석입니다. 대상은 `testFirst.testGlobs`가 있으면 그 파일(이
5개 언어 확장자만), 없으면 이름 기본값입니다 — Python `test_*.py` · `*_test.py`, JS/TS
`*.test.*` · `*.spec.*`(js · jsx · ts · tsx · mjs · cjs), Java `*Test.java` · `*Tests.java`, C++
`*_test.cc` · `*_test.cpp` · `*_test.cxx` · `test_*.cpp`. 새로 만드는 테스트 파일과 이미 헤더나
섹션 표식이 있는 파일만 검사하고(Edit는 바꾼 뒤 내용으로 판단), 둘 다 없는 기존 파일은 통과시키며
규약 안내만 보여 줍니다. 언어별 예시는 다음과 같습니다.

```python
# TASK-12: 토큰 예산 라우터
import pytest

# == AC/DoD ==
def test_picks_cheapest_model():  # TASK-12#1
    ...

def test_rejects_negative_budget():  # TASK-12#B1
    ...

# == Coverage ==
def test_empty_config_uses_default():
    ...
```

```ts
// TASK-12: 토큰 예산 라우터
import { route } from "./router";

// == AC/DoD ==
test("TASK-12#1 picks the cheapest model", () => {});
test("TASK-12#D1 logs the chosen policy", () => {});

// == Coverage ==
test("empty config uses the default", () => {});
```

```java
/*
 * TASK-12: 토큰 예산 라우터
 * TASK-15: 라우터 로그
 */
package router;

class RouterTest {
    // == AC/DoD ==
    @Test @DisplayName("TASK-12#1 고른다") void picks() {}
    @Test @DisplayName("TASK-15#B2 기록한다") void logs() {}

    // == Coverage ==
    @Test void emptyConfig() {}
}
```

```cpp
// TASK-12: 토큰 예산 라우터
#include <gtest/gtest.h>

// == AC/DoD ==
TEST(Router, PicksCheapest) {}  // TASK-12#1

// == Coverage ==
TEST(Router, EmptyConfig) {}
```

**구현 계획과 계획 승인(계획 → 리뷰 → 계획 승인)**: `require_implementation_plan.py`는 `backlog draft promote <ID>`와
`backlog task edit <ID> -s "In Progress"`를 카드 파일을 읽어 검사합니다. 카드에는 AC와 DoD가
하나 이상 있어야 하고, Implementation Plan(`--plan`)은 아래 SOAP 예약 제목 네 개를 이 순서로 한
번씩, 철자 그대로 쓰고 각 절에 본문을 채워야 합니다(대소문자·띄어쓰기·제목 수준 변형은 인정하지
않습니다). 제목이 없거나, 순서가 다르거나, 두 번 나오거나, 본문이 비어 있으면 무엇이 빠졌는지
안내하며 막습니다.

```markdown
### Subjective
요청 · 배경: 유저가 무엇을 왜 원하는가

### Objective
확인한 사실: 코드 · 측정값 · 현재 동작

### Assessment
판단: 문제가 무엇이고 어떤 접근을 고르는가

### Plan
구현 순서
```

In Progress로 옮길 때는 여기에 더해 승인 게이트를 통과해야 합니다 — 계획 → 리뷰 → 계획 승인.
계획 승인은 사람이 계획을 리뷰한 뒤 자기 키로 직접 서명해 남기는 빈 커밋입니다.

```bash
git commit --allow-empty -S -m "Plan-Approved: <ID>"   # 예: git commit --allow-empty -S -m "Plan-Approved: TASK-58"
```

훅은 HEAD에서 닿는 커밋 중 제목이 정확히 `Plan-Approved: <ID>`인 커밋을 찾고, 그중 하나라도
`git log --format=%G?`가 `G`(유효한 서명)이고 서명 키 지문(`%GK`)이 사람 키 지문 목록에 있어야
통과시킵니다. 서명자 principal(`%GS`)과 프로젝트 설정의 `humanSigners`는 판정에 쓰지 않습니다
(설정에 남아 있으면 '더 이상 쓰지 않음'만 안내합니다). 서명은 저장소 · 전역 git 설정과 환경 변수
설정(`GIT_CONFIG_COUNT` · `GIT_CONFIG_PARAMETERS`)과 무관하게
`-c gpg.ssh.allowedSignersFile=$HOME/.ssh/allowed_signers`로 검증하고, 검증 프로그램도
`-c gpg.ssh.program=ssh-keygen -c gpg.program=gpg -c gpg.x509.program=gpgsm`으로 고정합니다(훅
프로세스의 PATH에서 찾음). 가짜 검증 프로그램이 '사람 지문으로 유효한 서명'을 지어내도 통과하지
않고, gpg · gpgsm이 없으면 그 형식의 서명은 유효하지 않은 것으로 거부됩니다. 승인 커밋이 없을 때,
서명이 유효하지 않을 때(`%G?` ≠ `G`), 지문 목록에 없는 키가 서명했을 때(그 `%GK`를 보여 줌)를 구분해
안내합니다. 훅은 계획 승인 커밋을 만들지 않고, Claude도 만들지 않습니다 — 유저에게 리뷰와 계획 승인을
요청합니다.

**처음 설정**: 아래 네 가지(사람 키 지문 목록 · allowed_signers · git ssh 서명 설정 · AI 키 분리)는
`scripts/setup_signing.py`가 한 번에 보여 주고 채웁니다. 키 없이 실행하면 `~/.ssh`와 ssh-agent의 키를
지문과 함께 보여 주고, 키를 고르면 무엇을 쓸지 미리 보여 주며, `--apply`일 때만 없는 것을 더합니다. 이미 다른
git 설정 값은 '다름'으로 보여 주기만 하고 덮지 않습니다. 사람 키와 AI 키가 같으면 멈춥니다.

```bash
python3 scripts/setup_signing.py                                        # 키 목록과 지문
python3 scripts/setup_signing.py --human ~/.ssh/<사람 키>.pub --ai ~/.ssh/<AI 키>.pub   # 미리보기
python3 scripts/setup_signing.py --human ~/.ssh/<사람 키>.pub --ai ~/.ssh/<AI 키>.pub --apply
```

키를 만들거나, ssh-agent에서 사람 키를 내리거나, `~/.claude/settings.json`의 AI 키 `env` 줄을 쓰는 일은 하지
않습니다(넣을 줄만 출력합니다). 아래는 이 도우미가 하는 일을 손으로 하는 방법입니다.

**사람 키 지문 목록** `~/.claude/hooks/claude-code-agile-hooks/human-signers`: 설치된 훅 파일과 같은
디렉터리에서만 읽고(환경 변수 · 프로젝트 설정으로 경로를 바꿀 수 없음), `config_guard.py`가 이
디렉터리 쓰기를 막으므로 사람이 직접 만듭니다. `install.sh`는 이 파일을 만들지 않습니다. 이 파일이
없거나 비었거나 형식이 틀리면 **모든 프로젝트에서** `-s "In Progress"`가 막힙니다(fail-closed).

```bash
ssh-keygen -lf ~/.ssh/<사람 키>.pub          # 256 SHA256:AbC…xyz human (ED25519) — 두 번째 칸이 지문
echo 'SHA256:AbC…xyz' >> ~/.claude/hooks/claude-code-agile-hooks/human-signers
```

한 줄에 `SHA256:<base64>` 지문 하나, 빈 줄과 `#` 주석 줄은 허용합니다. 사람 키가 여럿이면 줄을
더합니다.

사람과 Claude를 서명으로 구분하려면 키를 둘로 나눕니다(사람이 직접 설정합니다).

- **AI 키**: Claude Code 세션 전용 키를 따로 만들고, `~/.claude/settings.json`의 `env`로 그
  세션에서만 서명 키를 바꿉니다:
  `"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "user.signingkey", "GIT_CONFIG_VALUE_0": "<AI 키 .pub 파일의 절대 경로>"`.
- **사람 키**: 기존 키는 ssh-agent에서 내려(`ssh-add -d`) 서명할 때마다 암호를 입력해야 하게
  둡니다. 그래야 Claude 세션이 사람 키로 조용히 서명할 수 없습니다.
- **allowed_signers**: `~/.ssh/allowed_signers`에 두 키를 올리고(`human <사람 공개키>`,
  `ai-claude-code <AI 공개키>`), `git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers`로
  연결합니다. 훅은 이 파일로만 서명을 검증합니다 — 사람 키가 여기 없으면 `%G?`가 `U`라 통과하지
  못합니다.
- **human-signers**: 위의 사람 키 지문 목록에 사람 키 지문만 적습니다. AI 키 지문은 적지 않습니다.

`~/.ssh/allowed_signers`, 프로젝트 설정, `.git/config`는 에이전트가 고칠 수 있는 파일이지만, 판정은
서명 키 지문으로 하므로 AI 키를 `human` principal로 올리거나, `humanSigners`에 AI principal을
넣거나, 저장소 로컬 `gpg.ssh.allowedSignersFile`을 가짜 파일로 바꾸거나, `gpg.ssh.program` ·
`gpg.program` · `gpg.x509.program`을 가짜 프로그램으로 바꿔도 통과하지 않습니다.

backlog MCP 서버나 웹 UI로 만든 카드는 `draft promote`를 거치지 않으므로 In Progress
검사가 두 번째 방어선입니다. 다만 MCP·웹 UI로 상태를 바꾸는 것 자체와 `bash -c`·`eval` 같은
우회는 보지 못합니다.

**단계별 커밋**: backlog.md 프로젝트에서는 카드 생애주기의 단계마다 커밋합니다 — draft 1장 작성 →
커밋 → 승격 → 커밋 → `-s "In Progress"` → 커밋 → 작업(AC마다 커밋) → `-s Done` → 커밋. 두 훅이
나눠 강제합니다.

- `backlog_commit_scope.py`(커밋 쪽): 새 드래프트 파일(`backlog/drafts/`)이 2장 이상 든 커밋을
  막습니다. 또 스테이징된 `backlog/tasks/` 파일의 frontmatter `status:`가 HEAD와 달라져 `In
  Progress`나 `Done`이 되면 상태 전환 커밋으로 보고, 그 태스크 파일 하나 말고 다른 변경이 섞이면
  막습니다(HEAD에 없던 파일은 이전 상태가 없는 것으로 봅니다).
  예외(TASK-77): 대상 저장소에 `MERGE_HEAD`가 있으면 — 충돌 병합을 풀고 마무리하는 커밋이면 — 이 검사들을
  건너뜁니다. 병합되는 커밋들은 원래 브랜치에서 이미 한 커밋씩 이 규칙을 통과했고, 충돌 없는 병합은 git이 직접
  커밋해 훅이 보지 않으므로 충돌 여부에 따라 막히던 것을 없앤 것입니다. `MERGE_HEAD` 확인이 실패하면 병합으로
  보지 않고 그대로 검사합니다.
- `require_stage_committed.py`(명령 쪽): 명령 위치의 `backlog draft create`·`backlog draft
  promote`·`backlog task edit <ID> -s "In Progress"`/`-s Done` 앞에서 `git status --porcelain --
  backlog/`에 커밋 안 된 변경이 있으면 먼저 커밋하라고 막습니다. `backlog/` 밖의 작업 파일은 보지
  않습니다. 명령 자신이 만드는 변경은 검사 뒤에 생기므로 `backlog task edit <ID> --check-ac 1
  --final-summary "..." -s Done`처럼 한 명령으로 끝내면 통과합니다. 반대로 `--add-ref`·`--doc`·
  `--check-ac` 등을 따로 실행해 두고 커밋하지 않은 채 `-s "In Progress"`/`-s Done`을 하면
  막힙니다 — 그 편집을 먼저 커밋하세요.

**작업 순서(백로깅 절차)**: 승격할 때마다 **승격 → `--dep` 정리 → 작업 순서 생성 → 커밋** 순서로
진행합니다. `backlog draft promote <ID>`와 그 승격 커밋 뒤에 `backlog task edit <ID> --dep <ID>`로
의존을 정리하고, 프로젝트 루트에서 `python3 ~/.claude/hooks/claude-code-agile-hooks/work_order.py`
(이 저장소에서는 [`scripts/work_order.py`](scripts/work_order.py), `install.sh`가 훅 옆에 복사합니다)를
실행해 `backlog/work-order.md`를 만든 다음, 그 파일과 의존을 고친 태스크 파일만 별도 커밋으로
남깁니다. 스크립트는 태스크 파일 frontmatter의 `dependencies`를 읽어 미완료(Done이 아닌) 태스크를
단계별 표로 씁니다 — 같은 단계는 병렬, 단계 사이는 순차입니다. Done 태스크나 `backlog/tasks/`에 없는
태스크에 대한 의존은 충족된 것으로 보고(없는 ID는 파일에 따로 적습니다), 순환 의존이 있으면 순환을
보여 주고 파일을 쓰지 않습니다. 파일 첫 줄에는 미완료 태스크 ID 집합과 의존으로 만든 해시가 있어서,
`require_work_order.py`가 다음 `backlog draft promote`나 `backlog task edit <ID> -s "In Progress"`
전에 이 해시가 현재 태스크와 맞지 않으면(파일이 없을 때 포함) 막고 위 명령을 안내합니다. 승격 자체는
승격 전 상태로 판정하므로 교착이 없고, 미완료 태스크가 하나도 없는 새 프로젝트는 파일 없이도
통과합니다. 작업 순서 커밋에 다른 변경이 섞이면 `backlog_commit_scope.py`가 막습니다.

### 게이트는 명령 · 파일이 겨누는 저장소로 판정합니다

예전에는 게이트 훅이 세션 cwd(Claude Code를 연 디렉터리)로 판정해서, backlog 프로젝트가 아닌
세션에서 `cd <프로젝트> && backlog task edit … -s "In Progress"`를 하면 승인 검사 없이
통과했고, 반대로 프로젝트 세션에서 `cd <다른 저장소> && git push origin --delete <브랜치>`가 세션
저장소의 task 브랜치 때문에 막혔습니다. 이제(TASK-75) 이렇게 판정합니다.

- **저장소 루트는 git top-level입니다**: 판정 디렉터리에서 위로 올라가 `.git`(디렉터리, 또는 링크된
  워크트리 · 서브모듈의 `.git` 파일)이 있는 곳이 저장소이고, 거기에 `backlog/config.yml`이 있으면
  backlog 프로젝트입니다. 하위 디렉터리나 링크된 워크트리에서 연 세션도 게이트가 걸립니다.
- **Bash 게이트**(`pre_commit_check` · `pre_push_check` · `backlog_commit_scope` ·
  `require_draft_first` · `require_implementation_plan` · `require_work_order` ·
  `require_stage_committed` · `require_test_first` · `require_coverage_on_done`): 같은 줄의 앞선
  `cd <dir>`/`pushd <dir>`(`&&` · `;` · 줄바꿈으로 이어진 것, 상대 경로는 앞선 cd 기준), git의
  `-C <dir>`, backlog 명령의 `BACKLOG_CWD=<dir>`(명령 앞 · `env` 뒤 · 앞서 `export`)로 대상 디렉터리를
  정하고, 그 저장소의 브랜치 · 카드 · 설정(`testCommand` · `coverageCommand` · `testFirst`)으로
  판정합니다. `( … )` · `$( … )` 안, 파이프라인, `&` 백그라운드의 cd는 bash처럼 뒤로 이어지지 않습니다.
- **대상이 backlog 프로젝트가 아니면** 세션 cwd가 프로젝트여도 그 명령에는 게이트를 걸지 않습니다.
- **대상을 정적으로 알 수 없으면 막습니다**(fail-closed): `cd "$X"` · `cd $(…)` · 백틱 · glob ·
  `cd -` · `popd` · 없는 디렉터리 · `||` 뒤나 `then` 안의 cd처럼 실행 여부가 갈리는 cd(단 `cd x || exit`는
  인정) · `git -C "$D"` · `--git-dir` · `--work-tree` · `GIT_DIR=` · `BACKLOG_CWD=$Y` · export 없는
  `BACKLOG_CWD=…;` 대입 · CDPATH가 설정된 상태의 상대 cd. 막을 때 이유와 함께 리터럴 경로로 쓰거나
  그 저장소에서 따로 실행하라고 안내합니다.
- **Edit/Write 게이트**(`require_active_task` · `require_test_first` · `require_test_layout`)는 편집하는
  파일(상대 경로는 세션 cwd 기준, 심볼릭 링크는 푼 뒤)이 속한 저장소로 판정합니다.
- 판정 함수 `project_root` · `command_target_dir` · `target_roots` · `edit_target_root`는 훅마다 같은
  사본이고 `dedup_drift_guard.REGISTRY`가 어긋남을 막습니다.

**남은 한계(Known gaps)**: 명령 문자열만 보므로(decision-1) `bash -c "cd X && …"` · `eval` · 스크립트 ·
alias · 함수 안에서 옮긴 디렉터리는 보지 못합니다. `$( … )`를 따옴표 없이 인자로 쓴 줄(`git -C $(pwd)
commit`)은 셸 구간이 갈라져 커밋 자체를 보지 못하는 기존 한계가 그대로입니다(따옴표로 감싼 `"$(…)"`는
막힙니다). 세션 환경에 미리 export된 `BACKLOG_CWD` · `GIT_DIR`는 보지 않습니다. 세션 cwd로 판정하는 훅도
남아 있습니다 — `pre_push_coverage_check.py`(push 전 커버리지), `require_design_propagation.py`(최상위
design/ 전파), `pre_git_safety_check.py`, `dedup_drift_guard.py`, Stop 훅 `block_stop_if_dirty.py`와
`session_start.py`(이 둘은 하위 디렉터리 · 워크트리 인식만 바뀌었습니다).

### 커버리지 100%(line + branch)를 강제합니다

`pre_push_coverage_check.py`(push 전)와 `require_coverage_on_done.py`(`backlog task edit <ID> -s
Done` 전, backlog.md 프로젝트)가 같은 게이트를 돌립니다.

1. **언어 감지**: 프로젝트 루트(하위 디렉토리는 보지 않음)의 매니페스트로 감지합니다 —
   `package.json` → JavaScript, `tsconfig.json` → TypeScript, `pom.xml` · `build.gradle` ·
   `build.gradle.kts` → Java, `pyproject.toml` · `setup.cfg` · `pytest.ini` → Python,
   `CMakeLists.txt` → C++.
2. **coverageCommand 필수**: 언어가 하나라도 감지됐는데 프로젝트 설정에 `coverageCommand`가 없으면
   push와 `-s Done`을 막습니다. 감지된 언어가 없으면 예전처럼 opt-in입니다(설정이 없으면 아무 말도
   하지 않고, 있으면 종료 코드만 봅니다).
3. **실행과 판정**: `coverageCommand`를 돌려 0이 아닌 종료 코드면 막습니다. 100%(line + branch)
   임계값은 각 도구 설정에 두고, 훅은 종료 코드로만 판정합니다(숫자를 지어내지 않습니다).
4. **리포트 확인**: 명령이 성공해도, 감지된 언어마다 아래 위치에 **이번 실행이 쓴**(mtime이 실행
   시작 이후, 시작 시각은 초 단위로 내림) 파일이 하나라도 있어야 통과합니다. 디렉토리면 그 아래
   어떤 파일이든 셉니다. 실행 전부터 있던 리포트는 세지 않습니다.

| 언어 | 리포트 위치(기본) | 100% 설정 예 | 근거 |
| --- | --- | --- | --- |
| Python (pytest-cov / coverage.py) | `htmlcov/` 또는 `coverage.xml` | `--cov --cov-branch --cov-fail-under=100 --cov-report=term-missing --cov-report=xml`, 또는 `[tool.coverage.run] branch = true` + `[tool.coverage.report] fail_under = 100` | [coverage.py 설정](https://coverage.readthedocs.io/en/latest/config.html) (`[html] directory` 기본 `htmlcov`, `[xml] output` 기본 `coverage.xml`, `branch` · `fail_under`), [pytest-cov 설정](https://pytest-cov.readthedocs.io/en/latest/config.html) |
| JavaScript · TypeScript (Jest) | `coverage/` | `collectCoverage: true`(또는 `jest --coverage`) + `coverageThreshold: { global: { lines: 100, branches: 100 } }` | [Jest 설정](https://jestjs.io/docs/configuration) (`coverageThreshold`; `coverageDirectory`는 표에 기본값 `undefined`로 적혀 있지만 [jest-config `normalize.ts`](https://github.com/jestjs/jest/blob/main/packages/jest-config/src/normalize.ts)가 `<rootDir>/coverage`로 채움) |
| JavaScript · TypeScript (Vitest) | `coverage/` | `coverage: { enabled: true, thresholds: { lines: 100, branches: 100 } }`(또는 `vitest run --coverage`); `thresholds: { 100: true }`는 functions · statements까지 100% | [Vitest coverage 설정](https://vitest.dev/config/coverage) (`reportsDirectory` 기본 `./coverage`) |
| Java (JaCoCo, Maven) | `target/site/jacoco/` | `jacoco-maven-plugin`의 `prepare-agent` · `report` · `check`, check 규칙에 `LINE`과 `BRANCH` 각각 `COVEREDRATIO` `minimum` `1.0` → `mvn verify` | [report](https://www.jacoco.org/jacoco/trunk/doc/report-mojo.html) (`outputDirectory` 기본 `${project.reporting.outputDirectory}/jacoco`, [super POM](https://maven.apache.org/ref/current/maven-model-builder/super-pom.html)에서 `target/site`), [check](https://www.jacoco.org/jacoco/trunk/doc/check-mojo.html) |
| Java (JaCoCo, Gradle) | `build/reports/jacoco/` (HTML은 `build/reports/jacoco/test/html`) | `jacocoTestCoverageVerification`의 `violationRules`에 `LINE` · `BRANCH` `COVEREDRATIO` `minimum = 1.0` → `./gradlew test jacocoTestReport jacocoTestCoverageVerification` | [Gradle JaCoCo 플러그인](https://docs.gradle.org/current/userguide/jacoco_plugin.html) |
| C++ (gcovr) | `coverage/` (공식 기본값 없음 — 이 저장소의 규약) | `mkdir -p coverage && gcovr --fail-under-line 100 --fail-under-branch 100 --html-details coverage/index.html --xml coverage/coverage.xml` | [gcovr 명령 옵션](https://gcovr.com/en/stable/manpage.html) (`--output` 기본은 stdout, 미달 시 종료 코드 2 · 4) |

C++에서 llvm-cov(`llvm-cov show -format=html -output-dir=coverage`)를 쓰셔도 리포트 위치는 같지만,
[llvm-cov](https://llvm.org/docs/CommandGuide/llvm-cov.html)에는 임계값 미달로 실패하는 옵션이
없으므로 100% 판정은 gcovr나 별도 스크립트의 종료 코드로 하셔야 합니다. coverage.py의
`fail_under`는 branch를 켜면 line과 branch를 합친 총계를 보는데, 100%는 둘 다 100%일 때만
나옵니다. Maven에서는 `report` 골이 실행되도록(예: `verify` 단계에 바인딩) 해 주세요.

**리포트 위치 바꾸기**: 프로젝트 설정의 `coverageReportDir`로 바꿉니다. 경로는 프로젝트 루트
기준이고 파일도 디렉토리도 됩니다.

```json
{ "coverageCommand": "npx vitest run --coverage", "coverageReportDir": "reports/coverage" }
{ "coverageCommand": "make coverage", "coverageReportDir": { "python": "build/cov.xml", "cpp": "build/cov" } }
```

문자열 하나면 감지된 모든 언어에 그 경로를 쓰고, 맵이면 적힌 언어만 바꾸고 나머지는 기본 위치를
씁니다. 형식이 틀리면(빈 문자열, 목록, 모르는 언어 키 등) 명령을 돌리지 않고 막습니다.

한계: 매니페스트가 루트에 있기만 하면 감지하므로, 예를 들어 Python 프로젝트에 도구용
`package.json`만 있어도 JavaScript 리포트(`coverage/`)를 요구합니다(`coverageReportDir` 맵으로 같은
리포트를 가리키게 할 수 있습니다). `-s Done`마다 `coverageCommand` 전체를 한 번 돌리므로 그만큼
시간이 듭니다. 하위 디렉토리의 모노레포 패키지는 감지하지 않습니다.

**설계 문서 전파(최상위 저장소)**: `require_design_propagation.py`는 최상위
`design/00-문서-정보.md`에 `## 문서 계층` > `### 장 대응표`가 있는 저장소에서만 작동합니다(그 밖의
저장소는 통과). 표는 훅에 박혀 있지 않고 매번 그 문서에서 읽으며, 표 위에 적힌 형식 규칙(장 표기 ·
`범위` = `전체` · `§n` · 영역 접두어, 칸은 ` · `로 나누고 없으면 `—`)을 따릅니다. 최상위 태스크를
`backlog task edit <ID> -s Done`으로 옮길 때 그 태스크 브랜치(`task/<ID>`)의 커밋 중 base(origin/HEAD
· main · master · origin/main · origin/master 중 있는 것)에 없는 커밋만 모아, design/을 고친 diff
줄을 `## ` 절에 대응시켜 장 대응표의 행을 찾습니다. 나열된 절 밖(장 머리 · `## 원천` 등)을 고치면 그
장의 모든 행에 해당하고, 표에 없는 파일(다이어그램 등)은 보지 않습니다. 영향받는 컴포넌트마다 다음
중 하나가 있어야 통과합니다.

- `components/<이름>` 저장소의 어느 브랜치에든 커밋 본문에 `Refs: coralstay-software-factory <ID>`
  줄이 있는 커밋(ID는 대소문자 무시, `TASK-1`은 `TASK-16`과 다름)
- 이 태스크 브랜치의 커밋 트레일러(메시지 마지막 문단) `Propagation-None: <컴포넌트>: <사유>`
  (컴포넌트마다 한 줄, 사유 필수). 히스토리는 고치지 않으므로 새 커밋으로 더합니다. 예:
  `git commit --allow-empty -m "TASK-16: 전파 영향 없음 기록" -m "Propagation-None: agent-orchestrator: 문구만 고침"`

커밋된 변경만 봅니다(단계별 커밋이 먼저라서 Done 시점의 미커밋 변경은 대상이 아닙니다). 표가 형식에
어긋나면 Done을 막고 틀린 줄을 알려 줍니다. 명령 문자열만 보므로(decision-1) `bash -c`나 backlog MCP ·
웹 UI로 옮긴 Done은 보지 못하고, 세션 cwd 기준이라 `cd 다른저장소 && backlog ...`도 세션 저장소로
판정합니다.

## 더 자세한 내용이 궁금하시다면

- **전체 스펙**(Phase 명세, HITL 표, 설치/삭제, 파일 구성)은 `backlog doc view doc-2`
  에서 확인하실 수 있습니다.
- **세션 회고와 태스크별 상세 기록**은 `backlog doc list`에서 확인하실 수 있습니다.
- **핵심 의사결정**은 `backlog decision list`에서 확인하실 수 있습니다.
- **알려진 한계와 다음 단계 후보**는 `backlog draft list`에서 확인하실 수 있습니다.

## 라이선스

[GNU AGPL-3.0-only](./LICENSE) — 저장소 전체에 적용됩니다(전문: [`LICENSE`](./LICENSE), [GNU AGPL-3.0 원문](https://www.gnu.org/licenses/agpl-3.0.html)).
네트워크 서비스 제공이나 상용 사용 시에도 AGPL 조건에 따라 수정 소스를 공개해야 합니다.

- **외부 코드 —** `hooks/`의 일부 훅은 MIT 라이선스로 배포된
  [karanb192/claude-code-hooks](https://github.com/karanb192/claude-code-hooks)를 포팅한 것입니다.
  그 원 저작물에는 원래의 MIT 조건이 그대로 적용되며, 원 저작권 고지와 대상 파일 목록은
  [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md)에 있습니다.
- **상용 라이선스 —** 위 외부 코드를 제외한 부분은 저작권자가 단독이므로 듀얼 라이선스가 가능합니다.
  AGPL 조건(네트워크 서비스 제공 시 수정 소스 공개)이 맞지 않는 상용 사용은 별도로 협의합니다.
  문의: 이 저장소의 GitHub Issue.
- **기여 —** 듀얼 라이선스 유지를 위해, 기여자는 자신의 기여를 AGPL-3.0-only와 상용 라이선스 양쪽으로
  배포할 권리를 저작권자에게 허여하는 데 동의한 것으로 봅니다.
