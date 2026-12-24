---
title: claude-code-agile-hooks 기술 스택 · 공식 문서 · 표준·오픈소스 추적 허브
description: 'claude-code-agile-hooks의 39종 독립 Python 훅 런타임, Claude Code 훅 생애주기 계약, POSIX 설치기, OpenSSH 서명 게이트, pytest 100% 분기 커버리지 CI 전 기술 스택 추적 지도'
authors: [coralstay, ai-antigravity]
license: AGPL-3.0-only
status: draft
created_date: '2026-12-24'
updated_date: '2026-12-24'
---
<!--
[왜] claude-code-agile-hooks 기술 스택을 코드·공식 문서·표준/오픈소스로 1:1 추적한다.
[동작] catalog.json에서 영역별 문서와 전체 기술 표를 결정론적으로 렌더링한다.
[확인] python3 docs/tech-stack/generate_tech_stack_docs.py --check 및 python3 -m unittest docs/tech-stack/test_tech_stack_docs.py -v 실행으로 검증한다.
[한계] 오프라인 정합성만 검증하며 외부 URL 응답 코드는 별도 점검 대상이다.
-->

# claude-code-agile-hooks 기술 스택 · 공식 문서 · 표준·오픈소스 추적 허브

이 디렉터리는 `claude-code-agile-hooks` 저장소에 적용된 전체 기술 스택을 **우리 코드 → 공식 문서 루트 → 공식 문서 세부 절 → 표준·오픈소스 고정 참조** 4단계로 추적하는 단일 정본 허브입니다.

- **단일 정본 데이터**: [`catalog.json`](catalog.json) (총 **8종 기술** · 공식 문서 세부 절 **8건** · 표준/오픈소스 고정 참조 **1건**)
- **자동 무결성 검증**: `python3 docs/tech-stack/generate_tech_stack_docs.py --check` (로컬 경로 실존 · 움직이는 브랜치 금지 · 워크플로 커버리지 · 마크다운 일치)
- **연계 문서**: [상세 운영·CLI·훅 가이드 (docs/GUIDE.md)](../GUIDE.md)
- **연계 문서**: [처음 쓰는 사용자 튜토리얼 (docs/tutorial.md)](../tutorial.md)
- **연계 문서**: [시스템 구성 아키텍처](../../design/3-아키텍처-설계서/01-시스템-구성.md)
- **연계 문서**: [미결 사항 · 보안 한계](../../design/4-구현-계획서/03-미결-사항.md)

---

## 1. 영역별 상세 추적 문서

| 영역 문서 | 포함 기술 수 | 다루는 범위 |
| :--- | ---: | :--- |
| [01. 39종 독립 Python 훅 · Claude Code 생애주기 · 설치기 · 서명 게이트](01-hook-runtime-and-installer.md) | 4 | Python 3.11+ 독립 훅 런타임(39종·58건), Claude Code 훅 JSON 프로토콜, POSIX sh 설치기(profiles.tsv), OpenSSH 서명·work-order 게이트 |
| [02. pytest 100% 분기 커버리지 · 교차 OS CI · 문서 일관성](02-testing-ci-and-governance.md) | 4 | pytest·pytest-xdist·pytest-cov(fail_under=100 branch), uv(Astral) v10.2.0, GitHub Actions Ubuntu/macOS 매트릭스, docsync v2·source-header 계층 |

---

## 2. 전체 기술 스택 한눈에 보기

