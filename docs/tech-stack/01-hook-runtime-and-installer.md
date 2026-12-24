---
title: claude-code-agile-hooks 기술 스택 — 01. 39종 독립 Python 훅 · Claude Code 생애주기 · 설치기 · 서명 게이트
description: 'Python 3.11+ 독립 훅 런타임(39종·58건), Claude Code 훅 JSON 프로토콜, POSIX sh 설치기(profiles.tsv), OpenSSH 서명·work-order 게이트'
authors: [coralstay, ai-antigravity]
license: AGPL-3.0-only
status: draft
created_date: '2026-12-24'
updated_date: '2026-12-24'
---
<!--
[왜] 01. 39종 독립 Python 훅 · Claude Code 생애주기 · 설치기 · 서명 게이트 영역의 기술 근거·코드·공식 문서 참조를 고정한다.
[동작] docs/tech-stack/catalog.json에서 영역별 기술 카드를 렌더링한다.
[확인] python3 docs/tech-stack/generate_tech_stack_docs.py --check 실행으로 1:1 일치를 검증한다.
[한계] 외부 문서 URL 도달 가능성은 오프라인 --check 범위 밖이다.
-->

# 01. 39종 독립 Python 훅 · Claude Code 생애주기 · 설치기 · 서명 게이트

> 상위 허브: [claude-code-agile-hooks 기술 스택 추적 허브](README.md) · 단일 정본: [`catalog.json`](catalog.json)

Python 3.11+ 독립 훅 런타임(39종·58건), Claude Code 훅 JSON 프로토콜, POSIX sh 설치기(profiles.tsv), OpenSSH 서명·work-order 게이트

---

## Python 3.11+ Standalone Hook Runtime (39 Hooks) (`Python 3.11 / 3.12 · 39 Hooks (58 Lifecycle Events)`)

- **분류**: 에이전트 규율 훅 런타임
- **역할**: 절차 강제·품질/안전 게이트·관측 39종 훅을 외부 의존성 없는 독립 Python 스크립트로 실행
- **공식 문서 루트**: [https://docs.python.org/3/library/index.html](https://docs.python.org/3/library/index.html)
- **오픈소스 · 표준 저장소**: [https://github.com/python/cpython](https://github.com/python/cpython) (`v3.12.8`)

### 1. 우리 코드 적용 지점

| 경로 | 적용 내용 |
| :--- | :--- |
| [`hooks`](../../hooks) | 39종 독립 Python 훅 구현 및 단위 테스트 디렉터리 |
| [`profiles.tsv`](../../profiles.tsv) | safety·backlog·personal 3단계 훅 프로필 정본 |

### 2. 공식 문서 세부 절 · 동작 원리

| 주제 | 공식 문서 | 동작 원리 |
| :--- | :--- | :--- |
| Python Standard Library (json · subprocess · re) | [링크](https://docs.python.org/3/library/json.html) | stdin JSON 페이로드 판독 및 종료 코드(0/2) 기반 훅 차단 계약 |

---

## Claude Code Hook Lifecycle Protocol (`settings.hooks.json (PreToolUse · PostToolUse · Stop 등)`)

- **분류**: 에이전트 이벤트 프로토콜
- **역할**: Claude Code 도구 호출 전후·세션 종료 이벤트에 훅을 바인딩해 테스트 선행·계획 서명·푸시 게이트 강제
- **공식 문서 루트**: [https://docs.anthropic.com/en/docs/claude-code/hooks](https://docs.anthropic.com/en/docs/claude-code/hooks)
- **소스 공개 경계**: `standard` (공식 표준·규격 또는 플랫폼 내장 — 공식 문서 참조)

### 1. 우리 코드 적용 지점

| 경로 | 적용 내용 |
| :--- | :--- |
| [`settings.hooks.json`](../../settings.hooks.json) | 58건 생애주기 이벤트 훅 바인딩 정본 |
| [`docs/GUIDE.md`](../../docs/GUIDE.md) | 39종 훅 생애주기 전체 표 및 운영 정본 |
| [`design/3-아키텍처-설계서/01-시스템-구성.md`](../../design/3-아키텍처-설계서/01-시스템-구성.md) | 훅 3대 성격 분류 및 시스템 구성 설계 |

### 2. 공식 문서 세부 절 · 동작 원리

| 주제 | 공식 문서 | 동작 원리 |
| :--- | :--- | :--- |
| Claude Code Hooks Reference | [링크](https://docs.anthropic.com/en/docs/claude-code/hooks) | 도구 실행 전후 JSON 입력과 비정상 종료 코드로 위험 동작 차단 |

---

## POSIX Shell Installer & Settings Merger (`install.sh · merge_settings.py · doctor.py`)

- **분류**: 프로필 설치 · 진단
- **역할**: safety/backlog/personal 프로필별 비파괴 설정 병합과 설치 상태 진단(--doctor) 제공
- **공식 문서 루트**: [https://pubs.opengroup.org/onlinepubs/9799919799/](https://pubs.opengroup.org/onlinepubs/9799919799/)
- **소스 공개 경계**: `standard` (공식 표준·규격 또는 플랫폼 내장 — 공식 문서 참조)

### 1. 우리 코드 적용 지점

| 경로 | 적용 내용 |
| :--- | :--- |
| [`install.sh`](../../install.sh) | 프로필 선택 설치 및 --doctor 진입점 |
| [`scripts/merge_settings.py`](../../scripts/merge_settings.py) | 기존 Claude settings.json 비파괴 병합기 |
| [`scripts/doctor.py`](../../scripts/doctor.py) | 훅 설치·권한·경로 정합성 진단 CLI |

### 2. 공식 문서 세부 절 · 동작 원리

| 주제 | 공식 문서 | 동작 원리 |
| :--- | :--- | :--- |
| POSIX Shell & bash -n Syntax Validation | [링크](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html) | CI에서 bash -n 구문 검사와 JSON 파싱 검사를 선행 통과 |

---

## OpenSSH Commit Signing & Work-Order Gate (`setup_signing.py · work_order.py`)

- **분류**: 사람 승인 · 서명 경계
- **역할**: 사람 판단 2지점(계획 서명·푸시 전 검증)과 Git SSH 서명 설정 자동화 제공
- **공식 문서 루트**: [https://www.openssh.com/specs.html](https://www.openssh.com/specs.html)
- **소스 공개 경계**: `standard` (공식 표준·규격 또는 플랫폼 내장 — 공식 문서 참조)

### 1. 우리 코드 적용 지점

| 경로 | 적용 내용 |
| :--- | :--- |
| [`scripts/setup_signing.py`](../../scripts/setup_signing.py) | Git SSH 서명 키 및 allowed_signers 구성 도구 |
| [`scripts/work_order.py`](../../scripts/work_order.py) | 사람 승인 작업 지시서 서명·검증 CLI |

### 2. 공식 문서 세부 절 · 동작 원리

| 주제 | 공식 문서 | 동작 원리 |
| :--- | :--- | :--- |
| OpenSSH sshsig Signing Protocol | [링크](https://www.openssh.com/specs.html) | 비추출 키 서명으로 에이전트의 무단 계획 승인·커밋 위조 차단 |
