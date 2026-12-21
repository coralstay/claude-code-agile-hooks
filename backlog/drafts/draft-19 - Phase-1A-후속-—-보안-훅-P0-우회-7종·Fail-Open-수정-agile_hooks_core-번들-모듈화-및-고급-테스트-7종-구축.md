---
id: DRAFT-19
title: >-
  Phase 1A 후속 — 보안 훅 P0 우회 7종·Fail-Open 수정, agile_hooks_core 번들 모듈화 및 고급 테스트 7종
  구축
status: Draft
assignee: []
created_date: '2026-12-11T15:50:00Z'
updated_date: '2026-12-11T15:50:00Z'
labels:
  - phase1a
  - security
  - oop
  - refactoring
  - advanced-testing
dependencies: []
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 왜 필요한가 (Why — 기존 DRAFT-18·DRAFT-1·DRAFT-7과 비중복 신규 감사 결과)
2026-12-12 Phase 1A 읽기 전용 감사(`freeride/references/quality-audits/2026-12-12-workspace-maturity/phase1a/audit-claude-factory-repos.md`, `freeride/references/quality-audits/2026-12-12-workspace-maturity/phase1a/audit-bin-and-cross-repo-cli.md`)에서 기존 `DRAFT-18`(settings.json 삭제 키 유령 잔류·CRLF 프론트매터·기본 PBT) 및 `DRAFT-1`/`DRAFT-7`에 포함되지 않은 **신규 P0 보안 훅 우회 7건·P1 Fail-Open/동시성 4건·횡단 CLI 4건, `agile_hooks_core` 모듈화 및 고급 테스트 7종** 과제가 실측 확인되었다. (`dev-toolchain decision-25`에 따라 `claude` 담당 저장소의 코드·설정은 직접 수정하지 않고 후속 draft 1장으로 위임한다.)

### 신규 적대적 엣지케이스 (P0 보안 우회 7건 + P1 4건 + 횡단 CLI)
1. **[P0 / EC-AH1] macOS APFS 대소문자 비구분 및 심볼릭 링크 우회 (`config_guard.py`, `protect_secrets.py`)**: `.ENV`, `Settings.JSON`, 또는 심볼릭 링크를 통한 보호 파일 읽기/쓰기 우회.
2. **[P0 / EC-AH2] Python AST 가드 우회 (`import os as o`, `fileinput`)**: 별칭 임포트·`fileinput.input(inplace=True)`·동적 `getattr`/`__import__` 경로가 `python_code_writes` 탐지를 통과.
3. **[P0 / EC-AH3] `protect_secrets` 셸 구문·키명 우회**: `cat ".env"`, `cat<.env`(공백 없는 리다이렉션), `id_ed25519_sk` 등 변형 시크릿 읽기 우회.
4. **[P0 / EC-AH4] 인용 heredoc(`<<'EOF'`) 2번째 줄 삼킴 및 비대시 heredoc 조기 종료 (13개 훅 공통)**: `strip()`으로 들여쓰기된 `EOF`를 종료 마커로 오인해 악성 명령 은닉 가능.
5. **[P0 / EC-AH5] `-sDone` 밀착 플래그 및 `-t "Fake" TASK-1` 게이트 우회**: Plan-Approved 서명·SOAP·커버리지·TDD 검증 게이트를 인자 파싱 틈으로 우회.
6. **[P0 / EC-AH6] `git branch -df main`/`--del` 및 `url.*.insteadOf` 안전 가드 우회 (`pre_git_safety_check.py`)**.
7. **[P0 / EC-AH7] 위험 명령 패턴 우회**: `rm -rf -- /`, `rm -rf / && true`, `| /bin/bash` 등 옵션 종료자·체인·절대경로 파이프 우회.
8. **[P1 / EC-AH8] 손상된 `.claude-code-agile-hooks.json` / 비-UTF-8 `git log` 시 `exit 1` Claude Code Fail-Open**: 보안 훅은 미처리 예외로 `exit 1` 반환 시 Claude Code에서 **차단 대신 허용(fail-open)**되는 치명적 계약 위반 → 결정론적 `exit 2`(fail-closed) 강제 필요.
9. **[P1 / EC-AH9] `backlog_commit_scope` 2차 커밋·`git add -p`·unborn `HEAD` 오동작**.
10. **[P1 / EC-AH10] `doctor.py` 공식 `type: "prompt"` 훅 크래시·git worktree `.git` 파일·중간 `~` 경로 오처리**.
11. **[P1 / EC-AH11] `work_order.py` 유니코드 `"²"`/`status: [list]`/CRLF/`IsADirectoryError`, `merge_settings` `flock` 부재, `session_logger` 4KiB+ JSONL 인터리빙 및 Bearer 토큰 평문 누출**.
12. **[횡단 CLI / `audit-bin-and-cross-repo-cli.md` EC-02, EC-04, EC-14, EC-20]**: `work-order`의 `argparse(prog="work-order")`·`--version`·`SIGPIPE` 처리 및 `agile-hooks-install`의 `--version`·`--` 종료 마커 정렬.

## 어떻게 동작하는가 (How — OOP 모듈화 · 개명 · 고급 테스트 7종)
- **OOP 모듈화 (6개 컴포넌트, `decision-3` 단일 파일 배포 계약 보존 및 `DRAFT-1` 연계)**:
  - `agile_hooks_core` 패키지(ShellCommandParser, PathCanonicalizer(APFS casefold+realpath), PythonAstWriteAnalyzer, SecretPolicyEngine, FailClosedHookRunner(`exit 2` 보장), AtomicSettingsMerger(`fcntl.flock` + `os.replace`))로 분리하고, 빌드 타임 번들러로 기존 훅 단일 파일 배포(`decision-3`)와 `dedup_drift_guard`(`DRAFT-1`) 계약을 100% 유지한다.
  - 설치 스크립트의 복잡한 로직은 `scripts/installer.py`(stdlib 전용, `dev-toolchain decision-26`)로 이관하고 셸 진입점은 얇은 래퍼로 유지한다.