| 영역 | 기술 | 버전 / 고정 기준 | 역할 요약 | 공식 문서 | 상세 추적 카드 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 01. 39종 독립 Python 훅 · Claude Code 생애주기 · 설치기 · 서명 게이트 | **Python 3.11+ Standalone Hook Runtime (39 Hooks)** | `Python 3.11 / 3.12 · 39 Hooks (58 Lifecycle Events)` | 절차 강제·품질/안전 게이트·관측 39종 훅을 외부 의존성 없는 독립 Python 스크립트로 실행 | [공식 문서](https://docs.python.org/3/library/index.html) | [상세 추적](01-hook-runtime-and-installer.md#python-311-standalone-hook-runtime-39-hooks-python-311--312--39-hooks-58-lifecycle-events) |
| 01. 39종 독립 Python 훅 · Claude Code 생애주기 · 설치기 · 서명 게이트 | **Claude Code Hook Lifecycle Protocol** | `settings.hooks.json (PreToolUse · PostToolUse · Stop 등)` | Claude Code 도구 호출 전후·세션 종료 이벤트에 훅을 바인딩해 테스트 선행·계획 서명·푸시 게이트 강제 | [공식 문서](https://docs.anthropic.com/en/docs/claude-code/hooks) | [상세 추적](01-hook-runtime-and-installer.md#claude-code-hook-lifecycle-protocol-settingshooksjson-pretooluse--posttooluse--stop-등) |
| 01. 39종 독립 Python 훅 · Claude Code 생애주기 · 설치기 · 서명 게이트 | **POSIX Shell Installer & Settings Merger** | `install.sh · merge_settings.py · doctor.py` | safety/backlog/personal 프로필별 비파괴 설정 병합과 설치 상태 진단(--doctor) 제공 | [공식 문서](https://pubs.opengroup.org/onlinepubs/9799919799/) | [상세 추적](01-hook-runtime-and-installer.md#posix-shell-installer--settings-merger-installsh--merge_settingspy--doctorpy) |
| 01. 39종 독립 Python 훅 · Claude Code 생애주기 · 설치기 · 서명 게이트 | **OpenSSH Commit Signing & Work-Order Gate** | `setup_signing.py · work_order.py` | 사람 판단 2지점(계획 서명·푸시 전 검증)과 Git SSH 서명 설정 자동화 제공 | [공식 문서](https://www.openssh.com/specs.html) | [상세 추적](01-hook-runtime-and-installer.md#openssh-commit-signing--work-order-gate-setup_signingpy--work_orderpy) |
| 02. pytest 100% 분기 커버리지 · 교차 OS CI · 문서 일관성 | **pytest · pytest-xdist · pytest-cov (100% Branch Coverage)** | `branch = true · fail_under = 100` | hooks/ 및 scripts/ 전 소스 파일에 병렬 실행(-n auto)과 100% 분기 커버리지 미달 시 CI 실패 강제 | [공식 문서](https://docs.pytest.org/en/stable/) | [상세 추적](02-testing-ci-and-governance.md#pytest--pytest-xdist--pytest-cov-100-branch-coverage-branch--true--fail_under--100) |
| 02. pytest 100% 분기 커버리지 · 교차 OS CI · 문서 일관성 | **uv (Astral) & Python Tool Runner** | `astral-sh/setup-uv v10.2.0` | 로컬·CI에서 격리된 uvx 환경으로 pytest-cov·pytest-xdist를 버전 고정 실행 | [공식 문서](https://docs.astral.sh/uv/) | [상세 추적](02-testing-ci-and-governance.md#uv-astral--python-tool-runner-astral-shsetup-uv-v1020) |
| 02. pytest 100% 분기 커버리지 · 교차 OS CI · 문서 일관성 | **GitHub Actions Cross-OS Matrix (Ubuntu · macOS)** | `ubuntu-latest & macos-latest · Python 3.11/3.12` | Linux와 macOS 양쪽 러너·Python 3.11/3.12 4조합에서 훅 런타임 계약과 100% 분기 커버리지 검증 | [공식 문서](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations) | [상세 추적](02-testing-ci-and-governance.md#github-actions-cross-os-matrix-ubuntu--macos-ubuntu-latest--macos-latest--python-311312) |
| 02. pytest 100% 분기 커버리지 · 교차 OS CI · 문서 일관성 | **docsync v2 & source-header** | `docsync v2 · source-header` | 5권 설계 문서·GUIDE·튜토리얼·미결 사항 간 링크 정합성 및 4절 주석 강제 | [공식 문서](https://github.com/coralstay/docsync) | [상세 추적](02-testing-ci-and-governance.md#docsync-v2--source-header-docsync-v2--source-header) |
