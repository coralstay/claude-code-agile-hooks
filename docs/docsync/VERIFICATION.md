---
title: docsync-verification
description: 'coralstay/claude-code-agile-hooks 표준 기계 실측 검증 및 문서일치 리포트 (docsync v2)'
authors: [coralstay, ai-antigravity]
license: AGPL-3.0-only
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-19'
---

# 표준 기계 실측 검증 리포트 (`coralstay/claude-code-agile-hooks`)

<!-- [왜] 수작업 문서 전사 드리프트를 차단하고 프로젝트 유형별 문서 포맷과 실측 스냅샷을 통일한다. -->
<!-- [동작] docsync가 오프라인 원시 산출물(XML/JSON)만 재파싱해 facts.v1.json에서 결정론적으로 생성한다. -->
<!-- [확인] docsync check --strict 실행 시 원시 파일 SHA-256·재파싱 수치·문서 매트릭스·본문 일치를 검증한다. -->
<!-- [한계] 무거운 빌드 스냅샷은 비동기 갱신되며, 전환 이전 구 포맷 문서는 .legacy/에 읽기 전용으로 보존한다. -->

## 1. 요약 카드

| 항목 | 값 |
| :--- | :--- |
| **대상 저장소** | `coralstay/claude-code-agile-hooks` |
| **프로젝트 유형** | `cli_engine` |
| **종합 판정** | **`PASS`** (`0/0` 스냅샷 통과) |
| **단일 사실 원장 (`facts.v1.json`)** | `docs/docsync/facts.v1.json` (`SHA-256` `25776b351d6bd88e...`) |
| **증거 매니페스트 (`evidence.v1.json`)** | `docs/docsync/evidence.v1.json` |
| **구 포맷 아카이브 (`.legacy`)** | `docs/.legacy` |

## 2. 기계 실측 스냅샷 (`snapshot_report` · 원시 파일 재파싱 봉인)

- *(원시 스냅샷 수집기 없음 — 프로젝트 문서 매트릭스 및 포맷 검증 모드)*

## 3. 재현 및 무결성 검증 명령

```bash
docsync check --strict .
```