- **가독성 식별자 개명 (14건, `읽기 쉬운 코드` · `Code Complete 2`)**: 훅·스크립트 전반의 축약·불명확 변수/함수 14건(`audit-claude-factory-repos.md` §3.3 명세) 개명.
- **고급 테스트 7종 (시나리오 M-3, S-3, MR-3, D-3, P-3, F-3, C-3)**:
  1. **Mutation (`mutmut`)**: 보안 핵심 4파일(`config_guard`, `pre_git_safety_check`, `require_implementation_plan`, `protect_secrets`) 변이 점수 **≥ 85%**.
  2. **Stateful / Model-Based (Hypothesis `RuleBasedStateMachine`)**: `SettingsMergeMachine` + `CommitScopeMachine` 임의 명령 시퀀스 상태 전이 검증.
  3. **Metamorphic (Chen et al. 2018)**: 셸 명령 공백·인용·서브셸 래핑 및 DAG 해시 불변 변성 관계(차단 명령은 래핑해도 반드시 차단).
  4. **Differential (McKeeman 1998)**: `command_target_dir` vs 실제 `bash`, `parse_frontmatter` vs PyYAML(또는 정본 파서), `python_code_writes` AST 분석기 vs 스파이 파일시스템 차분 검증.
  5. **Combinatorial Pairwise (t=2, `allpairspy`/stdlib)**: `pre_git_safety_check` push 옵션 및 `merge_settings` 인자 2-way 커버링 어레이.
  6. **Fault-Injection / Signal Chaos**: 손상된 JSON, `EACCES`, 비-UTF-8 `git log`, `IsADirectoryError`, `SIGPIPE` 주입 시 보안 훅이 절대 `exit 1`(fail-open)하지 않고 `exit 2`(fail-closed) 보장.
  7. **Concurrency / TOCTOU**: 다중 프로세스 동시 `merge_settings`(`flock` 검증) 및 8KiB+ `session_logger` 병렬 쓰기 시 JSONL 깨짐·Bearer 토큰 누출 0건.

## 무엇으로 확인하는가 (Verify)
- EC-AH1~AH7 보안 우회 공격 페이로드 전체가 `exit 2`로 차단되는 회귀 테스트 100% 통과.
- `mutmut` Mutation Score ≥ 85%, Hypothesis Stateful/Metamorphic/Differential/Pairwise/Fault/Concurrency 전체 통과.
- `ruff check` 0건, `shellcheck` 0건, `source-header lint --strict` 0건, `cli-audit --strict` (`work-order`, `agile-hooks-install`) 통과.

## 어디까지이고 한계는 무엇인가 (Limit & Trade-off)
- 기존 `DRAFT-18`(삭제 키 유령 잔류·기본 PBT), `DRAFT-1`(dedup_drift_guard), `DRAFT-7`(gitleaks pre-push)과 범위를 분리해 중복 작업이 없도록 설계한다(`DRAFT-1`의 코드 생성 파이프라인과 결합 가능하도록 인터페이스만 정합).
- Claude Code 외부(터미널 직접 실행) 강제는 훅 계층의 범위 밖이며, CI·원격 브랜치 보호 규칙으로 별도 보완한다.
- 참고 근거: `freeride/references/quality-audits/2026-12-12-workspace-maturity/phase1a/audit-claude-factory-repos.md`, `freeride/references/quality-audits/2026-12-12-workspace-maturity/phase1a/audit-bin-and-cross-repo-cli.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 EC-AH1~AH7 보안 우회 7종 차단: APFS 대소문자·심링크 정규화, AST 별칭/fileinput 탐지, 리다이렉션/따옴표/.env 변형 차단, heredoc 13개 훅 파싱 수정, 밀착 플래그(-sDone) 및 git -df/--del/rm -rf -- / 차단
- [ ] #2 EC-AH8~AH11 및 횡단 CLI 수정: 예외 시 exit 2 fail-closed 보장, unborn HEAD/worktree/type:prompt 지원, merge_settings flock 적용, session_logger 8KiB 원자 로깅 및 Bearer 마스킹, work-order/agile-hooks-install --version/--/SIGPIPE 정렬
- [ ] #3 agile_hooks_core 모듈화(decision-3 단일 파일 번들 호환) + scripts/installer.py(decision-26) + 식별자 14건 개명 완료
- [ ] #4 고급 테스트 7종(mutmut >= 85%, Hypothesis Stateful, Metamorphic, Differential bash/PyYAML/spy FS, Pairwise, Fail-Closed Fault Injection, flock/8KiB JSONL Concurrency) 구축 및 통과
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 python3 -B -m unittest 및 pytest -p no:cacheprovider 100% 통과 (임시 캐시 오염 0건)
- [ ] #2 ruff check 0건, shellcheck 0건, source-header lint --strict 0건, 함수 <= 65줄 / 파라미터 <= 7개 / 중첩 <= 3단 피트니스 충족
- [ ] #3 기존 DRAFT-18 / DRAFT-1 / DRAFT-7과 중복 없이 1커밋 단위로 정리
<!-- DOD:END -->
