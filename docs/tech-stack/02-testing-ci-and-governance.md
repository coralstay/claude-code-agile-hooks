---
title: claude-code-agile-hooks 기술 스택 — 02. pytest 100% 분기 커버리지 · 교차 OS CI · 문서 일관성
description: 'pytest·pytest-xdist·pytest-cov(fail_under=100 branch), uv(Astral) v10.2.0, GitHub Actions Ubuntu/macOS 매트릭스, docsync v2·source-header 계층'
authors: [coralstay, ai-antigravity]
license: AGPL-3.0-only
status: draft
created_date: '2026-12-24'
updated_date: '2026-12-24'
---
<!--
[왜] 02. pytest 100% 분기 커버리지 · 교차 OS CI · 문서 일관성 영역의 기술 근거·코드·공식 문서 참조를 고정한다.
[동작] docs/tech-stack/catalog.json에서 영역별 기술 카드를 렌더링한다.
[확인] python3 docs/tech-stack/generate_tech_stack_docs.py --check 실행으로 1:1 일치를 검증한다.
[한계] 외부 문서 URL 도달 가능성은 오프라인 --check 범위 밖이다.
-->

# 02. pytest 100% 분기 커버리지 · 교차 OS CI · 문서 일관성

> 상위 허브: [claude-code-agile-hooks 기술 스택 추적 허브](README.md) · 단일 정본: [`catalog.json`](catalog.json)

pytest·pytest-xdist·pytest-cov(fail_under=100 branch), uv(Astral) v10.2.0, GitHub Actions Ubuntu/macOS 매트릭스, docsync v2·source-header 계층

---

## pytest · pytest-xdist · pytest-cov (100% Branch Coverage) (`branch = true · fail_under = 100`)

- **분류**: 병렬 테스트 · 100% 분기 게이트
- **역할**: hooks/ 및 scripts/ 전 소스 파일에 병렬 실행(-n auto)과 100% 분기 커버리지 미달 시 CI 실패 강제
- **공식 문서 루트**: [https://docs.pytest.org/en/stable/](https://docs.pytest.org/en/stable/)
- **오픈소스 · 표준 저장소**: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) (`8.3.4`)

### 1. 우리 코드 적용 지점

| 경로 | 적용 내용 |
| :--- | :--- |
| [`pyproject.toml`](../../pyproject.toml) | testpaths=[hooks, scripts], branch=true, fail_under=100 설정 |
| [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) | uvx pytest -q -n auto --cov 실행 게이트 |

### 2. 공식 문서 세부 절 · 동작 원리

| 주제 | 공식 문서 | 동작 원리 |
| :--- | :--- | :--- |
| pytest & coverage.py Branch Measurement | [링크](https://coverage.readthedocs.io/en/latest/branch.html) | 단순 줄 커버리지가 아닌 모든 조건 분기 100% 실행 강제 |

### 3. 표준 · 오픈소스 고정 참조

| 항목 | 고정 참조 | 근거 |
| :--- | :--- | :--- |
| pytest-dev/pytest 8.3.4 태그 | [참조](https://github.com/pytest-dev/pytest/releases/tag/8.3.4) | pytest 테스트 프레임워크 기준 태그 |

---

## uv (Astral) & Python Tool Runner (`astral-sh/setup-uv v10.2.0`)

- **분류**: 격리 테스트 도구 실행기
- **역할**: 로컬·CI에서 격리된 uvx 환경으로 pytest-cov·pytest-xdist를 버전 고정 실행
- **공식 문서 루트**: [https://docs.astral.sh/uv/](https://docs.astral.sh/uv/)
- **오픈소스 · 표준 저장소**: [https://github.com/astral-sh/setup-uv](https://github.com/astral-sh/setup-uv) (`v10.2.0`)

### 1. 우리 코드 적용 지점

| 경로 | 적용 내용 |
| :--- | :--- |
| [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) | astral-sh/setup-uv@v10.2.0 기반 테스트 실행 |

### 2. 공식 문서 세부 절 · 동작 원리

| 주제 | 공식 문서 | 동작 원리 |
| :--- | :--- | :--- |
| uvx Isolated Tool Execution | [링크](https://docs.astral.sh/uv/guides/tools/) | 시스템 패키지 오염 없이 일회성 테스트 러너 구동 |

---

## GitHub Actions Cross-OS Matrix (Ubuntu · macOS) (`ubuntu-latest & macos-latest · Python 3.11/3.12`)

- **분류**: 교차 운영체제 지속적 통합
- **역할**: Linux와 macOS 양쪽 러너·Python 3.11/3.12 4조합에서 훅 런타임 계약과 100% 분기 커버리지 검증
- **공식 문서 루트**: [https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations)
- **오픈소스 · 표준 저장소**: [https://github.com/actions/checkout](https://github.com/actions/checkout) (`v7.0.1`)

### 1. 우리 코드 적용 지점

| 경로 | 적용 내용 |
| :--- | :--- |
| [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) | 4조합 OS/Python 매트릭스 테스트 및 구문 정적 검증 |

### 2. 공식 문서 세부 절 · 동작 원리

| 주제 | 공식 문서 | 동작 원리 |
| :--- | :--- | :--- |
| GitHub Actions Matrix Strategy | [링크](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations) | BSD(macOS)와 GNU(Linux) 셸·경로 동작 차이를 매 PR 검증 |

---

## docsync v2 & source-header (`docsync v2 · source-header`)

- **분류**: 문서 일관성 · 4절 주석 정적 린트
- **역할**: 5권 설계 문서·GUIDE·튜토리얼·미결 사항 간 링크 정합성 및 4절 주석 강제
- **공식 문서 루트**: [https://github.com/coralstay/docsync](https://github.com/coralstay/docsync)
- **오픈소스 · 표준 저장소**: [https://github.com/coralstay/docsync](https://github.com/coralstay/docsync) (`72af3e40225236dafcda09ea668db8650ca8585f`)

### 1. 우리 코드 적용 지점

| 경로 | 적용 내용 |
| :--- | :--- |
| [`.docsync.json`](../../.docsync.json) | cli_engine 문서 매트릭스 및 max_readme_lines=210 설정 |
| [`.source-header.json`](../../.source-header.json) | 전 파일 4절 헤더 정적 검사 규칙 |

### 2. 공식 문서 세부 절 · 동작 원리

| 주제 | 공식 문서 | 동작 원리 |
| :--- | :--- | :--- |
| docsync v2 Verification Engine | [링크](https://github.com/coralstay/docsync) | 설계 문서와 가이드 간 상대 링크·포맷 일관성 검증 |
