---
title: docsync-verification
description: 'coralstay/claude-code-agile-hooks 표준 기계 실측 검증 및 문서일치 리포트 (docsync v1)'
authors: [coralstay, ai-antigravity]
license: AGPL-3.0-only
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-19'
---

# 표준 기계 실측 검증 리포트 (`coralstay/claude-code-agile-hooks`)

<!-- [왜] 수작업 문서 전사로 인한 수치·버전 드리프트를 차단하고 모든 저장소에 동일한 문서 포맷을 적용한다. -->
<!-- [동작] docsync가 live_code 매니페스트와 오프라인 원시 산출물만 재파싱해 facts.v1.json에서 결정론적으로 생성한다. -->
<!-- [확인] docsync check --strict 실행 시 원시 파일 SHA-256·재파싱 수치·본문 1:1 일치를 검증한다. -->
<!-- [한계] 무거운 빌드 스냅샷은 비동기 갱신되며, 전환 이전 구 포맷 문서는 .legacy/에 읽기 전용으로 보존한다. -->

## 1. 요약 카드

| 항목 | 값 |
| :--- | :--- |
| **대상 저장소** | `coralstay/claude-code-agile-hooks` |
| **종합 판정** | **`PASS`** (`0/0` 스냅샷 통과) |
| **단일 사실 원장 (`facts.v1.json`)** | `docs/docsync/facts.v1.json` (`SHA-256` `8fc00d9019211569...`) |
| **증거 매니페스트 (`evidence.v1.json`)** | `docs/docsync/evidence.v1.json` |
| **구 포맷 아카이브 (`.legacy`)** | `docs/.legacy` |

## 2. 실시간 코드 · 매니페스트 사실 (`live_code` · 풀 리퀘스트 즉시 검증)

*(선언된 `live_code` 항목 없음)*

## 3. 기계 실측 스냅샷 (`snapshot_report` · 원시 파일 재파싱 봉인)

| 검증 항목 | 판정 | 출처 | 기계 추출 수치 | 원시 경로 | `SHA-256` |
| :--- | :---: | :---: | :--- | :--- | :--- |

## 4. 재현 및 무결성 검증 명령

```bash
docsync check --strict .
```
